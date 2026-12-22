#!/usr/bin/env python3
"""Unit tests for improve_description.py Claude 5.6 / adaptive-thinking compatibility."""

from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

SKILL_DIR = Path(__file__).resolve().parents[2]
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

from scripts.improve_description import (  # noqa: E402
    _thinking_request_kwargs,
    _uses_legacy_thinking_budget,
    improve_description,
)


class _FakeMessages:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self._responses.pop(0)


class _FakeClient:
    def __init__(self, responses):
        self.messages = _FakeMessages(responses)


class ImproveDescriptionTests(unittest.TestCase):
    def _eval_results(self):
        return {
            "summary": {"passed": 1, "total": 2},
            "results": [
                {"query": "should fire", "should_trigger": True, "pass": False, "triggers": 0, "runs": 3},
                {"query": "should not fire", "should_trigger": False, "pass": True, "triggers": 0, "runs": 3},
            ],
        }

    def test_model_thinking_mode_classification(self):
        adaptive_models = [
            "claude-opus-5-6",
            "claude-sonnet-5-6",
            "claude-opus-5-5",
            "claude-sonnet-5-5",
            "claude-opus-5",
            "claude-sonnet-5",
            "claude-haiku-5-5",
            "claude-fable-5-2",
            "claude-opus-4-8",
            "claude-opus-4-7",
            "claude-opus-4-6",
            "claude-sonnet-4-6",
            "anthropic/claude-opus-5-6",
            "global.anthropic.claude-opus-5-6",
            "opus",
            "sonnet",
        ]
        for model in adaptive_models:
            with self.subTest(model=model):
                self.assertFalse(_uses_legacy_thinking_budget(model))
                self.assertEqual(
                    _thinking_request_kwargs(model),
                    {"thinking": {"type": "adaptive"}, "output_config": {"effort": "medium"}},
                )

        legacy_models = [
            "claude-opus-4-5",
            "claude-opus-4-5-20251101",
            "claude-sonnet-4-5",
            "claude-haiku-4-5",
            "claude-haiku-4-5-20251001",
            "claude-opus-4-1-20250805",
            "claude-sonnet-4-20250514",
            "claude-opus-4-20250514",
            "claude-3-7-sonnet-20250219",
            "global.anthropic.claude-opus-4-5-20251101-v1:0",
        ]
        for model in legacy_models:
            with self.subTest(model=model):
                self.assertTrue(_uses_legacy_thinking_budget(model))
                self.assertEqual(
                    _thinking_request_kwargs(model),
                    {"thinking": {"type": "enabled", "budget_tokens": 10000}},
                )

    def test_opus_5_6_uses_adaptive_thinking_and_preserves_blocks_on_shorten(self):
        long_desc = "Use when " + ("testing " * 160)
        first_content = [
            SimpleNamespace(type="thinking", thinking="", signature="sig-1"),
            SimpleNamespace(type="text", text=f"<new_description>{long_desc}</new_description>"),
        ]
        second_content = [
            SimpleNamespace(type="thinking", thinking="", signature="sig-2"),
            SimpleNamespace(type="text", text="<new_description>Use when testing short descriptions.</new_description>"),
        ]
        client = _FakeClient([
            SimpleNamespace(content=first_content),
            SimpleNamespace(content=second_content),
        ])

        result = improve_description(
            client=client,
            skill_name="demo",
            skill_content="# Demo",
            current_description="Old description",
            eval_results=self._eval_results(),
            history=[],
            model="claude-opus-5-6",
            effort="high",
        )

        self.assertEqual(result, "Use when testing short descriptions.")
        self.assertEqual(len(client.messages.calls), 2)

        first_call, second_call = client.messages.calls
        self.assertEqual(first_call["thinking"], {"type": "adaptive"})
        self.assertEqual(first_call["output_config"], {"effort": "high"})
        self.assertEqual(second_call["thinking"], {"type": "adaptive"})
        self.assertEqual(second_call["output_config"], {"effort": "high"})
        # Preserved thinking: assistant turn must return original content blocks intact.
        self.assertIs(second_call["messages"][1]["content"], first_content)

    def test_legacy_model_uses_budget_tokens(self):
        client = _FakeClient([
            SimpleNamespace(
                content=[
                    SimpleNamespace(type="thinking", thinking="some reasoning"),
                    SimpleNamespace(type="text", text="<new_description>Use when testing legacy.</new_description>"),
                ]
            )
        ])

        result = improve_description(
            client=client,
            skill_name="demo",
            skill_content="# Demo",
            current_description="Old description",
            eval_results=self._eval_results(),
            history=[],
            model="claude-opus-4-5-20251101",
        )

        self.assertEqual(result, "Use when testing legacy.")
        self.assertEqual(len(client.messages.calls), 1)
        call = client.messages.calls[0]
        self.assertEqual(call["thinking"], {"type": "enabled", "budget_tokens": 10000})
        self.assertNotIn("output_config", call)


if __name__ == "__main__":
    unittest.main()
