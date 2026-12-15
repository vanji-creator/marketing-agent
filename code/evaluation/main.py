"""Review every scored case and write evaluation.md and usage_report.md: python evaluation/main.py

The evaluator reads each saved plan and its traces. It recomputes the decision with separate rules
code that the planner never sees, then checks evidence, report choice, comparisons, money and wording.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from agent import config
from agent.checker import check
from agent.constraints import parse
from agent.evidence import Store, is_operational
from agent.figures import from_row
from agent.pipeline import PLANS, funded
from agent.solver import solve
from agent.tools import ASKS_CREATIVE, ASKS_TEST, TEST_FIELDS, CaseTools
from agent.tracing import TRACES, read


def trace_path(name):
    """Traces live under build/ while working and under traces/ inside the submission."""
    for root in (TRACES, HERE.parent / "traces"):
        if (root / name).exists():
            return root / name
    return None


def tool_steps(record):
    steps = []
    for run in record["runs"]:
        path = trace_path(run["trace"])
        steps += [(run["role"], e["name"], e["arguments"], e["result"]) for e in read(path)
                  if e["event"] == "tool_call"] if path else []
    return steps


def review(store, record):
    """Return (verdict, problems, notes) for one case."""
    row, case = record["row"], store.case(record["case_id"])
    steps = tool_steps(record)
    used = [name for _, name, _, _ in steps]
    problems, judgement, notes = [], [], []

    if "get_case_evidence" not in used:
        problems.append("never opened the case evidence")
    data = {k: json.loads(v) for k, v in row.items() if k.endswith("_json")}
    cited = {e["source_id"] for e in data["evidence_refs_json"]}
    for s in case["scopes"]:
        for rows in s["ads"].values():
            for r in rows:
                for o in r["all_outcomes"]:
                    if o["report_id"] in cited and is_operational(o) and (s["scope"]["scope_id"], r["delivery"]["ad_id"]) in funded(row):
                        notes.append(f"{o['report_id']} is an operational count; check it is only context")

    rules = parse(case)
    errors = check(store, row)
    if errors and rules["needs_creative_review"]:
        # The rules code cannot read artwork. Retest with only the model's creative rejections applied.
        chosen = {ad for _, ad in funded(row)}
        candidates = {c["ad_id"] for c in solve(case)["candidates"] if c["eligible"]}
        retest = check(store, row, {ad: "creative condition" for ad in candidates - chosen})
        if not retest:
            judgement.append("numbers agree once the ads rejected on creative grounds are removed")
            errors = []
            if "get_creatives" not in used:
                problems.append("decided on creative grounds without opening the creatives")
    problems += errors

    if record["decided"].startswith("planner decided"):
        judgement.append("the two planners disagreed and the planner decided")
    elif rules["needs_creative_review"]:
        judgement.append(record["decided"])
    visible = {t["comparison_id"] for s in case["scopes"] for rows in s["ads"].values() for r in rows for t in r["tests"]}
    analyzed = {c["comparison_id"] for c in data["comparisons_json"] if c["status"] == "analyzed"}
    if visible and not analyzed:
        judgement.append("a completed test is visible but the plan does not analyze it")

    left, tools = float(row["unallocated_budget_usd"]), CaseTools(store, record["case_id"])
    proposed = [c for c in data["comparisons_json"] if c["status"] == "proposed"]
    for c in data["comparisons_json"]:
        given = [k for k in TEST_FIELDS if c.get(k) is not None]
        if given and (c["status"] == "analyzed" or not tools.priced_test()):
            judgement.append("test cost fields with no test price in the request")
        elif c.get("fits_budget") is not None and c.get("estimated_cost_usd") is not None and \
                c["fits_budget"] != (c["estimated_cost_usd"] <= left + 0.005):
            judgement.append("the test budget check does not match the money left")
    if proposed and not data["creative_recommendations_json"]:
        judgement.append("a test is proposed without the exact creative edit")
    if not data["creative_recommendations_json"] and ASKS_CREATIVE.search(case["request"]["question"]):
        judgement.append("the request asks what the creative should keep or change, but no entry records it")
    gate = re.search(r"test for (ad_\d+) only if the current cohort has a settled count of zero", case["request"]["question"])
    if gate:
        settled = [r["outcome"]["count"] for s in case["scopes"] if s["scope"]["eligible"] == 1
                   for r in s["ads"].get(gate.group(1), []) if r["outcome"]]
        if bool(proposed) != (bool(settled) and None not in settled and sum(settled) == 0):
            judgement.append("the follow-up test does not follow the account note")
    elif not proposed and data["comparisons_json"] and ASKS_TEST.search(case["request"]["question"]):
        judgement.append("the request asks for a next test, but none is proposed")

    odd = from_row(row, [res for _, name, _, res in steps if name != "submit_plan"], case["request"])
    if odd:
        judgement.append(f"figures in the rationale with no matching evidence: {', '.join(odd)}")
    plan = ", ".join(f"{ad} ${usd:g}" for (_, ad), usd in funded(row).items()) or "nothing funded"
    steps_text = " > ".join(dict.fromkeys(used)) or "no trace found"
    fine = ("numbers agree once", "both models agree")
    verdict = "fail" if problems else "review" if any(not j.startswith(fine) for j in judgement) else "pass"
    reason = "; ".join(problems or judgement or ["recomputed metrics, limits and allocation all match"])
    return verdict, reason, plan, steps_text, notes


def usage_report(records):
    by_model, roles, missing = defaultdict(Counter), Counter(), 0
    for r in records:
        for run in r["runs"]:
            by_model[run["model"]].update({**run["usage"], "cost": run["cost_inr"]})
            roles[run["role"]] += 1
    notes_file = HERE.parent / "creative_reading_usage.json"
    reading = json.loads(notes_file.read_text()) if notes_file.exists() else None
    total = Counter()
    for c in by_model.values():
        total.update(c)
    n = len(records)
    out = ["# Token usage report", "", f"Full run behind `output.csv`: {n} requests. Provider: Sarvam AI (Token Factory API).", "",
           "Token counts come from the API response of every call. Cost uses Sarvam's published rupee prices, so the invoice may "
           "differ slightly. Output tokens include reasoning.", "",
           "| Model | Calls | Input tokens | Cached input | Output tokens | Total tokens | Cost (INR) |", "|---|---:|---:|---:|---:|---:|---:|"]

    def line(name, c):
        return (f"| {name} | {c['calls']:,} | {c['input']:,} | {c['cached']:,} | {c['output']:,} | "
                f"{c['input'] + c['output']:,} | {c['cost']:.2f} |")

    out += [line(m, c) for m, c in sorted(by_model.items())]
    out += [line("**Planning total**", total), "", "## Average per request", "",
            f"- Calls: {total['calls'] / n:.1f}", f"- Input tokens: {total['input'] / n:,.0f}",
            f"- Output tokens: {total['output'] / n:,.0f}", f"- Total tokens: {(total['input'] + total['output']) / n:,.0f}",
            f"- Cost: INR {total['cost'] / n:.3f}", "", "## What the calls were for", ""]
    names = {"plan": "first plans", "review": "second opinions on creative cases", "decide": "decisions between two differing plans",
             "recheck": "checks of the explanation when both models fund the same ads"}
    out += [f"- {names[k]}: {v} runs" for k, v in roles.items()]
    if reading:
        out += ["", "## One-time creative reading", "", f"{reading['files']} image and video files were read once with "
                f"{reading['model']} and reused by every case: {reading['calls']} calls, {reading['input']:,} input tokens, "
                f"{reading['output']:,} output tokens, INR {reading['cost']:.2f}. This is not in the table above."]
    old_file = HERE / "replaced_plans.json"
    if old_file.exists():
        old = json.loads(old_file.read_text())
        spent = Counter()
        for c in old["by_model"].values():
            spent.update(c)
        everything = total + spent
        out += ["", "## Replaced plans", "", f"All {n} cases were planned in one full run. {len(old['cases'])} of them were then "
                "planned again with improved checks. The tables above count only the plans in `output.csv`. The plans they "
                "replaced used:", "", "| Model | Calls | Input tokens | Cached input | Output tokens | Total tokens | Cost (INR) |",
                "|---|---:|---:|---:|---:|---:|---:|"]
        out += [line(m, c) for m, c in sorted(old["by_model"].items())]
        out += [line("**Planning total with replaced plans**", everything), "",
                f"That is {(everything['input'] + everything['output']) / n:,.0f} tokens and INR {everything['cost'] / n:.3f} per request.",
                "", "Replanned cases: " + ", ".join(old["cases"]) + "."]
    out += ["", "Prices used (INR per 1M tokens: input, cached input, output):", ""]
    out += [f"- {m}: {', '.join(map(str, config.PRICES_INR.get(m, ('not set',))))}" for m in sorted(by_model)]
    return "\n".join(out) + "\n"


def main():
    store = Store()
    plans = PLANS if PLANS.exists() else HERE.parent / "traces" / "plans"
    records = [json.loads((plans / f"{c}.json").read_text(encoding="utf-8")) for c in store.scored_ids if (plans / f"{c}.json").exists()]
    results = [(r["case_id"], *review(store, r)) for r in records]
    count = Counter(r[1] for r in results)
    lines = ["# Evaluation", "", f"{len(results)} of {len(store.scored_ids)} scored cases reviewed: "
             f"{count['pass']} pass, {count['review']} review, {count['fail']} fail.", "",
             "- **pass**: evidence, recomputed metrics, limits, comparisons and allocation all hold.",
             "- **review**: the rules hold, but the decision rests on a judgement worth a human look.",
             "- **fail**: at least one check does not hold. The reason says which.", "",
             "The allocation check compares the plan with separate rules code that the planner never sees. The two share the data "
             "loader, so this shows agreement between two methods, not proof against an answer key. Artwork conditions cannot be "
             "recomputed, so those cases rely on the model's reading and a second model.", "",
             "| Case | Verdict | Plan | Reason | Steps |", "|---|---|---|---|---|"]
    for cid, verdict, reason, plan, steps, notes in results:
        text = "; ".join([reason, *notes]).replace("|", "/")
        lines.append(f"| {cid} | {verdict} | {plan} | {text} | {steps} |")
    (HERE / "evaluation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (HERE / "usage_report.md").write_text(usage_report(records), encoding="utf-8")
    print(dict(count))
    for cid, verdict, reason, plan, *_ in results:
        if verdict != "pass":
            print(f"{cid} {verdict}: {plan} | {reason[:260]}")


if __name__ == "__main__":
    main()
