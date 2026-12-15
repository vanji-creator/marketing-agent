"""Run the model on worked samples and compare its own decisions with the published plans."""
import argparse
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent import config
from agent.evidence import DATA, Store
from agent.planner import Planner
from agent.trace_view import build
from agent.tracing import read
from agent.vision import load_notes


def amounts(allocs, ad="ad_id", usd="usd"):
    return {(a.get("scope_id") or a["scope"]["scope_id"], a[ad]): float(a[usd]) for a in allocs}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", default=config.PLANNER)
    p.add_argument("--cases", nargs="*")
    p.add_argument("--effort", default="low")
    p.add_argument("--workers", type=int, default=8)
    a = p.parse_args()
    store = Store()
    with open(DATA / "sample_output.csv", encoding="utf-8", newline="") as f:
        gold = {r["case_id"]: amounts(json.loads(r["allocations_json"]), "ad_variant_id", "allocation_usd")
                for r in csv.DictReader(f)}
    ids = a.cases or list(gold)
    notes = load_notes()
    planner = Planner(store, model=a.model, effort=a.effort, notes=notes, run_name=f"samples-{a.model}-{a.effort}")
    first = final = 0
    total, tools, cost = Counter(), Counter(), 0.0
    with ThreadPoolExecutor(a.workers) as pool:
        for t in pool.map(planner.run, ids):
            want = gold[t["case_id"]]
            subs = t["submissions"]
            got = amounts(subs[-1]["allocations"]) if t["row"] else None
            first += bool(subs) and amounts(subs[0]["allocations"]) == want
            final += got == want
            total.update(t["usage"])
            cost += t["cost_inr"]
            if got != want:
                print(f"{t['case_id']}: want {want} got {got} {t['error'] or ''}")
    print(f"{a.model} effort={a.effort}: first submission {first}/{len(ids)}, final {final}/{len(ids)}")
    print(f"usage {dict(total)} cost INR {cost:.2f} ({cost / len(ids):.3f} per case)")
    for path in planner.traces.folder.glob("*.jsonl"):
        tools.update(e["name"] for e in read(path) if e["event"] == "tool_call")
    print(f"tools chosen {dict(tools)}")
    print(f"traces {build(planner.traces.folder)}")


if __name__ == "__main__":
    main()
