#!/usr/bin/env python3
"""Unit tests for improve_description.py Claude 5.6 / adaptive-thinking compatibility."""

import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

SKILL_DIR = Path(__file__).resolve().parents[2]
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

from scripts import improve_description as mod  # noqa: E402
from scripts.improve_description import (  # noqa: E402
    EFFORT_LEVELS,
    _extract_response_parts,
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
            "summary": {"passed": 1, "failed": 1, "total": 2},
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
            "claude-opus-4-6-20260205",
            "claude-sonnet-4-6",
            "anthropic/claude-opus-5-6",
            "global.anthropic.claude-opus-5-6",
            "team-4-5-prod/claude-opus-5-6",
            "claude-sonnet-4-5-6",
            "claude-opus-5-4-5",
            "opus",
            "sonnet",
            "haiku",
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
            "claude-sonnet-4-5-20250929",
            "claude-haiku-4-5",
            "claude-haiku-4-5-20251001",
            "claude-opus-4-1-20250805",
            "claude-sonnet-4-20250514",
            "claude-opus-4-20250514",
            "claude-sonnet-4@20250514",
            "claude-opus-4@20250514",
            "claude-4-sonnet",
            "claude-4-opus",
            "claude-4-sonnet-20250514",
            "claude-4-opus-20250514",
            "claude-sonnet-4",
            "claude-opus-4",
            "anthropic/claude-sonnet-4",
            "anthropic/claude-opus-4",
            "anthropic.claude-sonnet-4-v1:0",
            "anthropic.claude-opus-4-v1:0",
            "claude-opus-4-latest",
            "claude-sonnet-4-latest",
            "claude-3-7-sonnet-20250219",
            "global.anthropic.claude-opus-4-5-20251101-v1:0",
            "openrouter/claude-sonnet-4-5:beta",
        ]
        for model in legacy_models:
            with self.subTest(model=model):
                self.assertTrue(_uses_legacy_thinking_budget(model))
                self.assertEqual(
                    _thinking_request_kwargs(model),
                    {"thinking": {"type": "enabled", "budget_tokens": 10000}},
                )

    def test_effort_validation_and_claude_4_6_xhigh_rejection(self):
        with self.assertRaises(ValueError):
            _thinking_request_kwargs("claude-opus-5-6", effort="ultra")  # type: ignore[arg-type]

        for model in ("claude-opus-4-6", "claude-sonnet-4-6", "anthropic/claude-opus-4-6-20260205"):
            with self.subTest(model=model):
                with self.assertRaises(ValueError):
                    _thinking_request_kwargs(model, effort="xhigh")
                self.assertEqual(
                    _thinking_request_kwargs(model, effort="high"),
                    {"thinking": {"type": "adaptive"}, "output_config": {"effort": "high"}},
                )

        # Claude 4.7+ and 5.x accept xhigh
        for model in ("claude-opus-4-7", "claude-opus-5-6", "claude-sonnet-5-6"):
            with self.subTest(model=model):
                self.assertEqual(
                    _thinking_request_kwargs(model, effort="xhigh"),
                    {"thinking": {"type": "adaptive"}, "output_config": {"effort": "xhigh"}},
                )

    def test_extract_response_parts_handles_multi_block_empty_redacted_and_dicts(self):
        blocks = [
            SimpleNamespace(type="thinking", thinking=""),
            SimpleNamespace(type="thinking", thinking="step 1"),
            SimpleNamespace(type="redacted_thinking", data="opaque"),
            SimpleNamespace(type="thinking", thinking="step 2"),
            SimpleNamespace(type="text", text="hello "),
            SimpleNamespace(type="text", text="world"),
        ]
        self.assertEqual(_extract_response_parts(blocks), ("step 1\nstep 2", "hello world"))

        dict_blocks = [
            {"type": "thinking", "thinking": "dict thought"},
            {"type": "redacted_thinking", "data": "opaque"},
            {"type": "text", "text": "<new_description>From dict</new_description>"},
        ]
        self.assertEqual(
            _extract_response_parts(dict_blocks),
            ("dict thought", "<new_description>From dict</new_description>"),
        )
        self.assertEqual(_extract_response_parts([]), ("", ""))

    def test_opus_5_6_uses_adaptive_thinking_preserves_blocks_and_writes_transcript(self):
        long_desc = "Use when " + ("testing " * 160)
        first_content = [
            SimpleNamespace(type="thinking", thinking="", signature="sig-1"),
            SimpleNamespace(type="redacted_thinking", data="opaque"),
            SimpleNamespace(type="text", text=f"<new_description>{long_desc}</new_description>"),
        ]
        second_content = [
            SimpleNamespace(type="thinking", thinking="", signature="sig-2"),
            SimpleNamespace(type="text", text="<new_description>Use when testing short descriptions.</new_description>"),
        ]
        client = _FakeClient([
            SimpleNamespace(content=first_content, stop_reason="end_turn"),
            SimpleNamespace(content=second_content, stop_reason="end_turn"),
        ])

        with tempfile.TemporaryDirectory() as tmp:
            log_dir = Path(tmp)
            result = improve_description(
                client=client,
                skill_name="demo",
                skill_content="# Demo",
                current_description="Old description",
                eval_results=self._eval_results(),
                history=[],
                model="claude-opus-5-6",
                log_dir=log_dir,
                iteration=1,
                effort="high",
            )

            self.assertEqual(result, "Use when testing short descriptions.")
            self.assertEqual(len(client.messages.calls), 2)

            first_call, second_call = client.messages.calls
            self.assertEqual(first_call["model"], "claude-opus-5-6")
            self.assertEqual(second_call["model"], first_call["model"])
            self.assertEqual(first_call["thinking"], {"type": "adaptive"})
            self.assertEqual(first_call["output_config"], {"effort": "high"})
            self.assertEqual(second_call["thinking"], {"type": "adaptive"})
            self.assertEqual(second_call["output_config"], {"effort": "high"})
            # Full prefix-preservation invariants on the shorten turn:
            self.assertEqual(len(second_call["messages"]), 3)
            self.assertEqual(second_call["messages"][0], first_call["messages"][0])
            self.assertEqual(second_call["messages"][1]["role"], "assistant")
            self.assertIs(second_call["messages"][1]["content"], first_content)
            self.assertEqual(second_call["messages"][2]["role"], "user")

            # Transcript serializes cleanly even though response.content holds SimpleNamespace blocks.
            transcript = json.loads((log_dir / "improve_iter_1.json").read_text())
            self.assertEqual(transcript["stop_reason"], "end_turn")
            self.assertEqual(transcript["rewrite_stop_reason"], "end_turn")
            self.assertEqual(transcript["final_description"], "Use when testing short descriptions.")

    def test_legacy_model_uses_budget_tokens(self):
        client = _FakeClient([
            SimpleNamespace(
                stop_reason="end_turn",
                content=[
                    SimpleNamespace(type="thinking", thinking="some reasoning"),
                    SimpleNamespace(type="text", text="<new_description>Use when testing legacy.</new_description>"),
                ],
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

    def test_refusal_truncation_and_empty_responses_raise_and_log(self):
        cases = [
            (
                "refusal",
                [SimpleNamespace(stop_reason="refusal", content=[SimpleNamespace(type="text", text="I cannot help.")])],
                "refused",
            ),
            (
                "max_tokens_truncated",
                [SimpleNamespace(stop_reason="max_tokens", content=[SimpleNamespace(type="text", text="<new_description>cut off")])],
                "max_tokens",
            ),
            (
                "empty_content",
                [SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="thinking", thinking="")])],
                "empty description",
            ),
            (
                "empty_shorten_response",
                [
                    SimpleNamespace(
                        stop_reason="end_turn",
                        content=[SimpleNamespace(type="text", text="<new_description>" + ("x" * 1100) + "</new_description>")],
                    ),
                    SimpleNamespace(stop_reason="end_turn", content=[]),
                ],
                "empty description",
            ),
        ]
        for name, responses, expected_msg in cases:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                log_dir = Path(tmp)
                client = _FakeClient(responses)
                with self.assertRaises(RuntimeError) as ctx:
                    improve_description(
                        client=client,
                        skill_name="demo",
                        skill_content="# Demo",
                        current_description="Old",
                        eval_results=self._eval_results(),
                        history=[],
                        model="claude-opus-5-6",
                        log_dir=log_dir,
                        iteration=7,
                    )
                self.assertIn(expected_msg, str(ctx.exception))
                # Transcript is still written on failure for debugging.
                self.assertTrue((log_dir / "improve_iter_7.json").exists())

    def test_cli_effort_parsing_and_forwarding(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            skill_dir = tmp_path / "demo-skill"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text("---\nname: demo\ndescription: Old\n---\n# Demo\n")
            eval_path = tmp_path / "eval.json"
            eval_path.write_text(json.dumps({**self._eval_results(), "description": "Old"}))

            captured = {}

            def fake_improve(**kwargs):
                captured.update(kwargs)
                return "Improved description"

            fake_anthropic = SimpleNamespace(Anthropic=lambda: object())

            for cli_extra, expected_effort in (([], "medium"), (["--effort", "high"], "high")):
                captured.clear()
                argv = [
                    "improve_description.py",
                    "--eval-results",
                    str(eval_path),
                    "--skill-path",
                    str(skill_dir),
                    "--model",
                    "claude-opus-5-6",
                    *cli_extra,
                ]
                with (
                    self.subTest(cli_extra=cli_extra),
                    mock.patch.dict(sys.modules, {"anthropic": fake_anthropic}),
                    mock.patch.object(sys, "argv", argv),
                    mock.patch.object(mod, "improve_description", side_effect=fake_improve),
                    mock.patch("sys.stdout", new_callable=io.StringIO),
                ):
                    mod.main()
                self.assertEqual(captured["effort"], expected_effort)
                self.assertEqual(captured["model"], "claude-opus-5-6")

        self.assertEqual(EFFORT_LEVELS, ("low", "medium", "high", "xhigh", "max"))


if __name__ == "__main__":
    unittest.main()
