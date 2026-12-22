#!/usr/bin/env python3
"""Improve a skill description based on eval results.

Takes eval results (from run_eval.py) and generates an improved description
using Claude with adaptive thinking (4.6+/5.x) or legacy extended thinking (pre-4.6).
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, get_args

if TYPE_CHECKING:
    import anthropic

from scripts.utils import parse_skill_md

EffortLevel = Literal["low", "medium", "high", "xhigh", "max"]
EFFORT_LEVELS: tuple[EffortLevel, ...] = get_args(EffortLevel)

# Matches pre-4.6 Claude model IDs (after stripping provider/ARN path prefixes)
# that require manual budget_tokens instead of adaptive thinking. Bare "haiku"
# resolves to claude-haiku-5-5 under current aliases and uses adaptive thinking.
_LEGACY_THINKING_BUDGET_RE = re.compile(
    r"(?:^|[.\-])claude-(?:"
    r"(?:opus|sonnet|haiku)-4(?:"
    r"[-.](?:0|1|5)(?:$|[-@](?:20\d{6}|v\d+|latest|thinking)(?:$|[-:@])|:[a-z0-9-]+$)"
    r"|[-@]20\d{6}(?:$|[-:@])"
    r"|-v\d+(?::\d+)?$"
    r"|-latest$"
    r"|$"
    r")"
    r"|4(?:[-.](?:0|1|5))?-(?:opus|sonnet|haiku)(?:$|[-:@])"
    r"|3[-.]7(?:-(?:opus|sonnet|haiku))?(?:$|[-:@])"
    r")",
    re.IGNORECASE,
)

# Claude 4.6 supports adaptive thinking with low/medium/high/max effort,
# while xhigh was introduced in Claude 4.7.
_CLAUDE_4_6_RE = re.compile(
    r"(?:^|[.\-])claude-(?:opus|sonnet)-4[-.]6(?:$|[-:@])",
    re.IGNORECASE,
)

_NEW_DESCRIPTION_RE = re.compile(r"<new_description>(.*?)</new_description>", re.DOTALL)


def _strip_provider_prefix(model: str) -> str:
    """Return the trailing model segment after any provider/ARN slash prefix."""
    return model.rsplit("/", 1)[-1]


def _uses_legacy_thinking_budget(model: str) -> bool:
    """Return True for pre-4.6 models that still require manual budget_tokens."""
    return bool(_LEGACY_THINKING_BUDGET_RE.search(_strip_provider_prefix(model)))


def _thinking_request_kwargs(model: str, effort: EffortLevel = "medium") -> dict[str, Any]:
    """Build thinking/effort kwargs for Claude 4.6+/5.x and legacy pre-4.6 models.

    Note: ``effort`` is ignored for pre-4.6 models; ``xhigh`` requires Claude 4.7+.
    """
    if effort not in EFFORT_LEVELS:
        raise ValueError(f"Unsupported effort {effort!r}; expected one of {', '.join(EFFORT_LEVELS)}")
    if _uses_legacy_thinking_budget(model):
        return {
            "thinking": {
                "type": "enabled",
                "budget_tokens": 10000,
            }
        }
    if effort == "xhigh" and _CLAUDE_4_6_RE.search(_strip_provider_prefix(model)):
        raise ValueError(
            f"effort='xhigh' is not supported on {model}; use low, medium, high, or max"
        )
    return {
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": effort},
    }


def _block_get(block: Any, key: str, default: Any = None) -> Any:
    """Read a field from either an Anthropic SDK block object or a plain dict."""
    if isinstance(block, dict):
        return block.get(key, default)
    return getattr(block, key, default)


def _extract_response_parts(content: Sequence[Any]) -> tuple[str, str]:
    """Extract thinking and text strings from a Messages API content block sequence."""
    thinking_parts: list[str] = []
    text_parts: list[str] = []
    for block in content:
        block_type = _block_get(block, "type")
        if block_type == "thinking":
            thinking = _block_get(block, "thinking", "") or ""
            if thinking:
                thinking_parts.append(thinking)
        elif block_type == "text":
            text = _block_get(block, "text", "") or ""
            if text:
                text_parts.append(text)
    return "\n".join(thinking_parts), "".join(text_parts)


def _parse_new_description(text: str) -> tuple[str, bool]:
    """Extract the proposed description and whether <new_description> tags were matched."""
    match = _NEW_DESCRIPTION_RE.search(text)
    if match:
        return match.group(1).strip().strip('"'), True
    return text.strip().strip('"'), False


def _validate_response(
    *,
    model: str,
    stage: str,
    stop_reason: str | None,
    text: str,
    description: str,
    has_tag: bool,
) -> None:
    """Raise RuntimeError on refusals, incomplete max_tokens truncation, or empty output."""
    if stop_reason == "refusal":
        raise RuntimeError(f"Model {model!r} refused the {stage} request (stop_reason='refusal')")
    if stop_reason == "max_tokens" and not has_tag:
        raise RuntimeError(
            f"Model {model!r} hit max_tokens during {stage} before closing <new_description> "
            "(try a lower --effort level)"
        )
    if not text.strip() or not description:
        raise RuntimeError(
            f"Model {model!r} returned an empty description during {stage} (stop_reason={stop_reason!r})"
        )


def improve_description(
    client: anthropic.Anthropic,
    skill_name: str,
    skill_content: str,
    current_description: str,
    eval_results: dict,
    history: list[dict],
    model: str,
    test_results: dict | None = None,
    log_dir: Path | None = None,
    iteration: int | None = None,
    effort: EffortLevel = "medium",
) -> str:
    """Call Claude to improve the description based on eval results."""
    failed_triggers = [
        r for r in eval_results["results"]
        if r["should_trigger"] and not r["pass"]
    ]
    false_triggers = [
        r for r in eval_results["results"]
        if not r["should_trigger"] and not r["pass"]
    ]

    # Build scores summary
    train_score = f"{eval_results['summary']['passed']}/{eval_results['summary']['total']}"
    if test_results:
        test_score = f"{test_results['summary']['passed']}/{test_results['summary']['total']}"
        scores_summary = f"Train: {train_score}, Test: {test_score}"
    else:
        scores_summary = f"Train: {train_score}"

    prompt = f"""You are optimizing a skill description for a Claude Code skill called "{skill_name}". A "skill" is sort of like a prompt, but with progressive disclosure -- there's a title and description that Claude sees when deciding whether to use the skill, and then if it does use the skill, it reads the .md file which has lots more details and potentially links to other resources in the skill folder like helper files and scripts and additional documentation or examples.

