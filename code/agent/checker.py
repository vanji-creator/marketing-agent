"""Deterministic checks on a finished plan row. An empty list means the plan passed."""
import json

from .evidence import is_operational
from .solver import solve

HEADER = ["case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json",
          "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale"]
JSON_FIELDS = [h for h in HEADER if h.endswith("_json")]
STATUSES = {"confirmed", "pending", "unavailable", "partial_window", "projected"}


def visible_ids(store, case):
    """Every source a plan for this case may cite."""
    req = case["request"]
    ids = {req["case_id"], req["campaign_id"]}
    for s in case["scopes"]:
        ids.add(s["scope"]["scope_id"])
        ids |= {lim["limit_id"] for lim in s["all_limits"]}
        for rows in s["ads"].values():
            for r in rows:
                ids.add(r["delivery"]["delivery_id"])
                ids |= {o["report_id"] for o in r["all_outcomes"] + r["all_secondary"]}
                ids |= {t["comparison_id"] for t in r["tests"]}
                ids |= {g["segment_report_id"] for g in r["segments"]}
    ids |= {a["ad_id"] for a in store.ads.values() if a["campaign_id"] == req["campaign_id"]}
    for r in store.peers(req["case_id"]):
        ids |= {r["delivery"]["delivery_id"], r["scope"]["scope_id"]}
        ids |= {o["report_id"] for o in r["all_outcomes"] + r["all_secondary"]}
    return ids


def check(store, row, excluded_ads=None):
    errors = []
    if list(row) != HEADER:
        errors.append("columns do not match the required header")
        return errors
    if row["case_id"] not in store.requests:
        return [f"unknown case_id {row['case_id']}"]
    data = {}
    for f in JSON_FIELDS:
        try:
            data[f] = json.loads(row[f])
        except ValueError:
            errors.append(f"{f} is not valid JSON")
            continue
        if not isinstance(data[f], list) or not all(isinstance(x, dict) for x in data[f]):
            errors.append(f"{f} is not an array of objects")
        if "\n" in row[f]:
            errors.append(f"{f} spans several lines")
    if errors:
        return errors

    case = store.case(row["case_id"])
    req = case["request"]
    plan = solve(case, excluded_ads)
    by_key = {(c["scope_id"], c["ad_id"]): c for c in plan["candidates"]}
    errors += _check_money(data["allocations_json"], row, req, plan, by_key)
    errors += _check_metrics(data["decision_metrics_json"], req, by_key, data["allocations_json"])
    errors += _check_sources(store, case, data)
    if not row["rationale"].strip():
        errors.append("rationale is empty")
    return errors


def _check_money(allocs, row, req, plan, by_key):
    errors, total, per_scope, seen = [], 0.0, {}, set()
    for a in allocs:
        key = (a["scope"]["scope_id"], a["ad_variant_id"])
        usd = a["allocation_usd"]
        if key in seen:
            errors.append(f"{key} is allocated twice")
        seen.add(key)
        c = by_key.get(key)
        if c is None:
            errors.append(f"{key} has no delivery in this case")
            continue
        if usd <= 0:
            errors.append(f"{key} has a non-positive amount")
        if c["blockers"]:
            errors.append(f"{key} cannot be funded: {'; '.join(c['blockers'])}")
        if c["ad_cap"] is not None and usd > c["ad_cap"] + 0.005:
            errors.append(f"{key} exceeds its ad cap of {c['ad_cap']}")
        per_scope[key[0]] = per_scope.get(key[0], 0) + usd
        if c["scope_cap"] is not None and per_scope[key[0]] > c["scope_cap"] + 0.005:
            errors.append(f"{key[0]} exceeds its scope cap of {c['scope_cap']}")
        total += usd
    for s in plan["rules"]["shared_caps"]:
        used = sum(a["allocation_usd"] for a in allocs if a["ad_variant_id"] in s["ads"])
        if used > s["cap"] + 0.005:
            errors.append(f"shared cap of {s['cap']} is exceeded")
    if plan["rules"]["single_block"]:
        if len(allocs) > 1:
            errors.append("only one complete block may be booked")
        for a in allocs:
            c = by_key.get((a["scope"]["scope_id"], a["ad_variant_id"]))
            if c and c.get("block_price") is not None and abs(a["allocation_usd"] - c["block_price"]) > 0.005:
                errors.append("a block must be booked at its full signed price")
    if abs(total + float(row["unallocated_budget_usd"]) - float(req["budget_usd"])) > 0.005:
        errors.append("allocations plus unallocated budget do not equal the request budget")
    mine = {(a["scope"]["scope_id"], a["ad_variant_id"]): a["allocation_usd"] for a in allocs}
    best = {(c["scope_id"], c["ad_id"]): usd for c, usd in plan["allocations"]}
    if mine != best:
        errors.append(f"allocation differs from the solver's plan {best}")
    return errors


