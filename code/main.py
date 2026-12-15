"""Campaign planner entry point: python main.py

Plans every scored case with the model and writes output.csv at the repository root. Finished cases
are kept in build/plans, so an interrupted run continues where it stopped.
`--rules-only` writes a no-model reference draft under build/ for comparison.
"""
import argparse
import csv
import shutil
import sys

from openai import OpenAIError

from agent import config
from agent.checker import HEADER, check
from agent.evidence import DATA, ROOT, Store
from agent.pipeline import Pipeline, write_output
from agent.render import row
from agent.solver import solve
from agent.vision import load_notes


def rules_only():
    store = Store()
    path = ROOT / "build" / "rules_only.csv"
    path.parent.mkdir(exist_ok=True)
    failed, review = 0, 0
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, HEADER, lineterminator="\n")
        out.writeheader()
        for case_id in store.scored_ids:
            plan = solve(store.case(case_id))
            r = row(plan, store.requests[case_id])
            errors = check(store, r)
            failed += bool(errors)
            review += plan["needs_creative_review"]
            for e in errors:
                print(f"{case_id}: {e}")
            out.writerow(r)
    print(f"{len(store.scored_ids)} draft plans written to {path}")
    print(f"failed checks: {failed}; waiting for creative review: {review}")
    return 1 if failed else 0


def check_setup():
    """Report what is ready, then confirm that each model can call a tool."""
    ok = True
    for label, good in (("Python 3.12 or later", sys.version_info >= (3, 12)), (f"dataset at {DATA}", DATA.exists()),
                        ("creative notes", bool(load_notes()))):
        print(f"{'ok  ' if good else 'FAIL'} {label}")
        ok &= good
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("note ffmpeg is missing. It is only needed to read new images or videos")
    tool = {"type": "function", "function": {"name": "ping", "description": "Reply to a setup check.", "parameters": {
        "type": "object", "properties": {"word": {"type": "string"}}, "required": ["word"]}}}
    api = config.client()
    print(f"     provider {config.BASE_URL}")
    for model in dict.fromkeys(m for m in (config.PLANNER, config.REVIEWER) if m != "none"):
        try:
            r = config.complete(api, model=model, messages=[{"role": "user", "content": "Call ping with the word ready."}],
                                tools=[tool], tool_choice="auto", temperature=0.2, max_tokens=1000,
                                **config.effort(config.EFFORT))
            good, detail = bool(r.choices[0].message.tool_calls), "answered without calling the tool"
        except OpenAIError as e:
            good, detail = False, str(e)[:200]
        print(f"{'ok  ' if good else 'FAIL'} {model} calls tools" + ("" if good else f": {detail}"))
        ok &= good
    return 0 if ok else 1


def plan(args):
    store = Store()
    ids = args.cases or store.scored_ids
    pipe = Pipeline(store, max_inr=args.max_inr)
    pipe.run(ids, workers=args.workers)
    missing = write_output(store) if not args.cases else [c for c in ids if not pipe.done(c)]
    print(f"spent INR {pipe.spent:.2f} in this run; {len(missing)} cases still to plan")
    return 1 if missing else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rules-only", action="store_true")
    parser.add_argument("--check", action="store_true", help="check the setup and make one small test call")
    parser.add_argument("--cases", nargs="*", help="plan only these cases")
    parser.add_argument("--workers", type=int, default=40)
    parser.add_argument("--max-inr", type=float, default=280, help="stop starting new cases after this spend")
    options = parser.parse_args()
    if options.check:
        sys.exit(check_setup())
    sys.exit(rules_only() if options.rules_only else plan(options))
