"""Local traces of every model call and tool call: prompts, thinking, replies, time, tokens and cost.

Layout: build/traces/<run>/run.json holds settings shared by the run (system prompt, tool schemas).
build/traces/<run>/<item>.jsonl holds one event per line, written as it happens so a crash keeps it.
Each call stores only the messages added since the previous one. `full_prompt` rebuilds any prompt.
"""
import hashlib
import json
import threading
import time
from datetime import datetime
from pathlib import Path

from . import config
from .evidence import ROOT

TRACES = ROOT / "build" / "traces"


def _now():
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _slim(value):
    """Replace inline image bytes with a fingerprint, so traces stay readable."""
    if isinstance(value, dict):
        url = value.get("url")
        if isinstance(url, str) and url.startswith("data:"):
            return {"image_sha256": hashlib.sha256(url.encode()).hexdigest()[:16], "encoded_chars": len(url)}
        return {k: _slim(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_slim(v) for v in value]
    return value


class Run:
    def __init__(self, name, **settings):
        self.name = f"{datetime.now():%Y%m%d-%H%M%S}-{name}"
        self.folder = TRACES / self.name
        self.folder.mkdir(parents=True)
        info = {"run": self.name, "started_at": _now(), **settings}
        (self.folder / "run.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")

    def item(self, item_id):
        return Trace(self.folder / f"{item_id}.jsonl", item_id)


class Trace:
    def __init__(self, path, item_id):
        self.path, self.item_id = path, item_id
        self.sent, self.calls, self.lock = 0, 0, threading.Lock()
        self.started = time.monotonic()
        self.usage = {"calls": 0, "input": 0, "cached": 0, "output": 0, "reasoning": 0}
        self.cost_inr = 0.0

    def event(self, kind, **data):
        line = json.dumps({"event": kind, "at": _now(), "item": self.item_id, **data}, ensure_ascii=False)
        with self.lock, open(self.path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def llm(self, client, **request):
        """Make one chat completion and record everything about it, including failures."""
        messages = request["messages"]
        new, self.sent = messages[self.sent:], len(messages)
        self.calls += 1
        params = {k: v for k, v in request.items() if k not in ("messages", "tools")}
        record = {"call": self.calls, "params": params, "prompt_messages": len(messages), "new_messages": _slim(new)}
        began = time.monotonic()
        try:
            r = config.complete(client, **request)
        except Exception as e:
            self.event("llm_error", seconds=round(time.monotonic() - began, 3), error=f"{type(e).__name__}: {e}", **record)
            raise
        seconds = round(time.monotonic() - began, 3)
        u, choice = r.usage, r.choices[0]
        d, o = u.prompt_tokens_details, u.completion_tokens_details
        usage = {"calls": 1, "input": u.prompt_tokens, "cached": (getattr(d, "cached_tokens", 0) or 0) if d else 0,
                 "output": u.completion_tokens, "reasoning": (getattr(o, "reasoning_tokens", 0) or 0) if o else 0}
        cost = config.cost_inr(request["model"], usage)
        for k, v in usage.items():
            self.usage[k] += v
        self.cost_inr += cost
        m = choice.message
        self.event("llm_call", seconds=seconds, usage=usage, cost_inr=round(cost, 6), response={
            "id": r.id, "model": r.model, "finish": choice.finish_reason,
            "thinking": getattr(m, "reasoning_content", None), "content": m.content,
            "tool_calls": [{"id": c.id, "name": c.function.name, "arguments": c.function.arguments}
                           for c in m.tool_calls or []]}, **record)
        return r

    def tool(self, name, arguments, result, seconds):
        self.event("tool_call", call=self.calls, name=name, arguments=arguments, result=result,
                   seconds=round(seconds, 4))

    def end(self, **data):
        self.event("end", seconds=round(time.monotonic() - self.started, 2), usage=self.usage,
                   cost_inr=round(self.cost_inr, 5), **data)


def read(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def full_prompt(events, call):
    """Every message the model saw on the given call number."""
    out = []
    for e in events:
        if e["event"] in ("llm_call", "llm_error") and e["call"] <= call:
            out += e["new_messages"]
    return out
