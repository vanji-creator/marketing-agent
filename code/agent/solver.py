"""Independent reference plan for evaluation and tests. The agent never sees its output.

It cannot judge creatives, so when two ads tie exactly it reports `tied` instead of picking a
meaningful winner. The order used inside a tie only keeps the reference reproducible.
"""
import math

from .constraints import parse


def _pool(rows):
    """Combine deliveries of one ad in one scope. One unsettled part leaves the whole unsettled."""
    spend = round(sum(r["delivery"]["spend_usd"] for r in rows), 2)
    outs = [r["outcome"] for r in rows]
    secs = [r["secondary"] for r in rows]
    if any(o is None for o in outs):
        n, n_status = None, "unavailable"
    elif any(o["count"] is None for o in outs):
        n, n_status = None, "pending"
    else:
        n, n_status = sum(o["count"] for o in outs), "confirmed"
    if any(s is None for s in secs):
        num, den, s_status = None, None, "unavailable"
    elif any(s["numerator"] is None for s in secs):
        num, den, s_status = None, sum(s["denominator"] for s in secs), "pending"
    else:
        num, den = sum(s["numerator"] for s in secs), sum(s["denominator"] for s in secs)
        s_status = "confirmed" if den else "unavailable"
    return spend, n, n_status, num, den, s_status


def candidates(case, rules):
    req = case["request"]
    limit, op = float(req["secondary_limit_pct"]), req["secondary_operator"]
    default_value = float(req["outcome_value_usd"]) if req["outcome_value_usd"] else None
    incentive = float(req["incentive_cost_usd"]) if req["incentive_cost_usd"] else 0.0
    out = []
    for s in case["scopes"]:
        scope = s["scope"]
        for ad, rows in sorted(s["ads"].items()):
            spend, n, n_status, num, den, s_status = _pool(rows)
            meets = None
            if s_status == "confirmed":
                # Cross-multiplied so a result exactly on the limit is not lost to rounding.
                meets = num * 100 <= limit * den + 1e-9 if op == "<=" else num * 100 >= limit * den - 1e-9
            lim = s["active_limits"].get(ad)
            value = rules["ad_values"].get(ad, default_value)
            cand = {
                "scope_id": scope["scope_id"], "ad_id": ad, "region": scope["region"],
                "eligible": scope["eligible"] == 1, "scope_cap": scope["max_spend_usd"],
                "ad_cap": lim["max_spend_usd"] if lim else None,
                "limit_id": lim["limit_id"] if lim else None,
                "spend": spend, "outcomes": n, "primary_status": n_status,
                "numerator": num, "denominator": den, "secondary_status": s_status,
                "rate": 100 * num / den if s_status == "confirmed" else None, "meets_limit": meets,
                "cost_per_outcome": spend / n if n else None,
                "unit_value": value, "incentive": incentive,
                "net_value": n * (value - incentive) - spend if n is not None and value is not None else None,
                "rows": rows,
            }
            cand["blockers"] = _blockers(cand, req, rules)
            out.append(cand)
    return out


def _blockers(c, req, rules):
    why = []
    if not c["eligible"]:
        why.append("scope is not eligible")
    if c["scope_cap"] == 0:
        why.append("scope has no spend room")
    if c["ad_cap"] == 0:
        why.append("ad has a zero spend cap")
    if c["primary_status"] != "confirmed":
        why.append(f"primary result is {c['primary_status']}")
    elif c["outcomes"] == 0:
        why.append("confirmed zero qualifying outcomes")
    elif rules["min_outcomes"] and c["outcomes"] < rules["min_outcomes"]:
        why.append(f"below the required {rules['min_outcomes']} confirmed outcomes")
    if c["secondary_status"] != "confirmed":
        why.append(f"secondary result is {c['secondary_status']}")
    elif not c["meets_limit"]:
        why.append("misses the secondary limit")
    for metric in rules["zero_metrics"]:
        for r in c["rows"]:
            rep = r["other_secondary"].get(metric)
            if rep is None or rep["numerator"] is None or rep["numerator"] > 0:
                why.append(f"{metric} is not a confirmed zero")
    if req["objective"] == "net_value" and not rules["single_block"] and (c["net_value"] or 0) <= 0:
        why.append("net value is not positive")
    if c["ad_id"] in rules["excluded_ads"]:
        why.append(rules["excluded_ads"][c["ad_id"]])
    return why


