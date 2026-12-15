"""Providers that reject optional settings must still work, and unknown models must not break cost reporting."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

from openai import BadRequestError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent import config


class Refused(BadRequestError):
    def __init__(self, message):
        Exception.__init__(self, message)


class Picky:
    """Stands in for a provider that accepts neither temperature nor max_tokens."""

    def __init__(self, refuse):
        self.refuse, self.seen = refuse, []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **args):
        self.seen.append(args)
        for name in self.refuse:
            if name in args:
                raise Refused(f"Unsupported parameter: '{name}'")
        return "answer"


class ProviderTest(unittest.TestCase):
    def test_drops_rejected_settings_once(self):
        api = Picky(["temperature", "max_tokens"])
        ask = dict(model="picky", messages=[], temperature=0.2, max_tokens=50)
        self.assertEqual(config.complete(api, **ask), "answer")
        self.assertEqual(api.seen[-1], {"model": "picky", "messages": [], "max_completion_tokens": 50})
        calls = len(api.seen)
        config.complete(api, **ask)
        self.assertEqual(len(api.seen), calls + 1)

    def test_other_bad_requests_are_raised(self):
        with self.assertRaises(BadRequestError):
            config.complete(Picky(["messages"]), model="broken", messages=[], temperature=0.2)

    def test_unpriced_model_costs_zero(self):
        self.assertEqual(config.cost_inr("new-model", {"input": 10, "cached": 0, "output": 5}), 0)


if __name__ == "__main__":
    unittest.main()
