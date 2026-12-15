"""Trace the figures quoted in a rationale back to evidence, tool results or the plan itself."""
import json
import re


def numbers(value):
    if isinstance(value, bool) or value is None:
        return set()
    if isinstance(value, (int, float)):
        return {float(value)}
    if isinstance(value, str):
        return {float(n.replace(",", "")) for n in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", value)}
    items = value.values() if isinstance(value, dict) else value
    return set().union(*map(numbers, items)) if value else set()


def untraced(rationale, results, request, amounts, others=()):
    """Percentages and dollar amounts in the text that match nothing known, at the precision they are quoted."""
    known = numbers(results) | numbers(request) | numbers(list(others)) | {float(a) for a in amounts}
    known |= {float(sum(amounts)), float(request["budget_usd"]) - sum(amounts)}
    known |= {k * 100 for k in known if 0 < abs(k) < 1}  # a share of 0.5405 may be quoted as 54.1%
    out = []
    for text in re.findall(r"\$\d+(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?%", rationale):
        digits = text.strip("$%").replace(",", "")
        places = len(digits.partition(".")[2])
        if not any(abs(float(digits) - abs(k)) <= 0.51 * 10 ** -places for k in known):
            out.append(text)
    return out


def from_row(row, results, request):
    amounts = [a["allocation_usd"] for a in json.loads(row["allocations_json"])]
    return untraced(row["rationale"], results, request, amounts, [json.loads(row["decision_metrics_json"])])
