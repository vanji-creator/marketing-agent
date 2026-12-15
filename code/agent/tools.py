"""Tools the model can choose from. They look things up, do arithmetic and refuse impossible plans.

No tool ranks ads, picks a report or recommends a decision. Those choices belong to the model.
"""
import ast
import json
import math
import operator
import re
from datetime import date, timedelta
from itertools import combinations

from .constraints import ROUTINE
from .evidence import is_operational
from .figures import untraced
from .render import _num, dumps

TEST_FIELDS = ("estimated_cost_usd", "available_for_test_usd", "fits_budget", "fits_deadline")
_TEST = r"(?:arm|arms|slot|slots|experiment|setup|test)"
PRICED_TEST = re.compile(rf"\$\d[^.]{{0,80}}\b{_TEST}\b|\b{_TEST}\b[^.]{{0,80}}\$\d", re.I)
ASKS_CREATIVE = re.compile(r"keep visible|\brefresh\b|should stay|must survive|need to retain|must be retained|preserve for|later approved run|"
                           r"suggest one idea|which on-screen wording", re.I)
ASKS_TEST = re.compile(r"\b(next|follow-up|later|clean|controlled|useful|future)\b[^.?]{0,30}\b(test|comparison|edit)\b|"
                       r"\b(test|propose)\b[^.?]{0,12}\b(one|a single)\b", re.I)
MONEY_ONLY = ("The available stock supports only", "Boston operations cleared")  # amounts, with no creative condition

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.USub: operator.neg}


