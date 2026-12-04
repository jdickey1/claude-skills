# Voice Audit

Check a finished draft against a voice before it ships. The output is a violation report with in-voice fixes. This is a checker, not a writer: draft with the main skill, then audit.

Use it when the user asks "does this match our voice?", "is this on-brand?", "check tone", or "check for AI tells", or when a draft (yours or theirs) is about to publish. Don't use it for grammar checks or for judging whether an argument is strong.

The self-audit pass in SKILL.md is the writer checking their own draft before delivery. A voice audit is the separate review step, run on a draft that already exists.

## Capture intent

1. **Which voice?** Infer it from the context when you can (the project, the byline, the channel). If two voices could apply, ask.
2. **Where is the draft?** Pasted text, a file path, or a note.
3. **What threshold?** Default: report blockers and major issues, and put minor issues in a separate "nice to fix" list. Report every issue only when the user asks for it.

## Read the rules first

Read the voice rules in full before you scan. Don't audit from memory. Voices change, and a stale rule makes a wrong report.

Sources, in order of precedence:

1. The project's own style guide, if it has one. Prefer a machine-readable version (a config or code file) over prose.
2. Captured voice context in the project CLAUDE.md, from `/writing:teach-writing`.
3. A shop overlay skill, if one is installed (see "Shop overlay" in SKILL.md).
4. The universal rules in SKILL.md, the patterns in [ai-slop-patterns.md](ai-slop-patterns.md), and the binary checks in [quality-checks.md](quality-checks.md).

Captured voice beats a universal default where they conflict (rule #15). AI tells never count as voice, even when they appear in the writer's past work.

## Severity

| Tier | What goes here | Action |
|------|----------------|--------|
| Blocker | Any check that never yields to voice (quality-checks.md lists them: em dashes, banned buzzwords, slop patterns, reframes, copula avoidance, editorial-edit tics, elected-official titles). A banned phrase in the project's own rules. A headline the body doesn't support. A source cited for something it doesn't say. | Fix before it ships. |
| Major | A voice marker the rules require is missing. A generic close or CTA. Stacked questions. A structure the voice requires is absent. | Should fix. |
| Minor | Rhythm drift, a word slightly off register, mild repetition. | Nice to fix. |

Every flag names the rule it breaks. If you can't name the rule, it isn't a violation. Say it in the summary as a note, or drop it.

## Process

1. Read the draft. Name the voice and the channel.
2. Read the rule sources above, in full.
3. Run the greppable checks in quality-checks.md first. Search the draft for the em dash character (U+2014) with grep; don't trust your read.
4. Read the draft for the structural patterns in ai-slop-patterns.md and editorial-edit-patterns.md. These don't grep. Match on intent, not exact wording.
5. Check for the voice markers the rules require. The list depends on the voice. Examples: contractions, specific names and numbers in place of vague claims, paragraph length for the channel, a required structure (such as situation, complication, question, answer for a policy brief).
6. For each violation, record the exact quote, where it is, the rule it breaks, and a fix written in the voice.
7. Give a verdict.

## Output template

```
# Voice Audit: [draft title]

Source: [file path or "pasted"]
Rules applied: [the files and sections you read]
Verdict: SHIP-READY | NEEDS EDITS | REWRITE RECOMMENDED
Violations: [N] blockers · [N] major · [N] minor

## Blockers

### [Rule]: [paragraph or line ref]
Original:
> [exact quote]

Why: [the rule, and what the reader would notice]

Fix:
> [replacement, in voice]

## Major
[same format]

## Minor
[same format]

## Keep
- [2-4 things the draft does right]

## Summary
[1-2 sentences: the biggest gap, and whether fixes or a rewrite is faster]
```

Use REWRITE RECOMMENDED when the draft trips four or more slop patterns (the scoring rule in rule #13), or when line fixes would touch most paragraphs.

## Audit mistakes

| Mistake | Why it fails |
|---------|--------------|
| A verdict with no rule ("feels off-brand") | The writer can't act on it. |
| A flag with no fix | The writer has to redo the audit's work. |
| Auditing from memory of the rules | The rules may have changed. |
| A severity with no reason | Severity decides what gets fixed. Explain it. |
| Rewriting the whole draft when a line fix will do | This is a checker. Hand a rewrite back to the main skill. |
| No "Keep" section | Feedback that is only negative makes the next draft worse. |

## Stop and ask

- No voice rules exist for this project, and the user hasn't described the voice.
- The draft mixes voices (for example, an article that quotes a memo in another voice). Ask which voice applies to which part.
- The verdict is a rewrite and the user is on a deadline. Offer the rewrite through the main skill, or a ship-with-caveats list.
- Two rule sources contradict each other. Quote both and ask which one wins.

When the user says a flag was wrong, or catches a miss, log it in the skill's learning journal (see "Learning" in SKILL.md) with the rule name.
