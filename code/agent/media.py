"""Timestamped video frames, extracted once per file and reused by every case."""
import json
import subprocess

from .evidence import DATA, ROOT

FRAMES = ROOT / "build" / "frames"


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True)
    return float(out.stdout)


def sample_times(seconds, windows):
    """Half-second steps where viewers decide to stay, one-second steps after, plus each reported shot."""
    last = max(seconds - 0.1, 0)
    times = {t / 2 for t in range(10)} | {float(t) for t in range(5, int(seconds) + 1)}
    times |= {round((a + b) / 2000, 2) for a, b in windows}
    kept = []
    for t in sorted(t for t in times if t <= last):
        if not kept or t - kept[-1] >= 0.2:
            kept.append(t)
    return kept


def extract(store, media_path):
    """Return [(seconds, jpeg path)] for one video, using the cache when it is complete."""
    src = DATA / media_path
    folder = FRAMES / src.stem
    index = folder / "index.json"
    if index.exists():
        return [(t, folder / name) for t, name in json.loads(index.read_text())]
    folder.mkdir(parents=True, exist_ok=True)
    ads = {a["ad_id"] for a in store.ads.values() if media_path in a["media_path"].split("\n")}
    windows = {(g["segment_start_ms"], g["segment_end_ms"]) for did, rows in store.segments.items()
               if store.deliveries[did]["ad_id"] in ads for g in rows}
    frames = []
    for t in sample_times(duration(src), windows):
        name = f"{int(t * 1000):06d}ms.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1",
                        "-q:v", "3", str(folder / name)], check=True)
        if (folder / name).exists():
            frames.append((t, name))
    index.write_text(json.dumps(frames))
    return [(t, folder / name) for t, name in frames]


def extract_all(store):
    paths = sorted({a["media_path"] for a in store.ads.values() if a["media_path"].endswith(".mp4")})
    return {p: extract(store, p) for p in paths}
