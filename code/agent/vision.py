"""Reads each creative once with an image model and saves notes every case can reuse."""
import base64
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import config
from .evidence import DATA
from .media import extract
from .planner import Pace
from .tracing import Run

PROMPT = (Path(__file__).resolve().parents[1] / "prompts" / "creative_reader.md").read_text(encoding="utf-8")
KEYS = {"summary", "visible_text", "shots", "details", "unclear"}


def _image(path):
    """Small ads are enlarged so fine print has a fair chance of being read."""
    big = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf",
                          "scale=w='if(gte(iw,ih),max(iw,1280),-2)':h='if(gte(iw,ih),-2,max(ih,1280))':flags=lanczos",
                          "-q:v", "2", "-f", "mjpeg", "-"], check=True, capture_output=True).stdout
    return _part(big)


def _part(data):
    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(data).decode()}}


class Reader:
    def __init__(self, store, model, effort=config.EFFORT, per_minute=config.PER_MINUTE):
        self.store, self.model, self.effort, self.pace = store, model, effort, Pace(per_minute)
        self.traces = Run(f"creatives-{model}", model=model, effort=effort, system_prompt=PROMPT)
        self.client = config.client(timeout=240)

    def read(self, media_path):
        if media_path.endswith(".mp4"):
            parts = [{"type": "text", "text": "Video frames in order:"}]
            for t, frame in extract(self.store, media_path):
                parts += [{"type": "text", "text": f"Frame at {t:.2f}s"}, _part(Path(frame).read_bytes())]
        else:
            parts = [{"type": "text", "text": "Still image:"}, _image(DATA / media_path)]
        log = self.traces.item(Path(media_path).stem)
        messages = [{"role": "system", "content": PROMPT}, {"role": "user", "content": parts}]
        notes, error = None, None
        for _ in range(2):
            self.pace.wait()
            log.sent = 0  # a retry is a fresh prompt, so record it in full
            r = log.llm(self.client, model=self.model, max_tokens=4096, temperature=0,
                        messages=messages, **config.effort(self.effort))
            text = re.sub(r"^```(?:json)?|```$", "", (r.choices[0].message.content or "").strip()).strip()
            try:
                found = json.loads(text)
                error = None if set(found) >= KEYS else "missing fields"
            except (ValueError, TypeError):
                error = f"not valid JSON (finish: {r.choices[0].finish_reason})"
            if error is None:
                notes = found
                break
        log.end(media_path=media_path, error=error)
        return {"media_path": media_path, "model": self.model, "notes": notes, "usage": log.usage,
                "cost_inr": log.cost_inr, "error": error}

    def read_many(self, paths, workers=6):
        with ThreadPoolExecutor(workers) as pool:
            return list(pool.map(self.read, paths))


NOTES = Path(__file__).resolve().parents[1] / "creative_notes.json"


def load_notes():
    return json.loads(NOTES.read_text(encoding="utf-8")) if NOTES.exists() else {}


def read_all(store, model=config.VISION):
    """Fill creative_notes.json, keeping files that were already read."""
    notes = load_notes()
    paths = sorted({p for a in store.ads.values() for p in a["media_path"].split("\n") if p} - set(notes))
    if not paths:
        return []
    reader = Reader(store, model)
    results = reader.read_many(paths)
    notes.update({r["media_path"]: r["notes"] for r in results if r["notes"]})
    NOTES.write_text(json.dumps(dict(sorted(notes.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return results
