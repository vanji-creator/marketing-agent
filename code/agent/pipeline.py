"""Runs many cases: plan, second opinion where creative judgement matters, then save.

Cases with artwork, footage or approval conditions are planned by two models. If they fund
different things, the planner sees both arguments and decides again.
"""
import csv
import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from openai import APIStatusError

from . import config
from .checker import HEADER
from .constraints import parse
from .evidence import ROOT
from .planner import Planner
from .vision import load_notes

PLANS = ROOT / "build" / "plans"
OUTPUT = ROOT / "output.csv"


def funded(row):
    return {(a["scope"]["scope_id"], a["ad_variant_id"]): a["allocation_usd"] for a in json.loads(row["allocations_json"])}


def _argument(name, row):
    keep = ("allocations_json", "unallocated_budget_usd", "creative_recommendations_json", "comparisons_json",
            "evidence_refs_json", "rationale")
    return f"### {name}\n" + json.dumps({k: row[k] for k in keep}, ensure_ascii=False)


class Pipeline:
    def __init__(self, store, max_inr, run_name="full"):
        self.store, self.max_inr, self.spent = store, max_inr, 0.0
        self.lock, self.stop = threading.Lock(), threading.Event()
        notes = load_notes()
        self.planner = Planner(store, model=config.PLANNER, notes=notes, run_name=f"{run_name}-planner")
        self.reviewer = None if config.REVIEWER == "none" else Planner(
            store, model=config.REVIEWER, notes=notes, run_name=f"{run_name}-reviewer")

    def done(self, case_id):
        return (PLANS / f"{case_id}.json").exists()

    def _plan(self, planner, case_id, label, context=""):
        """One plan, with one fresh attempt if the first ends without an accepted plan."""
        runs = []
        for attempt in (1, 2):
            r = planner.run(case_id, context, f"{case_id}-{label}-{attempt}")
            with self.lock:
                self.spent += r["cost_inr"]
            runs.append({k: r[k] for k in ("model", "error", "usage", "cost_inr", "trace")} | {"role": label})
            if r["row"]:
                return r["row"], runs
        return None, runs

    def case(self, case_id):
        if self.stop.is_set() or self.spent >= self.max_inr:
            return case_id, "not started"
        first, runs = self._plan(self.planner, case_id, "plan")
        final, decided = first, "planner"
        if first and self.reviewer and parse(self.store.case(case_id))["needs_creative_review"]:
            second, more = self._plan(self.reviewer, case_id, "review")
            runs += more
            decided = "both models agree"
            if second is None:
                decided = "planner only, reviewer gave no plan"
            elif funded(second) != funded(first):
                final, more = self._plan(self.planner, case_id, "decide", (
                    "\n\n## Two planners disagree\nBoth plans passed the checks but fund different things. Neither is "
                    "known to be right. Go back to the evidence, the approval notes and the creatives, find the fact "
                    "that separates them, then submit your own plan. Quote to yourself the exact words of each approval condition "
                    "and test both ads against them. A specific exclusion overrides general wording that approves a package, and "
                    "when a condition names a product, an ad for a different product does not meet it. Your own first plan gets "
                    "no extra weight. The rationale must explain the decision to the "
                    "client and never mention planners.\n\n" + _argument("Plan A", first) + "\n\n" + _argument("Plan B", second)))
                runs += more
                decided = "planner decided between two plans"
            else:
                checked, more = self._plan(self.planner, case_id, "recheck", (
                    "\n\n## Two planners fund the same ads\nTheir explanations may still differ, and either can be wrong. "
                    "Check each claim about the artwork, footage, approval notes, test and follow-up against the evidence. Keep "
                    "what it supports, correct what it does not, then submit your own complete plan. Never mention planners."
                    "\n\n" + _argument("Plan A", first) + "\n\n" + _argument("Plan B", second)))
                runs += more
                final = checked or first
                if checked and funded(checked) != funded(first):
                    decided = "planner changed the plan after both models agreed"
        if final is None:
            return case_id, "no accepted plan"
        PLANS.mkdir(parents=True, exist_ok=True)
        record = {"case_id": case_id, "decided": decided, "row": final, "runs": runs}
        (PLANS / f"{case_id}.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
        return case_id, decided

    def run(self, ids, workers):
        todo = [c for c in ids if not self.done(c)]
        print(f"{len(ids) - len(todo)} cases already planned, {len(todo)} to go", flush=True)
        with ThreadPoolExecutor(workers) as pool:
            jobs = {pool.submit(self.case, c): c for c in todo}
            for n, job in enumerate(as_completed(jobs), 1):
                try:
                    case_id, status = job.result()
                except APIStatusError as e:
                    if not self.stop.is_set():
                        print(f"stopping: API {e.status_code}. Fix the key or credit, then run again.", flush=True)
                    self.stop.set()
                    continue
                if status in ("no accepted plan",) or n % 25 == 0:
                    print(f"{n}/{len(todo)} {case_id}: {status}, INR {self.spent:.2f}", flush=True)


def write_output(store):
    """Write output.csv only when every scored case has a plan."""
    missing = [c for c in store.scored_ids if not (PLANS / f"{c}.json").exists()]
    if not missing:
        with open(OUTPUT, "w", encoding="utf-8", newline="") as f:
            out = csv.DictWriter(f, HEADER, lineterminator="\n")
            out.writeheader()
            for c in store.scored_ids:
                out.writerow(json.loads((PLANS / f"{c}.json").read_text(encoding="utf-8"))["row"])
    return missing