def _expr(node):
    if isinstance(node, ast.Expression):
        return _expr(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_expr(node.left), _expr(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_expr(node.operand))
    raise ValueError("only numbers with + - * / and parentheses are allowed")


def meets(num, den, op, limit):
    """Cross-multiplied so a result exactly on the limit is not lost to rounding."""
    return num * 100 <= limit * den + 1e-9 if op == "<=" else num * 100 >= limit * den - 1e-9


class CaseTools:
    """Tool implementations bound to one case, so a call can never reach another case's records."""

    def __init__(self, store, case_id, notes=None):
        self.store, self.case_id = store, case_id
        self.case = store.case(case_id)
        self.req = self.case["request"]
        self.notes = notes or {}
        self.peers = store.peers(case_id)
        self.accepted = None
        self.submissions = []
        self._questions_seen = False
        self.metrics = []
        self._last_fill = None
        self._combos = []
        self._tests = []
        self.results = []

    def call(self, name, args):
        fn = getattr(self, "tool_" + name, None)
        if fn is None:
            return {"error": f"unknown tool {name}"}
        try:
            result = fn(**{k: self._decode(v) for k, v in args.items()})
            if name != "submit_plan":
                self.results.append(result)
            return result
        except (TypeError, KeyError, ValueError, AttributeError, ZeroDivisionError) as e:
            return {"error": f"{type(e).__name__}: {e}. Check the arguments and try again."}

    @staticmethod
    def _decode(value):
        """Models sometimes send a list as JSON text. Read it instead of failing the call."""
        if isinstance(value, str) and value.strip()[:1] in ("[", "{"):
            return json.loads(value)
        return value

    # ---- lookups -------------------------------------------------------------------------

    def _delivery(self, r):
        d = r["delivery"]
        out = {k: d[k] for k in ("delivery_id", "ad_id", "delivery_date", "impressions", "clicks", "spend_usd")}
        if d["video_starts"] is not None:
            out["video_starts"] = d["video_starts"]
        out["outcome_reports"] = [
            {k: v for k, v in (("report_id", o["report_id"]), ("event", o["event"]), ("stage", o["stage"]),
                               ("count", o["count"]), ("reported_on", o["reported_on"]),
                               ("settles_on", o["settles_on"]), ("definition", o["measurement_definition"]))
             if v is not None or k == "count"} for o in r["all_outcomes"]]
        out["secondary_reports"] = [
            {k: v for k, v in s.items() if k != "delivery_id" and (v is not None or k == "numerator")}
            for s in r["all_secondary"]]
        if r["tests"]:
            out["ab_test"] = [{"comparison_id": t["comparison_id"], "arm_id": t["arm_id"]} for t in r["tests"]]
        return out

    def tool_get_case_evidence(self):
        scopes, ads = [], {}
        for s in self.case["scopes"]:
            sc = {k: v for k, v in s["scope"].items() if k not in ("case_id", "eligible") and v is not None}
            sc["eligible"] = s["scope"]["eligible"] == 1
            sc["deliveries"] = [self._delivery(r) for rows in s["ads"].values() for r in rows]
            for ad in s["ads"]:
                info = self.store.ads[ad]
                ads[ad] = {"copy": info["ad_copy"], "cta": info["cta"]}
            current = {lim["limit_id"] for lim in s["active_limits"].values()}
            sc["ad_limits"] = [{"status": "in effect" if lim["limit_id"] in current else "replaced, no longer applies",
                                **{k: v for k, v in lim.items() if k != "scope_id" and v is not None}}
                               for lim in s["all_limits"]]
            scopes.append(sc)
        return {"as_of": self.req["as_of"], "note": "Only records published by as_of are shown.", "ads": ads, "scopes": scopes}

    def tool_get_ab_tests(self):
        tests, windows = {}, self._windows()
        for s in self.case["scopes"]:
            for rows in s["ads"].values():
                for r in rows:
                    for t in r["tests"]:
                        arm = tests.setdefault(t["comparison_id"], {}).setdefault(t["arm_id"], {
                            "changed_element": t["changed_element"], "held_fixed": t["held_fixed"],
                            "assignment_method": t["assignment_method"], "reported_on": t["reported_on"],
                            "deliveries": []})
                        arm["deliveries"].append({
                            "delivery_id": t["delivery_id"], "ad_id": r["delivery"]["ad_id"],
                            "scope_id": s["scope"]["scope_id"], "audience": s["scope"]["audience"],
                            "scope_eligible": s["scope"]["eligible"] == 1, "spend_usd": r["delivery"]["spend_usd"],
                            "copy": self.store.ads[r["delivery"]["ad_id"]]["ad_copy"],
                            "cta": self.store.ads[r["delivery"]["ad_id"]]["cta"]})
                        if t["delivery_id"] in windows:
                            arm["deliveries"][-1]["played_window_s"] = windows[t["delivery_id"]][1:]
        return {"completed_tests": tests} if tests else {"completed_tests": {}, "note": "No completed test is visible."}

    def _windows(self):
        """{delivery_id: (ad_id, start seconds, end seconds)} for deliveries with playback reports."""
        out = {}
        for s in self.case["scopes"]:
            for ad, rows in s["ads"].items():
                for r in rows:
                    if r["segments"]:
                        out[r["delivery"]["delivery_id"]] = (ad, min(g["segment_start_ms"] for g in r["segments"]) / 1000,
                                                             max(g["segment_end_ms"] for g in r["segments"]) / 1000)
        return out

    def _played(self, ad_id, notes):
        """What viewers of each delivery could see, cut from the notes by the reported playback window."""
        def within(items, a, b):
            return [i for i in (items or []) if i.get("from_s") is None or (i["from_s"] < b and (i["to_s"] or i["from_s"]) > a)]

        return [{"delivery_id": did, "played_from_s": a, "played_to_s": b,
                 "text_in_window": [i["text"] for i in within(notes.get("visible_text"), a, b)],
                 "shots_in_window": [i["shows"] for i in within(notes.get("shots"), a, b)]}
                for did, (ad, a, b) in self._windows().items() if ad == ad_id]

    def tool_get_creatives(self, ad_ids):
        out = []
        for ad_id in ad_ids:
            ad = self.store.ads.get(ad_id)
            if ad is None or ad["campaign_id"] != self.req["campaign_id"]:
                out.append({"ad_id": ad_id, "error": "not part of this campaign"})
                continue
            files = [p for p in ad["media_path"].split("\n") if p]
            out.append({"ad_id": ad_id, "brand": ad["brand"], "source": ad["ad_source"], "copy": ad["ad_copy"],
                        "cta": ad["cta"], "media": [
                            {"file": p.rsplit("/", 1)[-1], "kind": "video" if p.endswith(".mp4") else "image",
                             "visual_notes": self.notes.get(p) or "Not inspected. Do not claim anything about it."}
                            for p in files] or "text only"})
            videos = [p for p in files if p.endswith(".mp4") and self.notes.get(p)]
            played = self._played(ad_id, self.notes[videos[0]]) if videos else []
            if played:
                out[-1]["footage_that_played"] = played
        return {"creatives": out}

    def tool_get_video_segments(self, delivery_ids):
        known = {r["delivery"]["delivery_id"]: r for s in self.case["scopes"] for rows in s["ads"].values() for r in rows}
        out = {}
        for did in delivery_ids:
            out[did] = [{"segment_report_id": g["segment_report_id"], "start_ms": g["segment_start_ms"],
                         "end_ms": g["segment_end_ms"], "playbacks_at_start": g["playbacks_at_start"],
                         "playbacks_at_end": g["playbacks_at_end"], "cta_clicks": g["cta_clicks"]}
                        for g in known[did]["segments"]] if did in known else "not a delivery in this case"
        return {"segments": out}

    def tool_get_peer_ads(self):
        return {"use": "Ideas, or a benchmark only when goal, audience and window match. Never fundable.",
                "peer_deliveries": [dict(self._delivery(r), brand=r["ad"]["brand"], copy=r["ad"]["ad_copy"],
                                         cta=r["ad"]["cta"], audience=r["scope"]["audience"],
                                         region=r["scope"]["region"], channel=r["scope"]["channel"])
                                    for r in self.peers]}

    # ---- arithmetic ----------------------------------------------------------------------

    def tool_calculate(self, calculations):
        out = []
        for c in calculations:
            label = c.get("label")
            try:
                out.append({"label": label, **self._calc(c)})
            except (KeyError, TypeError, ValueError, ZeroDivisionError, SyntaxError) as e:
                out.append({"label": label, "error": f"{type(e).__name__}: {e}"})
        return {"results": out}

    def _calc(self, c):
        kind = c["kind"]
        if kind == "expression":
            return {"value": round(_expr(ast.parse(c["expression"], mode="eval")), 4)}
        if kind == "cost_per_outcome":
            return {"value": round(c["spend"] / c["outcomes"], 4) if c["outcomes"] else None, "unit": "USD"}
        if kind == "limit_check":
            rate = 100 * c["numerator"] / c["denominator"]
            return {"rate_percent": round(rate, 4), "meets_limit": meets(c["numerator"], c["denominator"], c["operator"], c["limit"]),
                    "margin_points": round(c["limit"] - rate if c["operator"] == "<=" else rate - c["limit"], 4)}
        if kind == "count_allowed_at_limit":
            exact = c["limit"] * c["denominator"] / 100
            return {"value": math.floor(exact + 1e-9) if c["operator"] == "<=" else math.ceil(exact - 1e-9)}
        if kind == "net_value":
            net = c["outcomes"] * (c["value_per_outcome"] - c.get("incentive", 0)) - c["spend"]
            return {"net_usd": round(net, 2), "net_per_dollar": round(net / c["spend"], 4)}
        if kind == "projected_outcomes":
            n = math.floor(c["price"] * c["outcomes"] / c["spend"] + 1e-9)
            res = {"whole_outcomes": n}
            if "value_per_outcome" in c:
                res["projected_net_usd"] = round(n * (c["value_per_outcome"] - c.get("incentive", 0)) - c["price"], 2)
            return res
        raise ValueError(f"unknown kind {kind}")

    def tool_compute_metrics(self, metrics):
        """Results for the reports the model chose, in the model's order. Kept for submit_plan."""
        errors = []
        rows = [x for x in (self._metric(m, errors) for m in metrics) if x]
        for m, _ in ((m, x) for m in metrics for x in rows if (m["ad_id"], m["scope_id"]) == (x["ad_id"], x["scope_id"])):
            key = (m["ad_id"], m["scope_id"])
            self.metrics = [k for k in self.metrics if (k["ad_id"], k["scope_id"]) != key] + [m]
        out = {"results": [self._summary(x) for x in rows]}
        if errors:
            out["errors"] = errors
        return out

    def _summary(self, x):
        primary, per_dollar = self._primary(x), self._per_dollar(x)
        return {"ad_id": x["ad_id"], "scope_id": x["scope_id"], "scope_eligible": x["eligible"],
                "spend_usd": _num(x["spend"]), "outcomes": x["n"], "outcome_status": x["n_status"],
                self.req["objective"]: None if primary is None else round(primary, 4),
                "result_per_dollar": None if per_dollar is None else round(per_dollar, 6),
                self.req["secondary_metric"]: None if x["rate"] is None else f"{x['rate']:.2f}% ({x['num']}/{x['den']})",
                "secondary_status": x["s_status"], "meets_limit": x["meets"],
                "scope_cap_usd": x["scope_cap"], "ad_cap_usd": x["ad_cap"]}

    def tool_fill_budget(self, priority, shared_caps=(), whole_blocks=False):
        """Fund the model's list in the model's order until a cap or the budget binds."""
        budget = left = float(self.req["budget_usd"])
        scopes = {s["scope"]["scope_id"]: s for s in self.case["scopes"]}
        used, shared, out = {}, [dict(s, used=0.0) for s in shared_caps], []
        for p in priority:
            sid, ad = p["scope_id"], p["ad_id"]
            if sid not in scopes:
                out.append({**p, "error": "unknown scope"})
                continue
            rooms = {"budget left": left}
            if scopes[sid]["scope"]["max_spend_usd"] is not None:
                rooms["scope cap"] = scopes[sid]["scope"]["max_spend_usd"] - used.get(sid, 0)
            lim = scopes[sid]["active_limits"].get(ad)
            if lim and lim["max_spend_usd"] is not None:
                rooms[f"ad cap {lim['limit_id']}"] = lim["max_spend_usd"]
            for s in shared:
                if ad in s["ad_ids"]:
                    rooms["shared cap"] = s["cap_usd"] - s["used"]
            if p.get("max_usd") is not None:
                rooms["your own maximum"] = p["max_usd"]
            binding = min(rooms, key=rooms.get)
            amount = max(round(rooms[binding], 2), 0)
            if whole_blocks and lim and lim["max_spend_usd"] is not None and amount < lim["max_spend_usd"]:
                out.append({"ad_id": ad, "scope_id": sid, "usd": 0, "stopped_by": f"block does not fit: {binding}"})
                continue
            left -= amount
            used[sid] = used.get(sid, 0) + amount
            for s in shared:
                if ad in s["ad_ids"]:
                    s["used"] += amount
            out.append({"ad_id": ad, "scope_id": sid, "usd": _num(amount), "stopped_by": binding})
        result = {"budget_usd": _num(budget), "fills": out, "unallocated_usd": _num(left)}
        funded = sorted((f["scope_id"], f["ad_id"], f["usd"]) for f in out if f.get("usd"))
        if left > 0.005 and funded == self._last_fill:
            result["note"] = (f"Same funded plan as your previous call. The ads you added have no room, so ${_num(left)} "
                              "stays unallocated under this order. Trying more ads in full scopes cannot change that.")
        self._last_fill = funded
        return result

    def tool_compare_options(self, options, cannot_combine=(), each_market_limit_pct=None):
        """Total every combination of fixed options. The model supplies the options and picks the winner."""
        if not 1 <= len(options) <= 8:
            raise ValueError("send 1 to 8 options")
        names = [o["name"] for o in options]
        unknown = sorted({n for pair in cannot_combine for n in pair} - set(names))
        if len(set(names)) < len(names) or unknown:
            raise ValueError(f"option names must be unique and match cannot_combine {unknown}")
        scopes = {s["scope"]["scope_id"]: s for s in self.case["scopes"]}
        self._combos = []
        budget, op, limit = float(self.req["budget_usd"]), self.req["secondary_operator"], float(self.req["secondary_limit_pct"])
        out = []
        for size in range(1, len(options) + 1):
            for combo in combinations(options, size):
                picked = {o["name"] for o in combo}
                problems = [f"{a} and {b} cannot be combined" for a, b in cannot_combine if {a, b} <= picked]
                by_ad, by_scope = {}, {}
                for b in (b for o in combo for b in o["bookings"]):
                    if b["scope_id"] not in scopes:
                        raise ValueError(f"unknown scope {b['scope_id']}")
                    key = (b["scope_id"], b["ad_id"])
                    by_ad[key] = by_ad.get(key, 0) + b["usd"]
                    by_scope.setdefault(b["scope_id"], []).append(b)
                spend = sum(by_ad.values())
                if spend > budget + 0.005:
                    problems.append(f"${_num(spend)} is above the ${_num(budget)} budget")
                for (sid, ad), usd in by_ad.items():
                    lim = scopes[sid]["active_limits"].get(ad)
                    if lim and lim["max_spend_usd"] is not None and usd > lim["max_spend_usd"] + 0.005:
                        problems.append(f"{ad} is above its ad cap of ${_num(lim['max_spend_usd'])}")
                markets = []
                for sid, bs in by_scope.items():
                    scope = scopes[sid]["scope"]
                    if scope["eligible"] != 1:
                        problems.append(f"{sid} is not eligible")
                    if scope["max_spend_usd"] is not None and sum(b["usd"] for b in bs) > scope["max_spend_usd"] + 0.005:
                        problems.append(f"{sid} is above its scope cap of ${_num(scope['max_spend_usd'])}")
                    num, den = sum(b["secondary_count"] for b in bs), sum(b["secondary_base"] for b in bs)
                    markets.append({"scope_id": sid, "rate_pct": _num(100 * num / den)})
                    if each_market_limit_pct is not None and not meets(num, den, op, each_market_limit_pct):
                        problems.append(f"{sid} misses the {_num(each_market_limit_pct)}% limit for each market")
                every = [b for bs in by_scope.values() for b in bs]
                num, den = sum(b["secondary_count"] for b in every), sum(b["secondary_base"] for b in every)
                if not meets(num, den, op, limit):
                    problems.append(f"misses the combined {_num(limit)}% limit")
                self._combos.append(({k: round(v, 2) for k, v in by_ad.items()}, sum(b["outcomes"] for b in every), sorted(picked), not problems))
                out.append({"options": sorted(picked), "spend_usd": _num(spend), "outcomes": sum(b["outcomes"] for b in every),
                            "combined_rate_pct": _num(100 * num / den), "secondary_count": num, "secondary_base": den,
                            "markets": markets, "allowed": not problems, "problems": problems})
        return {"combinations": out}

    def tool_plan_test(self, arms, media_per_arm_usd, available_usd, fixed_fees_usd=0, start_date=None,
                       recipients_per_arm=None, recipients_per_arm_per_day=None, recipients_available_per_arm=None,
                       delivery_days=None, review_days=0, result_deadline=None):
        cost = round(arms * media_per_arm_usd + fixed_fees_usd, 2)
        out = {"estimated_cost_usd": _num(cost), "available_for_test_usd": _num(available_usd),
               "fits_budget": cost <= available_usd + 1e-9, "shortfall_usd": _num(max(cost - available_usd, 0))}
        if recipients_per_arm and recipients_available_per_arm is not None:
            out["enough_recipients"] = recipients_per_arm <= recipients_available_per_arm
        if delivery_days is None and recipients_per_arm and recipients_per_arm_per_day:
            delivery_days = math.ceil(recipients_per_arm / recipients_per_arm_per_day)
        if start_date and delivery_days is not None:
            ready = date.fromisoformat(start_date) + timedelta(days=delivery_days + review_days)
            out.update(delivery_days=delivery_days, result_date=ready.isoformat())
            if result_deadline:
                out["fits_deadline"] = ready <= date.fromisoformat(result_deadline)
        self._tests.append(out)
        return out

    # ---- submission ----------------------------------------------------------------------

    def tool_submit_plan(self, allocations, evidence, rationale, creative_recommendations=(),
                         comparisons=(), shared_caps=(), answers_to_review=None):
        metrics = self.metrics
        evidence = [{**e, "source_id": i.strip()} for e in evidence for i in re.split(r"[;,]", e["source_id"]) if i.strip()]
        errors, questions, rows = self._review(allocations, metrics, evidence, rationale,
                                               creative_recommendations, comparisons, shared_caps)
        self.submissions.append({"allocations": allocations, "errors": errors, "questions": questions,
                                 "answers": answers_to_review})
        if errors:
            return {"accepted": False, "must_fix": errors, "also_consider": questions}
        if questions and not self._questions_seen:
            self._questions_seen = True
            return {"accepted": False, "review_questions": questions,
                    "next": "Decide for yourself. Revise the plan, or submit it again with your reasons in "
                            "answers_to_review."}
        self.accepted = self._row(allocations, rows, evidence, rationale, creative_recommendations, comparisons)
        return {"accepted": True}

    def _metric(self, m, errors):
        """Compute one metric row from the reports the model chose."""
        sid, ad = m["scope_id"], m["ad_id"]
        s = next((s for s in self.case["scopes"] if s["scope"]["scope_id"] == sid), None)
        if s is None or ad not in s["ads"]:
            errors.append(f"{ad} has no delivery in {sid}")
            return None
        outs, secs, dels = [], [], []
        want_o, want_s = set(m["outcome_report_ids"]), set(m["secondary_report_ids"])
        for r in s["ads"][ad]:
            o = [x for x in r["all_outcomes"] if x["report_id"] in want_o]
            q = [x for x in r["all_secondary"] if x["report_id"] in want_s]
            if len(o) > 1 or len(q) > 1:
                listed = "; ".join(f"{z['report_id']} counts {z.get('event') or z.get('metric')}" for z in o + q)
                errors.append(f"{ad} in {sid}: {r['delivery']['delivery_id']} needs one {self.req['success_event']} "
                              f"report and one {self.req['secondary_metric']} report. You sent: {listed}")
                return None
            if o or q:
                dels.append(r["delivery"])
                outs += o
                secs += q
            want_o -= {x["report_id"] for x in o}
            want_s -= {x["report_id"] for x in q}
        if want_o or want_s:
            own = [z["report_id"] for r in s["ads"][ad] for z in r["all_outcomes"] + r["all_secondary"]]
            errors.append(f"{ad} in {sid}: {sorted(want_o | want_s)} belong to another ad or scope. Its own reports are {own}")
            return None
        for o in outs:
            if o["event"] != self.req["success_event"]:
                errors.append(f"{o['report_id']} counts {o['event']}, not the request's {self.req['success_event']}")
                return None
        for q in secs:
            if q["metric"] != self.req["secondary_metric"]:
                errors.append(f"{q['report_id']} measures {q['metric']}, not {self.req['secondary_metric']}")
                return None
        whole = bool(dels) and len(outs) == len(dels)
        n = sum(o["count"] for o in outs) if whole and all(o["count"] is not None for o in outs) else None
        n_status = "confirmed" if n is not None else "pending" if any(o["count"] is None for o in outs) else "unavailable"
        num = den = None
        s_status = "unavailable"
        if dels and len(secs) == len(dels):
            den = sum(q["denominator"] for q in secs)
            if all(q["numerator"] is not None for q in secs):
                num = sum(q["numerator"] for q in secs)
                s_status = "confirmed" if den else "unavailable"
            else:
                s_status = "pending"
        spend = round(sum(d["spend_usd"] for d in dels), 2)
        value = m.get("value_per_outcome_usd")
        if not value and self.req["outcome_value_usd"]:
            value = float(self.req["outcome_value_usd"])
        if not value and self.req["objective"] == "net_value":
            errors.append(f"{ad} in {sid}: net value needs value_per_outcome_usd. The request or a limit note states it")
            return None
        incentive = float(self.req["incentive_cost_usd"] or 0)
        op, limit = self.req["secondary_operator"], float(self.req["secondary_limit_pct"])
        lim = s["active_limits"].get(ad)
        return {"ad_id": ad, "scope_id": sid, "eligible": s["scope"]["eligible"] == 1, "spend": spend, "n": n,
                "n_status": n_status, "num": num, "den": den, "s_status": s_status,
                "rate": 100 * num / den if s_status == "confirmed" else None,
                "meets": meets(num, den, op, limit) if s_status == "confirmed" else None,
                "value": value, "incentive": incentive, "outs": outs, "secs": secs,
                "scope_cap": s["scope"]["max_spend_usd"], "ad_cap": lim["max_spend_usd"] if lim else None}

    def _primary(self, x):
        obj = self.req["objective"]
        if x["n"] is None:
            return None
        if obj == "cost_per_outcome":
            return x["spend"] / x["n"] if x["n"] else None
        if obj == "net_value":
            return None if x["value"] is None else x["n"] * (x["value"] - x["incentive"]) - x["spend"]
        return x["n"]

    def _per_dollar(self, x):
        if not x["n"] or not x["spend"]:
            return None
        rate = x["n"] / x["spend"]
        if self.req["objective"] == "net_value":
            return None if x["value"] is None else rate * (x["value"] - x["incentive"])
        return rate

    def _review(self, allocations, metrics, evidence, rationale, creative, comparisons, shared_caps):
        errors, questions = [], []
        rows = [x for x in (self._metric(m, errors) for m in metrics) if x]
        by_key = {(x["scope_id"], x["ad_id"]): x for x in rows}
        budget, total, per_scope, funded = float(self.req["budget_usd"]), 0.0, {}, {}
        for a in allocations:
            key, usd = (a["scope_id"], a["ad_id"]), a["usd"]
            x = by_key.get(key)
            if usd <= 0:
                errors.append(f"{a['ad_id']} in {a['scope_id']}: leave out ads that get no money")
                continue
            if key in funded:
                errors.append(f"{key} is listed twice")
            funded[key] = usd
            if x is None:
                errors.append(f"call compute_metrics for {a['ad_id']} in {a['scope_id']} before funding it")
                continue
            if not x["eligible"]:
                errors.append(f"{a['scope_id']} is not eligible for this booking")
            if x["meets"] is not True:
                errors.append(f"{a['ad_id']} in {a['scope_id']} does not have a confirmed pass on the secondary limit")
            if not x["n"]:
                errors.append(f"{a['ad_id']} in {a['scope_id']} has no confirmed qualifying outcome")
            if x["ad_cap"] is not None and usd > x["ad_cap"] + 0.005:
                errors.append(f"{a['ad_id']} in {a['scope_id']} is above its active ad cap of ${x['ad_cap']}")
            per_scope[key[0]] = per_scope.get(key[0], 0) + usd
            if x["scope_cap"] is not None and per_scope[key[0]] > x["scope_cap"] + 0.005:
                errors.append(f"{key[0]} is above its scope cap of ${x['scope_cap']}")
            total += usd
        if total > budget + 0.005:
            errors.append(f"allocations add up to ${total}, above the ${budget} budget")
        for s in shared_caps:
            if sum(usd for (_, ad), usd in funded.items() if ad in s["ad_ids"]) > s["cap_usd"] + 0.005:
                errors.append(f"allocations are above the shared cap of ${s['cap_usd']} you listed")
        errors += self._source_errors(evidence, creative, comparisons)
        errors += self._test_cost_errors(comparisons, budget - total)
        odd = untraced(rationale, self.results, self.req, [a["usd"] for a in allocations])
        if odd:
            errors.append(f"no tool result supports {', '.join(odd)} in the rationale. Use calculate, or leave the figure out")
        words = len(rationale.split())
        if not 10 <= words <= 75:
            errors.append(f"the rationale has {words} words. Write 25 to 60")
        internal = re.findall(r"\b(?:scope|ad-limit|outcome-report|secondary-report|delivery)_\d+", rationale)
        if internal:
            errors.append(f"the client does not know {sorted(set(internal))}. Use market names and plain words")
        for c in comparisons:
            if len((c.get("finding") or "").split()) > 90:
                errors.append("shorten each comparison finding to 70 words or fewer")
        if not errors:
            questions = self._questions(rows, by_key, funded, budget - total, shared_caps, comparisons, creative)
        return errors, questions, rows

    def _questions(self, rows, by_key, funded, left, shared_caps, comparisons, creative):
        """Facts the plan may have missed. They never say what the answer should be."""
        q = []
        for s in self.case["scopes"]:
            for ad, dels in s["ads"].items():
                key = (s["scope"]["scope_id"], ad)
                if s["scope"]["eligible"] == 1 and key not in by_key:
                    q.append(f"{ad} in {key[0]} is eligible to book but has no computed metrics. Why?")
                x = by_key.get(key)
                if x is None:
                    continue
                for r in dels:
                    did = r["delivery"]["delivery_id"]
                    chosen = [o for o in x["outs"] if o["delivery_id"] == did]
                    same = [o for o in r["all_outcomes"] if o["event"] == self.req["success_event"]]
                    if not chosen and same:
                        q.append(f"{did} also delivered {ad} in {key[0]} but is left out of its metric. Is that right?")
                    if len(same) > 1 and chosen:
                        ids = ", ".join(f"{o['report_id']} ({o['reported_on']})" for o in same)
                        q.append(f"{did} has several outcome reports: {ids}. You used {chosen[0]['report_id']}. "
                                 "Read each definition and confirm it is the settled one.")
                    if any(is_operational(o) for o in chosen):
                        q.append(f"{chosen[0]['report_id']} is described as a dashboard export. Is it a settled count?")
                    newest = [z for z in r["all_secondary"] if z["metric"] == self.req["secondary_metric"]]
                    used = [z for z in x["secs"] if z["delivery_id"] == did]
                    if used and newest and used[0]["report_id"] != newest[-1]["report_id"]:
                        q.append(f"{newest[-1]['report_id']} is a later secondary report for {did} than the one you used.")
        scored = [(self._per_dollar(x), x) for x in rows if x["eligible"] and x["meets"] and self._per_dollar(x)]
        for v, x in scored:
            for w, y in scored:
                kx, ky = (x["scope_id"], x["ad_id"]), (y["scope_id"], y["ad_id"])
                if ky in funded and kx not in funded and self._could_take(x, v, kx[0] == ky[0], by_key, funded, shared_caps):
                    if math.isclose(v, w, rel_tol=1e-9):
                        q.append(f"{kx[1]} and {ky[1]} have exactly equal results per dollar. What evidence beyond "
                                 "the numbers (approval notes, copy, artwork) makes you choose between them?")
                    elif v > w:
                        q.append(f"{kx[1]} in {kx[0]} returns more per dollar than funded {ky[1]} in {ky[0]} and passes "
                                 "the limit. What rules it out?")
        def room(x):
            key, caps = (x["scope_id"], x["ad_id"]), []
            if x["scope_cap"] is not None:
                caps.append(x["scope_cap"] - sum(u for (sid, _), u in funded.items() if sid == key[0]))
            if x["ad_cap"] is not None:
                caps.append(x["ad_cap"] - funded[key])
            caps += [c["cap_usd"] - sum(u for (_, ad), u in funded.items() if ad in c["ad_ids"])
                     for c in shared_caps if x["ad_id"] in c["ad_ids"]]
            return min(caps, default=math.inf)

        booked = [(v, x) for v, x in scored if (x["scope_id"], x["ad_id"]) in funded]
        for v, x in booked if not self._combos else ():
            for w, y in booked:
                if v > w * (1 + 1e-9) and room(x) > 0.005:
                    move = min(room(x), funded[(y["scope_id"], y["ad_id"])])
                    q.append(f"{x['ad_id']} in {x['scope_id']} returns more per dollar than {y['ad_id']} in {y['scope_id']}. "
                             f"${_num(move)} could move from the second to the first within the budget and every cap. Is there a "
                             "reason to leave it where it is, or is that the split you want?")
        if self._combos:
            plan = {k: round(v, 2) for k, v in funded.items()}
            mine = next((n for spend, n, _, _ in self._combos if spend == plan), None)
            if mine is None:
                q.append("The allocation does not match any combination you totalled with compare_options. Is that intended?")
            for _, n, names, allowed in self._combos:
                if mine is not None and allowed and n > mine:
                    q.append(f"{' plus '.join(names)} projects {_num(n)} outcomes and passes the checks you set. Your plan "
                             f"projects {_num(mine)}. What rules it out?")
        elif left > 0.005:
            for v, x in scored:
                key = (x["scope_id"], x["ad_id"])
                room = [left]
                if x["scope_cap"] is not None:
                    room.append(x["scope_cap"] - sum(u for (sid, _), u in funded.items() if sid == key[0]))
                if x["ad_cap"] is not None:
                    room.append(x["ad_cap"] - funded.get(key, 0))
                for s in shared_caps:
                    if x["ad_id"] in s["ad_ids"]:
                        room.append(s["cap_usd"] - sum(u for (_, ad), u in funded.items() if ad in s["ad_ids"]))
                if min(room) > 0.005:
                    q.append(f"${_num(left)} is unallocated while {key[1]} in {key[0]} passes the limit on its settled result and "
                             f"has ${_num(min(room))} of room for new money. Caps cover new spend only, so past spend does not "
                             "use them up, and a what-if does not change today's result. What is the reason to hold it?")
        if re.search(r"\beach option at most once\b", self.req["question"], re.I) and not self._combos:
            q.append("The request offers fixed options that can each be bought once. Which combinations did you total? "
                     "compare_options lists them all.")
        for note in self._notes_to_read(funded):
            q.append(note)
        if re.search(r"\b(a|an|one|single|next|future|priced|follow-up)\b[^.]{0,40}\btest\b|comparison|A/B|experiment", self.req["question"]) and not comparisons:
            q.append("The request mentions a test or comparison, but the plan has none. Is that intended?")
        seen = sorted({t["comparison_id"] for sc in self.case["scopes"] for rows in sc["ads"].values() for r in rows for t in r["tests"]})
        if seen and not any(c["status"] == "analyzed" for c in comparisons):
            q.append(f"{seen} is a completed test in this case, but comparisons has no analyzed entry. If it bears on the "
                     "request or your rationale, add one. If not, say why.")
        proposed = any(c["status"] == "proposed" for c in comparisons)
        gate = re.search(r"test for (ad_\d+) only if the current cohort has a settled count of zero", self.req["question"])
        if gate:
            counts = [x["n"] for x in rows if x["ad_id"] == gate.group(1) and x["eligible"]]
            q.append(f"The account note allows a follow-up test for {gate.group(1)} only after a settled count of zero. The count "
                     f"you used is {counts} (None means pending). The plan {'proposes' if proposed else 'does not propose'} a "
                     "test. Does that follow the note?")
        if not gate and not proposed and comparisons and ASKS_TEST.search(self.req["question"]):
            q.append("The request also asks what to test or edit next, but there is no proposed comparison. Is that intended?")
        if not creative and ASKS_CREATIVE.search(self.req["question"]):
            q.append("The request asks what the creative should keep or change, but creative_recommendations is empty. Should "
                     "the answer be recorded there, with the exact element?")
        limits = [lim for s in self.case["scopes"] if s["scope"]["eligible"] == 1 for lim in s["active_limits"].values()
                  if not lim["reason"].startswith(ROUTINE + MONEY_ONLY)]
        if proposed and limits:
            q.append(f"The approval notes {sorted({lim['limit_id'] for lim in limits})} restrict this placement. Would every arm "
                     "of the proposed test be allowed to run under them?")
        if proposed and not creative:
            q.append("You propose a test but creative_recommendations is empty. What exact edit would it try, on which ad?")
        return list(dict.fromkeys(q))

    def _could_take(self, x, value, same_scope, by_key, funded, shared_caps):
        """Whether moving money to x is possible without taking it from an ad that does at least as well."""
        def better(key):
            other = by_key.get(key)
            w = self._per_dollar(other) if other else None
            return w is not None and w >= value * (1 - 1e-9)

        if x["ad_cap"] == 0:
            return False
        if x["scope_cap"] is not None:
            kept = sum(u for k, u in funded.items() if k[0] == x["scope_id"] and better(k))
            if x["scope_cap"] - kept <= 0.005 and not (same_scope and any(
                    k[0] == x["scope_id"] and math.isclose(self._per_dollar(by_key[k]) or 0, value, rel_tol=1e-9)
                    for k in funded if k in by_key)):
                return False
        for s in shared_caps:
            if x["ad_id"] in s["ad_ids"]:
                if s["cap_usd"] - sum(u for k, u in funded.items() if k[1] in s["ad_ids"] and better(k)) <= 0.005:
                    return False
        return True

    def _notes_to_read(self, funded):
        for s in self.case["scopes"]:
            for ad, lim in s["active_limits"].items():
                if (s["scope"]["scope_id"], ad) in funded and not lim["reason"].startswith(ROUTINE + MONEY_ONLY):
                    yield (f"{lim['limit_id']} sets conditions on {ad}: \"{lim['reason']}\" How does this ad meet each one?")

    def _source_errors(self, evidence, creative, comparisons):
        from .checker import visible_ids
        allowed = visible_ids(self.store, self.case)
        used = [e["source_id"] for e in evidence] + [c["source_id"] for c in creative if c.get("source_id")]
        errors = [f"{s} is not a source ID. Use {self.case_id} for the request, {self.req['campaign_id']} for the brief, "
                  "or the exact report, delivery, scope, limit, test or ad ID" for s in dict.fromkeys(used) if s not in allowed]
        if not evidence:
            errors.append("cite at least one source")
        ads = {a["ad_id"] for a in self.store.ads.values() if a["campaign_id"] == self.req["campaign_id"]}
        errors += [f"{c['ad_variant_id']} is not an ad in this campaign. Name the existing ad the edit applies to"
                   for c in creative if c.get("ad_variant_id") is not None and c["ad_variant_id"] not in ads]
        known = {cid: set(arms) for cid, arms in self.tool_get_ab_tests()["completed_tests"].items()}
        if known and not any(c["status"] == "analyzed" for c in comparisons) and re.search(
                r"\b(completed|finished|latest|settled)\b[^.]{0,40}\b(test|comparison|pilot|experiment)\b|\bcompleted arms\b|"
                r"\b(what|whether) the (test|comparison|pilot|experiment)\b", self.req["question"], re.I):
            errors.append(f"the request asks about a completed test and {sorted(known)} is visible. Call get_ab_tests and add "
                          "an analyzed comparison. Say if an arm includes an ineligible audience")
        for c in comparisons:
            if c["status"] == "analyzed":
                if c.get("comparison_id") not in known:
                    errors.append(f"{c.get('comparison_id')} is not a completed test you can see")
                elif not set(c["arms"]) <= known[c["comparison_id"]]:
                    errors.append(f"use the recorded arm IDs {sorted(known[c['comparison_id']])}")
                if not c.get("finding"):
                    errors.append("an analyzed comparison needs a finding")
            elif c.get("comparison_id") is not None:
                errors.append("a proposed test needs a null comparison_id")
            elif not c.get("decision_rule"):
                errors.append("a proposed test needs a decision_rule")
        return errors

    def priced_test(self):
        """Whether the request or an approval note states what a test costs."""
        notes = [lim["reason"] for s in self.case["scopes"] for lim in s["active_limits"].values()]
        return any(PRICED_TEST.search(t) for t in (self.req["question"], *notes))

    def _test_cost_errors(self, comparisons, left):
        errors = []
        for c in comparisons:
            given = [k for k in TEST_FIELDS if c.get(k) is not None]
            if not given:
                continue
            if c["status"] == "analyzed":
                errors.append(f"leave {', '.join(given)} out of the analyzed test. Those fields price a future test")
            elif not self.priced_test():
                errors.append(f"the request states no test price, so leave out {', '.join(given)}")
            else:
                match = [t for t in self._tests if all(k not in given or t.get(k) == c[k] for k in TEST_FIELDS)]
                if not match:
                    errors.append(f"{', '.join(given)} must come from one plan_test result")
                elif abs(match[-1]["available_for_test_usd"] - left) > 0.005:
                    errors.append(f"the money available for a test is what this rollout leaves, ${_num(left)}. Run plan_test with it")
        return errors

    def _cited(self, rows, allocations, evidence):
        """The model's own citations plus every report, scope and limit behind its saved metrics."""
        refs = [{"source_id": e["source_id"], "detail": e["detail"]} for e in evidence]
        seen = {e["source_id"] for e in refs}
        scopes = {s["scope"]["scope_id"]: s for s in self.case["scopes"]}
        funded = {(a["scope_id"], a["ad_id"]) for a in allocations}

        def add(source_id, detail):
            if source_id not in seen:
                seen.add(source_id)
                refs.append({"source_id": source_id, "detail": detail})

        for x in rows:
            scope = scopes[x["scope_id"]]["scope"]
            where = f"{x['ad_id']} in {scope['region']}"
            for o in x["outs"]:
                add(o["report_id"], f"{where}: " + ("outcome count pending" if o["count"] is None else f"{o['count']} qualifying outcomes"))
            for q in x["secs"]:
                add(q["report_id"], f"{where}: " + (f"{self.req['secondary_metric'].replace('_', ' ')} pending" if q["numerator"] is None
                                                    else f"{self.req['secondary_metric'].replace('_', ' ')} {q['numerator']} of {q['denominator']}"))
            if (x["scope_id"], x["ad_id"]) in funded:
                if scope["max_spend_usd"] is not None:
                    add(x["scope_id"], f"{scope['region']} spend is capped at ${_num(scope['max_spend_usd'])}")
                lim = scopes[x["scope_id"]]["active_limits"].get(x["ad_id"])
                if lim and lim["max_spend_usd"] is not None:
                    add(lim["limit_id"], f"{where} is capped at ${_num(lim['max_spend_usd'])}")
        return refs

    def _row(self, allocations, rows, evidence, rationale, creative, comparisons):
        req = self.req
        unit = "count" if req["objective"] == "max_confirmed_outcomes" else "USD"
        metrics = []
        for x in rows:
            primary = self._primary(x)
            status = "unavailable" if x["n_status"] == "confirmed" and primary is None else x["n_status"]
            metrics.append({
                "ad_variant_id": x["ad_id"], "scope": {"scope_id": x["scope_id"]}, "spend_usd": _num(x["spend"]),
                "qualifying_outcomes": x["n"],
                "primary": {"name": req["objective"], "value": _num(primary), "unit": unit, "status": status},
                "secondary": {"name": req["secondary_metric"], "value": _num(x["rate"]), "unit": "percent",
                              "status": x["s_status"], "numerator": x["num"], "denominator": x["den"],
                              "operator": req["secondary_operator"], "limit": _num(float(req["secondary_limit_pct"])),
                              "meets_limit": x["meets"]}})
        total = sum(a["usd"] for a in allocations)
        return {
            "case_id": req["case_id"],
            "allocations_json": dumps([{"ad_variant_id": a["ad_id"], "scope": {"scope_id": a["scope_id"]},
                                        "allocation_usd": _num(a["usd"])} for a in allocations]),
            "unallocated_budget_usd": _num(float(req["budget_usd"]) - total),
            "decision_metrics_json": dumps(metrics),
            "creative_recommendations_json": dumps([dict(c) for c in creative]),
            "comparisons_json": dumps([{**c, "comparison_id": c.get("comparison_id")} for c in comparisons]),
            "evidence_refs_json": dumps(self._cited(rows, allocations, evidence)),
            "rationale": " ".join(rationale.split()),
        }


def _obj(props, required):
    return {"type": "object", "properties": props, "required": required}


def _arr(item):
    return {"type": "array", "items": item}


_S, _N, _I, _B = {"type": "string"}, {"type": "number"}, {"type": "integer"}, {"type": "boolean"}
_SHARED = _arr(_obj({"ad_ids": _arr(_S), "cap_usd": _N}, ["ad_ids", "cap_usd"]))


def _tool(name, description, props=None, required=()):
    return {"type": "function", "function": {"name": name, "description": description,
                                             "parameters": _obj(props or {}, list(required))}}


SCHEMAS = [
    _tool("get_case_evidence", "Scopes (eligibility, caps), deliveries, outcome and secondary reports with their "
          "definitions, and ad limits for this request. Start here."),
    _tool("get_ab_tests", "Completed A/B tests in this case: what changed, what was fixed, and which deliveries and "
          "audiences each arm really used."),
    _tool("get_creatives", "Ad copy, button label, media type and visual notes.", {"ad_ids": _arr(_S)}, ["ad_ids"]),
    _tool("get_video_segments", "Playback and CTA clicks by timestamp window for video deliveries.",
          {"delivery_ids": _arr(_S)}, ["delivery_ids"]),
    _tool("get_peer_ads", "Ads and reports from similar brands."),
    _tool("compute_metrics", "Results for each ad from the reports you choose: spend, outcomes, the request's objective, "
          "result per dollar, secondary rate, limit pass and caps. Choose one success-event report and one secondary "
          "report per delivery. Include every ad in an eligible scope in one call. The results are saved for "
          "submit_plan, and a new call replaces that ad's entry. Set value_per_outcome_usd only when the request gives "
          "an ad its own value.",
          {"metrics": _arr(_obj({"ad_id": _S, "scope_id": _S, "outcome_report_ids": _arr(_S),
                                 "secondary_report_ids": _arr(_S), "value_per_outcome_usd": _N},
                                ["ad_id", "scope_id", "outcome_report_ids", "secondary_report_ids"]))}, ["metrics"]),
    _tool("calculate", "Other exact arithmetic, such as what-ifs, totals and projections. Send every calculation you need in one call. Inputs by kind: "
          "cost_per_outcome(spend,outcomes); limit_check(numerator,denominator,operator,limit); "
          "count_allowed_at_limit(denominator,operator,limit); net_value(spend,outcomes,value_per_outcome,incentive); "
          "projected_outcomes(price,spend,outcomes, optional value_per_outcome and incentive for projected net); "
          "expression(expression) for any other + - * / arithmetic.",
          {"calculations": _arr(_obj({
              "label": _S, "kind": {"type": "string", "enum": [
                  "cost_per_outcome", "limit_check", "count_allowed_at_limit", "net_value", "projected_outcomes",
                  "expression"]},
              "spend": _N, "outcomes": _N, "numerator": _N, "denominator": _N, "limit": _N,
              "operator": {"type": "string", "enum": ["<=", ">="]}, "price": _N, "value_per_outcome": _N,
              "incentive": _N, "expression": _S}, ["label", "kind"]))}, ["calculations"]),
    _tool("fill_budget", "Fund the ads you choose, in the order you choose, until the budget or a cap binds. Scope and "
          "ad caps are applied for you. Pass caps stated only in the question as shared_caps. Set whole_blocks for "
          "bookings that cannot be split.",
          {"priority": _arr(_obj({"ad_id": _S, "scope_id": _S, "max_usd": _N}, ["ad_id", "scope_id"])),
           "shared_caps": _SHARED, "whole_blocks": _B}, ["priority"]),
    _tool("compare_options", "Use when the request offers fixed options with projected counts, each bought at most once. "
          "Totals every combination and checks it against the budget, caps and limits. Copy the projected counts from the "
          "request, one booking per ad and market. List options that overlap in cannot_combine, as pairs of names. Set "
          "each_market_limit_pct only when the request also limits each market.",
          {"options": _arr(_obj({"name": _S, "bookings": _arr(_obj(
              {"ad_id": _S, "scope_id": _S, "usd": _N, "outcomes": _N, "secondary_count": _N, "secondary_base": _N},
              ["ad_id", "scope_id", "usd", "outcomes", "secondary_count", "secondary_base"]))}, ["name", "bookings"])),
           "cannot_combine": _arr(_arr(_S)), "each_market_limit_pct": _N}, ["options"]),
    _tool("plan_test", "Cost, budget fit and result date for a future test. Use it only when the request or an approval note "
          "states test prices. available_usd is the budget left after your rollout.",
          {"arms": _I, "media_per_arm_usd": _N, "available_usd": _N, "fixed_fees_usd": _N, "start_date": _S,
           "recipients_per_arm": _I, "recipients_per_arm_per_day": _I, "recipients_available_per_arm": _I,
           "delivery_days": _I, "review_days": _I, "result_deadline": _S},
          ["arms", "media_per_arm_usd", "available_usd"]),
    _tool("submit_plan", "Submit the final plan. It returns errors to fix or questions to think about.", {
        "allocations": _arr(_obj({"ad_id": _S, "scope_id": _S, "usd": _N}, ["ad_id", "scope_id", "usd"])),
        "creative_recommendations": _arr(_obj({"ad_variant_id": {"type": ["string", "null"]}, "element": _S,
                                               "proposed_change": _S, "reference": _S, "reason": _S, "source_id": _S},
                                              ["ad_variant_id", "element", "proposed_change"])),
        "comparisons": _arr(_obj({"status": {"type": "string", "enum": ["analyzed", "proposed"]},
                                  "comparison_id": {"type": ["string", "null"]}, "arms": _arr(_S), "varied": _arr(_S),
                                  "held_fixed": _arr(_S), "finding": _S, "decision_rule": _S,
                                  "estimated_cost_usd": _N, "available_for_test_usd": _N, "fits_budget": _B,
                                  "fits_deadline": _B}, ["status", "comparison_id", "arms", "varied", "held_fixed"])),
        "evidence": _arr(_obj({"source_id": _S, "detail": _S}, ["source_id", "detail"])),
        "shared_caps": _SHARED, "rationale": _S, "answers_to_review": _S},
        ["allocations", "evidence", "rationale"]),
]


def as_text(result):
    return json.dumps(result, ensure_ascii=False, separators=(",", ":"))
