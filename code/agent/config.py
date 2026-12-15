"""Model and path settings, read from the environment or an untracked .env file at the repository root.

Any OpenAI-compatible chat API with tool calling works. The defaults are the ones behind output.csv.
"""
import json
import os

from openai import BadRequestError, OpenAI

from .evidence import ROOT


def _load_env():
    env = ROOT / ".env"
    for line in env.read_text(encoding="utf-8").splitlines() if env.exists() else []:
        name, sep, value = line.partition("=")
        if sep and not name.lstrip().startswith("#") and value.strip():
            os.environ.setdefault(name.strip(), value.strip().strip("\"'"))


_load_env()
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.sarvam.ai/v2")
PLANNER = os.environ.get("PLANNER_MODEL", "glm5.3-flash")
REVIEWER = os.environ.get("REVIEWER_MODEL", "deepseekv4.1-flash-1017")  # "none" turns the second opinion off
VISION = os.environ.get("VISION_MODEL", "glm5.3-flash")
EFFORT = os.environ.get("REASONING_EFFORT", "low")  # "default" leaves it to the provider
PER_MINUTE = float(os.environ.get("REQUESTS_PER_MINUTE", "48"))

# Rupees per 1M tokens: input, cached input, output. Source: docs.sarvam.ai pricing, 13 Dec 2026.
# Add other models with MODEL_PRICES_INR='{"model-name": [input, cached, output]}'. Unpriced models report 0.
PRICES_INR = {
    "sarvam-105b": (10, 0.25, 25), "glm5.3": (126, 20, 390), "glm5.3-flash": (13.5, 2.5, 45),
    "gemma4": (35, 10, 90), "deepseekv4.1-flash-1017": (14, 0.25, 55), "qwen38-27b": (18, 5, 230),
}
PRICES_INR.update({k: tuple(v) for k, v in json.loads(os.environ.get("MODEL_PRICES_INR", "{}")).items()})


def api_key():
    key = os.environ.get("LLM_API_KEY") or os.environ.get("SARVAM_API_KEY")
    if not key:
        raise SystemExit("Set SARVAM_API_KEY (or LLM_API_KEY for another provider) in the environment or in .env "
                         "at the repository root.")
    return key


def client(timeout=180):
    return OpenAI(base_url=BASE_URL, api_key=api_key(), max_retries=4, timeout=timeout)


def effort(level):
    return {} if level == "default" else {"reasoning_effort": level}


def cost_inr(model, usage):
    fresh, cached, out = PRICES_INR.get(model, (0, 0, 0))
    return ((usage["input"] - usage["cached"]) * fresh + usage["cached"] * cached + usage["output"] * out) / 1e6


# Providers differ in which optional settings they accept. Learn it once per model, then reuse it.
_unsupported = {}


def complete(api, **request):
    """One chat completion. If the provider rejects an optional setting, retry without it."""
    learned = _unsupported.setdefault(request["model"], set())
    while True:
        args = {k: v for k, v in request.items() if k not in learned}
        if "max_tokens" in learned:
            args["max_completion_tokens"] = request["max_tokens"]
        try:
            return api.chat.completions.create(**args)
        except BadRequestError as e:
            rejected = next((k for k in ("reasoning_effort", "temperature", "max_tokens", "tool_choice")
                             if k in args and k in str(e)), None)
            if rejected is None:
                raise
            learned.add(rejected)
