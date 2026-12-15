"""Development check: solver and checker against the 37 worked samples."""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent.checker import check
from agent.evidence import DATA, Store
from agent.solver import solve


def main():
    store, matched, clean, rows = Store(), 0, 0, 0
    with open(DATA / "sample_output.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rows += 1
            plan = solve(store.case(row["case_id"]))
            mine = {(c["scope_id"], c["ad_id"]): usd for c, usd in plan["allocations"]}
            gold = {(a["scope"]["scope_id"], a["ad_variant_id"]): a["allocation_usd"]
                    for a in json.loads(row["allocations_json"])}
            matched += mine == gold and plan["unallocated"] == float(row["unallocated_budget_usd"])
            errors = check(store, row)
            clean += not errors
            for e in errors:
                print(f"{row['case_id']}: {e}")
    print(f"allocations matched: {matched}/{rows}")
    print(f"worked plans accepted by the checker: {clean}/{rows}")
    return 0 if matched == rows and clean == rows else 1


if __name__ == "__main__":
    sys.exit(main())
