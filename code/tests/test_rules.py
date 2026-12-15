"""Corrupt good plans and confirm the checker notices. Also pins the known traps."""
import csv
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent.checker import check
from agent.evidence import DATA, Store
from agent.figures import untraced
from agent.render import row
from agent.solver import solve
from agent.tools import CaseTools

STORE = Store()
with open(DATA / "sample_output.csv", encoding="utf-8", newline="") as f:
    GOLD = {r["case_id"]: r for r in csv.DictReader(f)}


def edited(case_id, field, change):
    r = dict(GOLD[case_id])
    data = json.loads(r[field])
    change(data)
    r[field] = json.dumps(data, ensure_ascii=False)
    return check(STORE, r)


def funded(case_id):
    return {c["ad_id"]: usd for c, usd in solve(STORE.case(case_id))["allocations"]}


def cand(case_id, ad_id):
    return next(c for c in solve(STORE.case(case_id))["candidates"] if c["ad_id"] == ad_id and c["eligible"])


class CheckerCatches(unittest.TestCase):
    def test_clean_plans_pass(self):
        for case_id, r in GOLD.items():
            self.assertEqual(check(STORE, r), [], case_id)

    def test_over_cap(self):
        errors = edited("case_01", "allocations_json", lambda d: d[0].update(allocation_usd=70))
        self.assertTrue(any("ad cap" in e for e in errors))

    def test_ad_that_misses_the_limit(self):
        errors = edited("case_01", "allocations_json", lambda d: d[0].update(ad_variant_id="ad_13"))
        self.assertTrue(any("misses the secondary limit" in e for e in errors))

    def test_budget_mismatch(self):
        r = dict(GOLD["case_01"], unallocated_budget_usd="25")
        self.assertTrue(any("request budget" in e for e in check(STORE, r)))

    def test_pending_reported_as_zero(self):
        errors = edited("case_01", "decision_metrics_json", lambda d: d[3]["secondary"].update(value=0))
        self.assertTrue(any("secondary value" in e for e in errors))

    def test_invented_source(self):
        errors = edited("case_01", "evidence_refs_json", lambda d: d[0].update(source_id="outcome-report_99999"))
        self.assertTrue(any("not visible evidence" in e for e in errors))


class KnownTraps(unittest.TestCase):
    def test_nothing_after_the_cutoff_is_visible(self):
        for case_id in STORE.scored_ids + STORE.sample_ids:
            case = STORE.case(case_id)
            as_of = case["request"]["as_of"]
            for s in case["scopes"]:
                dates = [lim["reported_on"] for lim in s["all_limits"]]
                dates += [lim["effective_on"] for lim in s["active_limits"].values()]
                for rows in s["ads"].values():
                    for r in rows:
                        dates += [x["reported_on"] for k in ("all_outcomes", "all_secondary", "tests", "segments")
                                  for x in r[k]]
                self.assertTrue(all(d <= as_of for d in dates), case_id)

    def test_signed_count_beats_newer_dashboard_export(self):
        self.assertEqual(cand("case_164", "ad_01")["outcomes"], 23)

    def test_newer_limit_replaces_older_one(self):
        self.assertEqual(cand("case_62", "ad_135")["ad_cap"], 0)

    def test_shared_cap(self):
        self.assertEqual(sum(funded("case_82").values()), 110)

    def test_latest_audit_pending_defers_the_ad(self):
        self.assertEqual(list(funded("case_189")), ["ad_139"])

    def test_settled_zero_is_not_funded(self):
        self.assertEqual(funded("case_55"), {"ad_47": 60})

    def test_block_is_booked_whole(self):
        # ad_41 falls to 108 retained orders after the signed review; ad_42 has 156.
        self.assertEqual(funded("case_54"), {"ad_41": 150})

    def test_pending_test_arm_is_not_funded(self):
        self.assertEqual(list(funded("case_85")), ["ad_97"])

    def test_every_scored_case_renders_cleanly(self):
        for case_id in STORE.scored_ids:
            plan = solve(STORE.case(case_id))
            self.assertEqual(check(STORE, row(plan, STORE.requests[case_id])), [], case_id)


class FixedOptions(unittest.TestCase):
    """The same menu with and without a limit in each market. The right booking differs."""

    def options(self, seattle, boston):
        def book(ad, scope, usd, n, bad, base):
            return {"ad_id": ad, "scope_id": scope, "usd": usd, "outcomes": n, "secondary_count": bad, "secondary_base": base}
        return [{"name": "seattle", "bookings": [book("ad_13", seattle, 60, 12, 3, 20)]},
                {"name": "boston", "bookings": [book("ad_12", boston, 60, 8, 1, 20)]},
                {"name": "bundle", "bookings": [book("ad_13", seattle, 42, 10, 1, 12), book("ad_12", boston, 58, 7, 1, 18)]}]

    def allowed(self, case_id, seattle, boston, each=None):
        result = CaseTools(STORE, case_id).tool_compare_options(
            self.options(seattle, boston), [["bundle", "seattle"], ["bundle", "boston"]], each)
        return {tuple(c["options"]): c["outcomes"] for c in result["combinations"] if c["allowed"]}

    def test_both_standalone_buys_win_under_the_combined_limit(self):
        self.assertEqual(funded("case_293"), {"ad_13": 60, "ad_12": 60})
        self.assertEqual(self.allowed("case_293", "scope_291", "scope_292"),
                         {("boston",): 8, ("bundle",): 17, ("boston", "seattle"): 20})

    def test_bundle_wins_when_each_market_has_a_limit(self):
        self.assertEqual(funded("case_442"), {"ad_13": 42, "ad_12": 58})
        self.assertEqual(self.allowed("case_442", "scope_293", "scope_294", 12), {("boston",): 8, ("bundle",): 17})


class Figures(unittest.TestCase):
    def test_quoted_figures_need_a_source(self):
        request = {"budget_usd": 100}
        self.assertEqual(untraced("It costs $4.33, 54.1% delivered.", [{"cost": 4.3312, "share": 0.5405}], request, [60]), [])
        self.assertEqual(untraced("It costs $4.40.", [{"cost": 4.3312}], request, [60]), ["$4.40"])


class FillOrder(unittest.TestCase):
    """Right ads, wrong split: the cheaper market must be questioned when it is left with room."""

    def asked(self, texas, california):
        tools = CaseTools(STORE, "case_10")
        tools.tool_compute_metrics([
            {"ad_id": c["ad_id"], "scope_id": c["scope_id"],
             "outcome_report_ids": [r["outcome"]["report_id"] for r in c["rows"]],
             "secondary_report_ids": [r["secondary"]["report_id"] for r in c["rows"]]}
            for c in solve(STORE.case("case_10"))["candidates"] if c["eligible"]])
        rows = {(x["scope_id"], x["ad_id"]): x for x in (tools._metric(m, []) for m in tools.metrics)}
        split = {("scope_36", "ad_41"): texas, ("scope_42", "ad_41"): california}
        return [q for q in tools._questions(list(rows.values()), rows, split, 0, (), [], []) if "split you want" in q]

    def test_costlier_market_filled_first(self):
        self.assertEqual(len(self.asked(77, 100)), 1)
        self.assertEqual(self.asked(74, 103), [])


if __name__ == "__main__":
    unittest.main()