The description appears in Claude's "available_skills" list. When a user sends a query, Claude decides whether to invoke the skill based solely on the title and on this description. Your goal is to write a description that triggers for relevant queries, and doesn't trigger for irrelevant ones.

Here's the current description:
<current_description>
"{current_description}"
</current_description>

Current scores ({scores_summary}):
<scores_summary>
"""
    if failed_triggers:
        prompt += "FAILED TO TRIGGER (should have triggered but didn't):\n"
        for r in failed_triggers:
            prompt += f'  - "{r["query"]}" (triggered {r["triggers"]}/{r["runs"]} times)\n'
        prompt += "\n"

    if false_triggers:
        prompt += "FALSE TRIGGERS (triggered but shouldn't have):\n"
        for r in false_triggers:
            prompt += f'  - "{r["query"]}" (triggered {r["triggers"]}/{r["runs"]} times)\n'
        prompt += "\n"

    if history:
        prompt += "PREVIOUS ATTEMPTS (do NOT repeat these — try something structurally different):\n\n"
        for h in history:
            train_s = f"{h.get('train_passed', h.get('passed', 0))}/{h.get('train_total', h.get('total', 0))}"
            test_s = f"{h.get('test_passed', '?')}/{h.get('test_total', '?')}" if h.get('test_passed') is not None else None
            score_str = f"train={train_s}" + (f", test={test_s}" if test_s else "")
            prompt += f'<attempt {score_str}>\n'
            prompt += f'Description: "{h["description"]}"\n'
            if "results" in h:
                prompt += "Train results:\n"
                for r in h["results"]:
                    status = "PASS" if r["pass"] else "FAIL"
                    prompt += f'  [{status}] "{r["query"][:80]}" (triggered {r["triggers"]}/{r["runs"]})\n'
            if h.get("note"):
                prompt += f'Note: {h["note"]}\n'
            prompt += "</attempt>\n\n"

    prompt += f"""</scores_summary>

Skill content (for context on what the skill does):
<skill_content>
{skill_content}
</skill_content>

Based on the failures, write a new and improved description that is more likely to trigger correctly. When I say "based on the failures", it's a bit of a tricky line to walk because we don't want to overfit to the specific cases you're seeing. So what I DON'T want you to do is produce an ever-expanding list of specific queries that this skill should or shouldn't trigger for. Instead, try to generalize from the failures to broader categories of user intent and situations where this skill would be useful or not useful. The reason for this is twofold:

1. Avoid overfitting
2. The list might get loooong and it's injected into ALL queries and there might be a lot of skills, so we don't want to blow too much space on any given description.

Concretely, your description should not be more than about 100-200 words, even if that comes at the cost of accuracy.

Here are some tips that we've found to work well in writing these descriptions:
- The skill should be phrased in the imperative -- "Use this skill for" rather than "this skill does"
- The skill description should focus on the user's intent, what they are trying to achieve, vs. the implementation details of how the skill works.
- The description competes with other skills for Claude's attention — make it distinctive and immediately recognizable.
- If you're getting lots of failures after repeated attempts, change things up. Try different sentence structures or wordings.

I'd encourage you to be creative and mix up the style in different iterations since you'll have multiple opportunities to try different approaches and we'll just grab the highest-scoring one at the end. 

