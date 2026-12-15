"""Turn a trace run into one self-contained HTML page: python -m agent.trace_view [run name]"""
import html
import json
import sys

from .tracing import TRACES, read

CSS = """
:root{color-scheme:light dark;--line:color-mix(in srgb,CanvasText 18%,Canvas);--soft:color-mix(in srgb,CanvasText 5%,Canvas)}
body{font:15px/1.5 system-ui,sans-serif;margin:0 auto;max-width:1080px;padding:24px;background:Canvas;color:CanvasText}
h1{font-size:22px;margin:0 0 4px}.meta{opacity:.75;margin:0 0 16px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:5px 8px;border-bottom:1px solid var(--line)}
td:first-child,th:first-child,td:last-child,th:last-child{text-align:left}
section{margin-top:32px;border-top:2px solid var(--line);padding-top:12px}details{border:1px solid var(--line);border-radius:6px;margin:6px 0;padding:6px 10px}
summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--soft);padding:10px;border-radius:4px;font-size:13px;max-height:520px;overflow:auto}
"""


def _pre(value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=1)
    return f"<pre>{html.escape(text)}</pre>"


def _block(title, value, is_open=False):
    return "" if value in (None, "", []) else (
        f"<details{' open' if is_open else ''}><summary>{html.escape(title)}</summary>{_pre(value)}</details>")


def _event(e):
    if e["event"] == "llm_call":
        u, r = e["usage"], e["response"]
        head = (f"Call {e['call']}: {e['seconds']}s, {u['input']:,} in ({u['cached']:,} cached), {u['output']:,} out "
                f"({u['reasoning']:,} thinking), ₹{e['cost_inr']:.4f}, finish {r['finish']}")
        return (f"<h3>{html.escape(head)}</h3>" + _block("New prompt messages", e["new_messages"])
                + _block("Thinking", r["thinking"], True) + _block("Reply", r["content"], True)
                + _block("Tool calls requested", r["tool_calls"]))
    if e["event"] == "tool_call":
        return (f"<details><summary>Tool {html.escape(e['name'])} ({e['seconds']}s)</summary>"
                f"{_pre(e['arguments'])}{_pre(e['result'])}</details>")
    return _block(e["event"], {k: v for k, v in e.items() if k != "event"}, e["event"] == "llm_error")


def build(folder):
    info = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    items = {p.stem: read(p) for p in sorted(folder.glob("*.jsonl"))}
    rows, body, cost, seconds = [], [], 0.0, 0.0
    for name, events in items.items():
        end = next((e for e in events if e["event"] == "end"), None)
        if end:
            cost += end["cost_inr"]
            seconds += end["seconds"]
        u = end["usage"] if end else {}
        status = "unfinished" if end is None else end.get("error") or "ok"
        rows.append(f"<tr><td><a href='#{html.escape(name)}'>{html.escape(name)}</a></td><td>{u.get('calls', '')}</td>"
                    f"<td>{u.get('input', 0):,}</td><td>{u.get('output', 0):,}</td><td>{end['seconds'] if end else ''}</td>"
                    f"<td>{end['cost_inr'] if end else 0:.4f}</td><td>{html.escape(str(status))}</td></tr>")
        body.append(f"<section id='{html.escape(name)}'><h2>{html.escape(name)}</h2>{''.join(map(_event, events))}</section>")
    page = (f"<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width'>"
            f"<title>Trace {html.escape(info['run'])}</title><style>{CSS}</style><h1>{html.escape(info['run'])}</h1>"
            f"<p class='meta'>{len(items)} items, ₹{cost:.3f} total, {seconds:.0f}s of work</p>{_block('Run settings', info)}"
            f"<table><tr><th>Item</th><th>Calls</th><th>Input tokens</th><th>Output tokens</th><th>Seconds</th><th>Cost ₹</th>"
            f"<th>Status</th></tr>{''.join(rows)}</table>{''.join(body)}</html>")
    out = folder / "index.html"
    out.write_text(page, encoding="utf-8")
    return out


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else max(p.name for p in TRACES.iterdir() if p.is_dir())
    print(build(TRACES / name))
