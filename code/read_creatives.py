"""Read every ad image and video once. Safe to rerun: finished files are skipped."""
from agent.evidence import Store
from agent.vision import load_notes, read_all

results = read_all(Store())
for r in results:
    if r["error"]:
        print(f"{r['media_path']}: {r['error']}")
print(f"read {sum(r['error'] is None for r in results)} new files, {len(load_notes())} in total, "
      f"INR {sum(r['cost_inr'] for r in results):.2f}")
