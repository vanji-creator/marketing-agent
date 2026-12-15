"""Stage code.zip from the finished run: python package.py

Copies only solution files, the traces behind output.csv and both reports. Stops if a secret appears.
"""
import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

from agent import config
from agent.evidence import ROOT, Store
from agent.pipeline import OUTPUT, PLANS
from agent.tracing import TRACES

CODE = Path(__file__).resolve().parent
STAGE = ROOT / "submission-stage"
KEEP = ["README.md", "main.py", "read_creatives.py", "package.py", "pyproject.toml", "uv.lock",
        "requirements.txt", ".env.example",
        "creative_notes.json", "creative_reading_usage.json", "agent", "prompts", "evaluation", "tests"]


def copy_solution(target):
    target.mkdir(parents=True)
    for name in KEEP:
        src = CODE / name
        if src.is_dir():
            shutil.copytree(src, target / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        else:
            shutil.copy2(src, target / name)


def main():
    store = Store()
    missing = [c for c in store.scored_ids if not (PLANS / f"{c}.json").exists()]
    if missing or not OUTPUT.exists():
        sys.exit(f"Not ready: {len(missing)} cases have no plan, output.csv exists: {OUTPUT.exists()}")
    if STAGE.exists():
        sys.exit(f"{STAGE} already exists. Move it aside first.")
    copy_solution(STAGE)
    plans = STAGE / "traces" / "plans"
    plans.mkdir(parents=True)
    for c in store.scored_ids:
        record = json.loads((PLANS / f"{c}.json").read_text(encoding="utf-8"))
        shutil.copy2(PLANS / f"{c}.json", plans)
        for run in record["runs"]:
            target = STAGE / "traces" / run["trace"]
            target.parent.mkdir(exist_ok=True)
            shutil.copy2(TRACES / run["trace"], target)
            settings = target.parent / "run.json"
            if not settings.exists():
                shutil.copy2(TRACES / run["trace"].split("/")[0] / "run.json", settings)
    secret = config.api_key().encode()
    home = str(Path.home()).encode()
    files = [p for p in STAGE.rglob("*") if p.is_file()]
    for p in files:
        data = p.read_bytes()
        if secret in data:
            sys.exit(f"The API key appears in {p}. Nothing was packaged.")
        if home in data:
            print(f"note: a home folder path appears in {p.relative_to(STAGE)}")
    out = ROOT / "code.zip"
    if out.exists():
        sys.exit("code.zip already exists. Move it aside first.")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files):
            z.write(p, p.relative_to(STAGE))
    print(f"{out.name}: {len(files)} files, {os.path.getsize(out) / 1e6:.1f} MB (limit 50 MB)")


if __name__ == "__main__":
    main()
