"""Turns a solved case into one output.csv row. Numbers and sources come from code only."""
import json


def dumps(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _num(x, digits=2):
    if x is None:
        return None
    x = round(x, digits)
    return int(x) if x == int(x) else x


def metrics(plan, req):
    unit = "count" if req["objective"] == "max_confirmed_outcomes" else "USD"
    field = {"cost_per_outcome": "cost_per_outcome", "net_value": "net_value",
             "max_confirmed_outcomes": "outcomes"}[req["objective"]]
    out = []
    for c in plan["candidates"]:
        if not c["eligible"]:
            continue
        status = c["primary_status"]
        if status == "confirmed" and c[field] is None:
            status = "unavailable"  # a settled zero leaves cost per outcome undefined
        out.append({
            "ad_variant_id": c["ad_id"], "scope": {"scope_id": c["scope_id"]},
            "spend_usd": _num(c["spend"]), "qualifying_outcomes": c["outcomes"],
            "primary": {"name": req["objective"], "value": _num(c[field]), "unit": unit, "status": status},
            "secondary": {"name": req["secondary_metric"], "value": _num(c["rate"]), "unit": "percent",
                          "status": c["secondary_status"], "numerator": c["numerator"],
                          "denominator": c["denominator"], "operator": req["secondary_operator"],
                          "limit": _num(float(req["secondary_limit_pct"])), "meets_limit": c["meets_limit"]},
        })
    return out


def evidence(plan, req):
    refs = [{"source_id": req["case_id"], "detail": (
        f"${_num(float(req['budget_usd']))} budget and {req['secondary_metric']} "
        f"{req['secondary_operator']} {_num(float(req['secondary_limit_pct']))}%")}]
    for c in plan["candidates"]:
        if not c["eligible"]:
            continue
        for r in c["rows"]:
            o, s = r["outcome"], r["secondary"]
            if o:
                n = "pending" if o["count"] is None else o["count"]
                refs.append({"source_id": o["report_id"], "detail":
                             f"{c['ad_id']} in {c['region']}: {n} qualifying outcomes"})
            if s:
                n = "pending" if s["numerator"] is None else s["numerator"]
                refs.append({"source_id": s["report_id"], "detail":
                             f"{c['ad_id']} in {c['region']}: {n} of {s['denominator']} reviewed"})
        if c["limit_id"]:
            refs.append({"source_id": c["limit_id"], "detail": f"{c['ad_id']} is capped at ${_num(c['ad_cap'])}"})
    return refs


def rules_rationale(plan):
    if not plan["allocations"]:
        return "Hold the full budget. No eligible ad clears every check at the cutoff."
    parts = [f"${_num(usd)} to {c['ad_id']} in {c['region']}" for c, usd in plan["allocations"]]
    return f"Fund {' and '.join(parts)}. Leave ${_num(plan['unallocated'])} unallocated."


def row(plan, req, creative=(), comparisons=(), rationale=None, extra_refs=()):
    allocs = [{"ad_variant_id": c["ad_id"], "scope": {"scope_id": c["scope_id"]}, "allocation_usd": _num(usd)}
              for c, usd in plan["allocations"]]
    return {
        "case_id": req["case_id"], "allocations_json": dumps(allocs),
        "unallocated_budget_usd": _num(plan["unallocated"]),
        "decision_metrics_json": dumps(metrics(plan, req)),
        "creative_recommendations_json": dumps(list(creative)),
        "comparisons_json": dumps(list(comparisons)),
        "evidence_refs_json": dumps(evidence(plan, req) + list(extra_refs)),
        "rationale": rationale or rules_rationale(plan),
    }
