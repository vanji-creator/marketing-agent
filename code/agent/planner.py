"""The agent loop: the model picks tools and decides, code executes and records."""
import json
import threading
import time
from pathlib import Path

from openai import APIStatusError

from . import config
from .tools import SCHEMAS, CaseTools, as_text
from .tracing import Run

PROMPT = (Path(__file__).resolve().parents[1] / "prompts" / "planner.md").read_text(encoding="utf-8")


class Pace:
    """Spread calls evenly so parallel cases stay under the plan's request limit."""

    def __init__(self, per_minute):
        self.gap, self.next, self.lock = 60 / per_minute, 0.0, threading.Lock()

    def wait(self):
        with self.lock:
            now = time.monotonic()
            start = max(now, self.next)
            self.next = start + self.gap
        time.sleep(start - now)


class Planner:
    def __init__(self, store, model=config.PLANNER, notes=None, per_minute=config.PER_MINUTE, max_steps=18, effort=config.EFFORT, max_tokens=12000,
                 run_name="planner"):
        self.store, self.model, self.notes = store, model, notes
        self.max_tokens = max_tokens
        self.max_steps, self.effort, self.pace = max_steps, effort, Pace(per_minute)
        self.client = config.client()
        self.traces = Run(run_name, model=model, effort=effort, max_steps=max_steps, max_tokens=max_tokens, system_prompt=PROMPT, tools=SCHEMAS)

    def run(self, case_id, context="", item=None):
        """Plan one case. `context` adds extra material, such as two plans that disagree."""
        tools = CaseTools(self.store, case_id, self.notes)
        req = {k: v for k, v in tools.req.items() if v not in (None, "")}
        messages = [{"role": "system", "content": PROMPT},
                    {"role": "user", "content": f"## Request\n{json.dumps(req, ensure_ascii=False, indent=1)}\n\n"
                                                f"## Client brief\n{self.store.brief(req['campaign_id'])}{context}"}]
        log = self.traces.item(item or case_id)
        result = {"case_id": case_id, "model": self.model, "error": None}
        try:
            for _ in range(self.max_steps):
                if self._step(messages, tools, log):
                    break
            else:
                result["error"] = "step limit reached without an accepted plan"
        except APIStatusError as e:
            if e.status_code in (401, 402, 403):
                raise  # no later case can succeed, so stop the run instead of burning through it
            result["error"] = f"API {e.status_code}: {str(e)[:300]}"
        except Exception as e:  # one broken case must not lose the rest of the run
            result["error"] = f"{type(e).__name__}: {str(e)[:300]}"
        result.update(submissions=tools.submissions, row=tools.accepted)
        log.end(**result)
        return {**result, "usage": log.usage, "cost_inr": log.cost_inr, "trace": f"{log.path.parent.name}/{log.path.name}"}

    def _step(self, messages, tools, log):
        self.pace.wait()
        r = log.llm(self.client, model=self.model, messages=messages, tools=SCHEMAS, tool_choice="auto",
                    temperature=0.2, max_tokens=self.max_tokens, **config.effort(self.effort))
        choice = r.choices[0]
        m = choice.message
        calls = m.tool_calls or []
        messages.append({"role": "assistant", "content": m.content or "", **({"tool_calls": [
            {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
            for c in calls]} if calls else {})})
        if not calls:
            hint = "Nothing is final until submit_plan accepts it. Continue with a tool call."
            if choice.finish_reason == "length":
                # Thinking is not part of the history, so without this the model starts over every time.
                thought = (getattr(m, "reasoning_content", None) or "")[-6000:]
                hint = ("Your thinking ran out of room. These are your own notes from the end of it:\n\n"
                        f"{thought}\n\nDo not start over. Make the next tool call now.")
            messages.append({"role": "user", "content": hint})
        for c in calls:
            began = time.monotonic()
            try:
                args = json.loads(c.function.arguments or "{}")
                out = tools.call(c.function.name, args) if isinstance(args, dict) else {"error": "send an object"}
            except ValueError as e:
                args, out = c.function.arguments, {"error": f"arguments are not valid JSON: {e}"}
            log.tool(c.function.name, args, out, time.monotonic() - began)
            messages.append({"role": "tool", "tool_call_id": c.id, "content": as_text(out)})
        return tools.accepted is not None