def _check_metrics(metrics, req, by_key, allocs):
    errors, covered = [], set()
    for m in metrics:
        key = (m["scope"]["scope_id"], m["ad_variant_id"])
        covered.add(key)
        c = by_key.get(key)
        if c is None:
            errors.append(f"metric for {key} has no matching delivery")
            continue
        p, s = m["primary"], m["secondary"]
        for part in (p, s):
            if part["status"] not in STATUSES:
                errors.append(f"{key} uses an unknown status {part['status']}")
        want = {"cost_per_outcome": c["cost_per_outcome"], "net_value": c["net_value"],
                "max_confirmed_outcomes": c["outcomes"]}.get(p["name"])
        if p["status"] != "projected" and not _close(p["value"], want):
            errors.append(f"{key} primary value {p['value']} should be {want}")
        if s["name"] == req["secondary_metric"]:
            if not _close(s["value"], c["rate"]):
                errors.append(f"{key} secondary value {s['value']} should be {c['rate']}")
            if s["meets_limit"] != c["meets_limit"]:
                errors.append(f"{key} meets_limit should be {c['meets_limit']}")
            if s["status"] != c["secondary_status"]:
                errors.append(f"{key} secondary status should be {c['secondary_status']}")
            if s["operator"] != req["secondary_operator"] or float(s["limit"]) != float(req["secondary_limit_pct"]):
                errors.append(f"{key} states the wrong secondary limit")
    for a in allocs:
        if (a["scope"]["scope_id"], a["ad_variant_id"]) not in covered:
            errors.append(f"funded ad {a['ad_variant_id']} has no decision metric")
    return errors


def _check_sources(store, case, data):
    errors, allowed = [], visible_ids(store, case)
    used = [e.get("source_id") for e in data["evidence_refs_json"]]
    used += [r["source_id"] for r in data["creative_recommendations_json"] if r.get("source_id")]
    errors += [f"cites {s}, which is not visible evidence for this case" for s in used if s not in allowed]
    if not used:
        errors.append("no evidence is cited")
    tests = {}
    operational = set()
    for s in case["scopes"]:
        for rows in s["ads"].values():
            for r in rows:
                operational |= {o["report_id"] for o in r["all_outcomes"] if is_operational(o)}
                for t in r["tests"]:
                    tests.setdefault(t["comparison_id"], set()).add(t["arm_id"])
    for c in data["comparisons_json"]:
        if c["status"] == "analyzed":
            if c["comparison_id"] not in tests:
                errors.append(f"comparison {c['comparison_id']} is not available at the cutoff")
            elif not set(c["arms"]) <= tests[c["comparison_id"]]:
                errors.append(f"comparison {c['comparison_id']} lists unknown arms")
            if not c.get("finding"):
                errors.append("an analyzed comparison needs a finding")
        elif c["status"] == "proposed":
            if c["comparison_id"] is not None:
                errors.append("a proposed test must use a null comparison_id")
            if not c.get("decision_rule"):
                errors.append("a proposed test needs a decision_rule")
        else:
            errors.append(f"unknown comparison status {c['status']}")
    return errors


def _close(a, b):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= 0.0051