Please respond with only the new description text in <new_description> tags, nothing else."""

    thinking_kwargs = _thinking_request_kwargs(model, effort=effort)
    transcript: dict[str, Any] = {
        "iteration": iteration,
        "model": model,
        "effort": effort,
        "prompt": prompt,
    }
    try:
        # Keep max_tokens at 16000 for non-streaming messages.create(); validate
        # stop_reason below in case high/xhigh/max thinking exhausts the budget.
        response = client.messages.create(
            model=model,
            max_tokens=16000,
            **thinking_kwargs,
            messages=[{"role": "user", "content": prompt}],
        )

        # Extract thinking and text from response
        stop_reason = getattr(response, "stop_reason", None)
        thinking_text, text = _extract_response_parts(response.content)
        description, has_tag = _parse_new_description(text)

        transcript.update(
            {
                "stop_reason": stop_reason,
                "thinking": thinking_text,
                "response": text,
                "parsed_description": description,
                "char_count": len(description),
                "over_limit": len(description) > 1024,
            }
        )
        _validate_response(
            model=model,
            stage="description improvement",
            stop_reason=stop_reason,
            text=text,
            description=description,
            has_tag=has_tag,
        )

        # If over 1024 chars, ask the model to shorten it while preserving
        # assistant thinking blocks intact across multi-turn requests (required
        # by preserved-thinking prefix checks on Claude 5.x/extended-thinking models).
        if len(description) > 1024:
            shorten_prompt = f"Your description is {len(description)} characters, which exceeds the hard 1024 character limit. Please rewrite it to be under 1024 characters while preserving the most important trigger words and intent coverage. Respond with only the new description in <new_description> tags."
            shorten_response = client.messages.create(
                model=model,
                max_tokens=16000,
                **thinking_kwargs,
                messages=[
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": response.content},
                    {"role": "user", "content": shorten_prompt},
                ],
            )

            shorten_stop_reason = getattr(shorten_response, "stop_reason", None)
            shorten_thinking, shorten_text = _extract_response_parts(shorten_response.content)
            shortened, shorten_has_tag = _parse_new_description(shorten_text)

            transcript.update(
                {
                    "rewrite_prompt": shorten_prompt,
                    "rewrite_stop_reason": shorten_stop_reason,
                    "rewrite_thinking": shorten_thinking,
                    "rewrite_response": shorten_text,
                    "rewrite_description": shortened,
                    "rewrite_char_count": len(shortened),
                }
            )
            _validate_response(
                model=model,
                stage="description shortening",
                stop_reason=shorten_stop_reason,
                text=shorten_text,
                description=shortened,
                has_tag=shorten_has_tag,
            )
            description = shortened

        transcript["final_description"] = description
    finally:
        if log_dir:
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = log_dir / f"improve_iter_{iteration or 'unknown'}.json"
            log_file.write_text(json.dumps(transcript, indent=2))

    return description


def main():
    parser = argparse.ArgumentParser(description="Improve a skill description based on eval results")
    parser.add_argument("--eval-results", required=True, help="Path to eval results JSON (from run_eval.py)")
    parser.add_argument("--skill-path", required=True, help="Path to skill directory")
    parser.add_argument("--history", default=None, help="Path to history JSON (previous attempts)")
    parser.add_argument("--model", required=True, help="Model for improvement")
    parser.add_argument(
        "--effort",
        default="medium",
        choices=list(EFFORT_LEVELS),
        help=(
            "Effort level for adaptive-thinking models (default: medium; "
            "ignored on pre-4.6 models; xhigh requires Claude 4.7+)"
        ),
    )
    parser.add_argument("--verbose", action="store_true", help="Print progress to stderr")
    args = parser.parse_args()

    skill_path = Path(args.skill_path)
    if not (skill_path / "SKILL.md").exists():
        print(f"Error: No SKILL.md found at {skill_path}", file=sys.stderr)
        sys.exit(1)

    eval_results = json.loads(Path(args.eval_results).read_text())
    history = []
    if args.history:
        history = json.loads(Path(args.history).read_text())

    name, _, content = parse_skill_md(skill_path)
    current_description = eval_results["description"]

    if args.verbose:
        print(f"Current: {current_description}", file=sys.stderr)
        print(f"Score: {eval_results['summary']['passed']}/{eval_results['summary']['total']}", file=sys.stderr)

    import anthropic

    client = anthropic.Anthropic()
    new_description = improve_description(
        client=client,
        skill_name=name,
        skill_content=content,
        current_description=current_description,
        eval_results=eval_results,
        history=history,
        model=args.model,
        effort=args.effort,
    )

    if args.verbose:
        print(f"Improved: {new_description}", file=sys.stderr)

    # Output as JSON with both the new description and updated history
    output = {
        "description": new_description,
        "history": history + [{
            "description": current_description,
            "passed": eval_results["summary"]["passed"],
            "failed": eval_results["summary"]["failed"],
            "total": eval_results["summary"]["total"],
            "results": eval_results["results"],
        }],
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