def _efficiency(c, objective):
    """Objective earned per dollar. Higher is better."""
    per_dollar = c["outcomes"] / c["spend"] if c["spend"] else math.inf
    return per_dollar * (c["unit_value"] - c["incentive"]) if objective == "net_value" else per_dollar


def _best_menu_choice(menu, cands, budget, limit):
    """Most projected outcomes among the fixed choices that respect the budget, caps and limits."""
    found = {(c["region"], c["ad_id"]): c for c in cands if c["eligible"]}
    best, best_n = [], 0
    for choice in menu["choices"]:
        rows = [(found.get((region, ad)), usd, n, bad, base) for region, ad, usd, n, bad, base in choice]
        if not rows or any(c is None for c, *_ in rows) or sum(r[1] for r in rows) > budget:
            continue
        if any(cap is not None and usd > cap for c, usd, *_ in rows for cap in (c["ad_cap"], c["scope_cap"])):
            continue
        if sum(r[3] for r in rows) * 100 > limit * sum(r[4] for r in rows):
            continue
        if menu["each_market"] is not None and any(bad * 100 > menu["each_market"] * base for *_, bad, base in rows):
            continue
        if sum(r[2] for r in rows) > best_n:
            best, best_n = [(c, usd) for c, usd, *_ in rows], sum(r[2] for r in rows)
    return best


def solve(case, excluded_ads=None):
    rules = parse(case)
    rules["excluded_ads"].update(excluded_ads or {})
    req = case["request"]
    budget, objective = float(req["budget_usd"]), req["objective"]
    cands = candidates(case, rules)
    open_ = [c for c in cands if not c["blockers"]]
    ranked = []
    allocations = []
    if rules["menu"]:
        best = _best_menu_choice(rules["menu"], cands, budget, float(req["secondary_limit_pct"]))
        allocations = [(c, usd) for c, usd in best]
    elif rules["single_block"]:
        for c in open_:
            price = c["ad_cap"] if c["ad_cap"] is not None else budget
            if price > budget or (c["scope_cap"] is not None and price > c["scope_cap"]):
                c["blockers"].append("block price is above the available budget")
                continue
            c["block_price"] = price
            # The epsilon stops 12.0 from flooring to 11 after binary division.
            c["projected"] = math.floor(price * c["outcomes"] / c["spend"] + 1e-9)
            if objective == "net_value":
                c["projected_net"] = round(c["projected"] * (c["unit_value"] - c["incentive"]) - price, 2)
            c["score"] = c["projected_net"] if objective == "net_value" else c["projected"]
            if c["score"] <= 0:
                c["blockers"].append("projected result is not positive")
                continue
            ranked.append(c)
        ranked.sort(key=lambda c: (-c["score"], c["scope_id"], c["ad_id"]))
        if ranked:
            allocations.append((ranked[0], ranked[0]["block_price"]))
    else:
        for c in open_:
            c["score"] = _efficiency(c, objective)
        ranked = sorted(open_, key=lambda c: (-round(c["score"], 9), c["scope_id"], c["ad_id"]))
        left, scope_used = budget, {}
        shared = [dict(s, used=0.0) for s in rules["shared_caps"]]
        for c in ranked:
            room = [left]
            if c["scope_cap"] is not None:
                room.append(c["scope_cap"] - scope_used.get(c["scope_id"], 0))
            if c["ad_cap"] is not None:
                room.append(c["ad_cap"])
            room += [s["cap"] - s["used"] for s in shared if c["ad_id"] in s["ads"]]
            amount = round(min(room), 2)
            if amount <= 0:
                continue
            allocations.append((c, amount))
            left -= amount
            scope_used[c["scope_id"]] = scope_used.get(c["scope_id"], 0) + amount
            for s in shared:
                if c["ad_id"] in s["ads"]:
                    s["used"] += amount
    spent = sum(a for _, a in allocations)
    # An exact tie at the top means the numbers alone cannot choose between the ads.
    tied = len(ranked) > 1 and round(ranked[0]["score"], 9) == round(ranked[1]["score"], 9)
    return {"tied": tied, "needs_creative_review": rules["needs_creative_review"] or tied, "rules": rules, "candidates": cands, "ranked": ranked, "allocations": allocations,
            "unallocated": round(budget - spent, 2)}
