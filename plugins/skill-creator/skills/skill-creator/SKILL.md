---
name: skill-creator
description: "Use when creating a skill from scratch, updating or optimizing an existing skill, running evals or benchmarks on a skill, optimizing a skill's description for triggering accuracy, or instrumenting a skill with learning loops. Also use to lint installed skills: \"skill doctor\", \"audit my skills\", \"lint skills\", \"find dark skills\", \"skill collisions\", broken skill symlinks."
version: 1.1.0
effort: high
---

# Skill Creator

Create skills and improve them through test-driven development with learning loops.

**The lifecycle:** Capture Intent → Plan → Draft → Test (RED/GREEN) → Harden (REFACTOR) or Autoresearch → Instrument → Optimize Description → Deploy → Learn → Repeat

Find where the user is in this lifecycle and jump in. If the user says "just vibe with me," skip the formal process.

This file keeps the house conventions and the commands. The full text of each generic step (communicating with the user, classification tables, eval-run prompts, refactor principles, platform notes) is in `references/workflow-detail.md`. Match your vocabulary to the user, and explain each subagent, script, or design choice as you make it.

## Phase 1: Capture Intent

**Key questions (minimum before proceeding):**
1. What should this skill enable Claude to do?
2. When should it trigger? (what user phrases/contexts)
3. What's the expected output format?

**Intent gate — do not proceed to Phase 2 until you can answer all three.** Extract answers from the conversation first, confirm, and ask only for what is missing. Then interview for edge cases, formats, example files, success criteria, and dependencies.

Classify the skill **type** (Discipline, Technique, Pattern, Reference, Wrapper, Generator: sets the testing approach) and **design pattern** (Tool Wrapper, Generator, Reviewer, Inversion, Pipeline: sets the file template). Tables and heuristics: `references/workflow-detail.md#phase-1-capture-intent`. Tell the user your classification; if unsure, give the top two and ask.

### Destination Triage

Before planning or drafting, decide **where this skill will live**. The destination affects manifest files, marketplace registration, naming, license, and what gets committed where.

| Destination | When to use |
|---|---|
| **Public marketplace plugin repo** | Skill is generally useful, no proprietary content, you want others to install it |
| **Private marketplace plugin repo** | Skill embeds client-confidential workflows, proprietary patterns, or org-internal tooling |
| **Personal global skills folder** (`~/.claude/skills/`) | Solo experimentation, not yet ready to publish, no plugin packaging needed |
| **Workspace-scoped** (`.claude/skills/` in a project) | Only relevant inside one project; never needed elsewhere |
| **Existing plugin in either repo** | Skill is a natural extension of an already-installed plugin (e.g., a sibling skill that shares context) |
| **One-off / throwaway** | Single-session use; don't persist |

**How to decide:**
1. **Check user memory and project files first.** Read `MEMORY.md`, `CLAUDE.md`, and any feedback memories before asking. Many users have a stored convention ("all my skills go in repo X by default unless Y").
2. **Ask only if the destination is still ambiguous.** Recommend a default based on what you found, then confirm.
3. **Surface the trade-off** when it matters: "This skill embeds [client name] domain knowledge — recommend the private repo. OK?"
4. **Own plugin or existing one?** A new plugin gets its own marketplace entry, trigger surface, and namespace. Adding to an existing plugin is lighter but dilutes that plugin's description and triggering precision.

The destination is a one-way door once you push. **Save the convention:** if the user states a destination rule for the first time, save it as a feedback memory.

### Overlay pattern (public skill + private shop overlay)

When a skill is mostly generic but needs shop-specific paths, voice, runbooks, or brand tokens, split it. The public skill holds the generic method and a short `## Shop overlay` section: "If the skill `<overlay-name>` is installed, load it before <step>. That overlay owns <what>. Skip if it is not present. Do not put shop paths in this file." The private overlay skill lives in the private repo and holds the shop detail. Name the overlay in the public description too (e.g. `writing` → `house-writing`).

## Phase 1.5: Plan the Skill

**Invoke `/ce:plan` with the skill's feature description.** Read `references/skill-plan-guide.md` for what the plan covers: identity, triggers, integration points, plugin structure, content outline, delivery checklist. Planning catches integration surface that prose drafting misses (a missed `marketplace.json` entry is the standing example).

**Skip planning when:** single-file skill with no external dependencies; improving an existing skill; or the user says "just draft it" / "skip planning".

## Phase 2: Draft the Skill

Read `references/skill-structure.md` for anatomy, templates, and progressive disclosure. Writing principles: `references/workflow-detail.md#phase-2-writing-principles` (keep SKILL.md under 500 lines).

**Description rule:** start with "Use when..." — triggering conditions only, never a workflow summary. A description that summarizes the workflow gets followed instead of the skill body. Full guide: `references/cso-guide.md`.

**`expires_when` (optional frontmatter):** record the observable model or tooling condition that retires the skill, or more often one section of it. It must sit at **column 0** in the frontmatter; an indented key is deleted by `skill-doctor.mjs --fix`. Value shape, clocks, and examples: `references/expires-when.md`.

**Marketplace check (do this NOW, not later):** if the skill is in a plugin inside a marketplace repo (has `.claude-plugin/marketplace.json`), add the plugin entry to `marketplace.json` in the same commit as the plugin files. Plugins that miss registration disappear with no error. See Phase 7 "Marketplace Sync".

Draft 2-3 realistic test prompts, review them with the user, and save to `evals/evals.json` (prompts only, no assertions yet; schema in `references/schemas.md`):

```json
{
  "skill_name": "example-skill",
  "evals": [
    { "id": 1, "prompt": "User's task prompt", "expected_output": "Description of expected result", "files": [] }
  ]
}
```

## Phase 3: RED/GREEN — Test

One continuous sequence; don't stop partway. Results go in `<skill-name>-workspace/` (sibling of the skill dir), as `iteration-N/eval-N/`. Full step text, prompt templates, and the pressure-testing table: `references/workflow-detail.md#phase-3-redgreen--test`.

1. **Spawn all runs in parallel**, in one turn: with-skill → `with_skill/outputs/`; baseline → `without_skill/outputs/` (new skill) or a `cp -r` snapshot → `old_skill/outputs/` (existing skill). Write `eval_metadata.json` per test case.
2. **Draft assertions while runs execute.** Objectively verifiable, descriptive names. Don't force assertions on subjective skills.
3. **Capture timing at once.** Save `total_tokens` and `duration_ms` from each completion notification to `timing.json`. They are not persisted anywhere else.
4. **Grade** with `agents/grader.md` → `grading.json`. Expectations must use fields `text`, `passed`, `evidence` (the viewer depends on these names).
5. **Aggregate.** Pass the model IDs the subagents actually ran as; omit a flag if unsure, never guess:
   ```bash
   python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name> \
     --executor-model <model-id-that-ran-eval-subagents> \
     --analyzer-model <model-id-that-ran-grader>
   ```
   Produces `benchmark.json` and `benchmark.md`. Then an analyst pass with `agents/analyzer.md`.
6. **Launch the viewer** (add `--previous-workspace <workspace>/iteration-<N-1>` from iteration 2):
   ```bash
   nohup python <skill-creator-path>/eval-viewer/generate_review.py \
     <workspace>/iteration-N \
     --skill-name "my-skill" \
     --benchmark <workspace>/iteration-N/benchmark.json \
     > /dev/null 2>&1 &
   VIEWER_PID=$!
   ```
7. **Read `feedback.json`** when the user returns (empty = fine), then `kill $VIEWER_PID 2>/dev/null`.

Pressure-test by skill type: `references/bulletproofing.md`.

## Phase 4: REFACTOR — Harden

Generalize from feedback (don't overfit), keep the prompt lean, explain the why, bundle repeated helper work into `scripts/`, and counter rationalizations (`references/bulletproofing.md`). Loop: apply, rerun all cases into `iteration-<N+1>/` with baselines, relaunch the viewer with `--previous-workspace`, read feedback. Stop when the user is happy, feedback is empty, or progress stalls. Full text: `references/workflow-detail.md#phase-4-refactor--harden`.

## Phase 4b: AUTORESEARCH — Autonomous Optimization

Use when the user says "run autoresearch", "optimize this skill", "improve this skill autonomously", or wants hands-off improvement. The skill must already exist.

**STOP. Run no experiments until the user confirms:** target SKILL.md path; 3-5 test inputs; 3-6 binary eval criteria (`references/eval-guide.md`); runs per experiment (default 5); budget cap (default none); optional guard assertions; version name for the working copy.

**Key rules:** ONE change per iteration. Binary evals only. NEVER modify the original SKILL.md (work in `autoresearch-[skill-name]/[version-name].md`, keep `SKILL.md.baseline`). NEVER stop to ask between experiments. Update the dashboard (`scripts/generate_dashboard.py`) after every experiment. Log everything; the changelog is the most valuable artifact.

Protocol: `references/autoresearch.md`. Execution steps and output layout: `references/workflow-detail.md#phase-4b-autoresearch--execution-and-output`. Data formats: `references/schemas.md`.

## Phase 5: Learning Instrumentation

Before deploying, add a `## Learning` section so the skill improves itself. Read `references/learning-loops.md` for the template, event schema, and JSONL journal convention. Capture corrections, failures, and pattern discoveries. Analyze accumulated events with `scripts/promote_learnings.py` to propose skill changes. Keep it to 10-20 lines. Event emission needs file-writing tools, so it does not accumulate on Claude.ai.

## Phase 6: Optimize Description

1. Write 20 trigger queries, 8-10 `should_trigger: true` and 8-10 near-miss `false`: `[{"query": "...", "should_trigger": true}]`. Realistic and specific.
2. Review with the user through `assets/eval_review.html` (fill the three `__*_PLACEHOLDER__` tokens, open, user clicks "Export Eval Set").
3. Run the loop (60/40 train/test split, 3 runs per query, best by test score):
   ```bash
   python -m scripts.run_loop \
     --eval-set <path-to-trigger-eval.json> \
     --skill-path <path-to-skill> \
     --model <model-id-powering-this-session> \
     --max-iterations 5 \
     --verbose
   ```
4. Put `best_description` in the frontmatter. Show before/after with train and test scores. Check with `scripts/improve_description` if needed.

Detail: `references/workflow-detail.md#phase-6-optimize-description--query-and-review-rules`.

## Phase 7: Package and Deploy

```bash
python -m scripts.package_skill <path/to/skill-folder>
```

Present the `.skill` file with a summary of what was built and the eval results. Commit if appropriate.

### Marketplace Sync (required for marketplace-hosted plugins)

If the plugin is registered in a marketplace repo (`.claude-plugin/marketplace.json`), you MUST check the manifest after:

- **Creating a plugin** → add an entry with name, description, source path, category, and homepage
- **Renaming a plugin** → update `name` and `source` path to the new directory name
- **Changing a plugin description** → update `description` to match `plugin.json`
- **Deleting a plugin** → remove its entry

The loader resolves plugins by the `source` path. A mismatch makes the plugin disappear with no error.

```bash
# From the marketplace repo root, check for mismatches
for dir in plugins/*/; do
  name=$(basename "$dir")
  grep -q "\"./plugins/$name\"" .claude-plugin/marketplace.json || echo "MISSING from marketplace.json: $name"
done
```

Put the `marketplace.json` update in the same commit as the plugin change. Never split them.

## Lint (formerly skill-doctor)

Static audit of every `SKILL.md` under `<root>/.claude/skills/` and `<root>/.claude/plugins/cache/`. Mechanical checks, zero dependencies, seconds to run. Run after installing or updating a plugin, before shipping a skill, and monthly.

| # | Check | Severity |
|---|-------|----------|
| 1 | Frontmatter valid (name, description, sensible length) | error / warn |
| 2 | Referenced scripts exist (`scripts/*.mjs`, `bin/*`, etc.) | error |
| 3 | Orphan scripts (exist in plugin, no SKILL.md references them) | warn |
| 4 | Description collisions (Jaccard ≥ 0.5 on two descriptions) | warn |
| 5 | Dark-skill heuristic (description has no trigger phrase) | warn |
| 6 | Skill symlinks in `<root>/.claude/skills`: broken target / target without SKILL.md | error / warn |

```bash
node ${CLAUDE_PLUGIN_ROOT}/skills/skill-creator/scripts/skill-doctor.mjs
```

Flags: `--root <dir>` (scan `<dir>/.claude/...` instead of `$HOME`), `--json`, `-v` (list every skill), `--fix-dry` (preview LLM-rewritten descriptions for over-long / dark skills), `--fix` (apply in place; needs `ANTHROPIC_API_KEY`; frontmatter `description` only), `--fix-model <id>` (default `claude-haiku-4-5`). Exit codes: `0` clean / `1` warnings only / `2` errors present. Always `--fix-dry` first, and run `--fix` on source repos, never `~/.claude/plugins/cache`.

Live routing eval (does Claude actually pick the skill?): `scripts/skill-routing-eval.mjs` with a `skill.evals.json` next to the SKILL.md. Fix-mode notes, routing eval, how to present results, and false-positive gotchas: `references/lint.md`. Tests: `node --test scripts/test/`.

## Improving an Existing Skill

- **Doesn't trigger reliably** → Phase 6
- **Triggers but outputs are wrong** → snapshot, then Phase 3 with old vs new
- **Add learning loops** → Phase 5
- **"Just make it better"** → Phase 3 baseline, then iterate

**Always snapshot before editing** to `<workspace>/skill-snapshot/`; it is the baseline for all eval runs. Use `--previous-workspace` on reruns. For rigorous A/B, use `agents/comparator.md` (blind) and `agents/analyzer.md`.

**Platforms:** Claude Code supports everything. Claude.ai has no subagents, baselines, viewer, benchmarks, or description optimization (`claude -p`); run evals inline, packaging still works. Cowork runs subagents but has no display: use the viewer's `--static <output_path>`, and generate the viewer before you evaluate outputs yourself. Detail: `references/workflow-detail.md#platform-specific-instructions`.

## Reference Files

| File | Purpose |
|------|---------|
| `references/workflow-detail.md` | Full text of the generic workflow steps condensed here |
| `references/schemas.md` | JSON schemas for evals, grading, benchmark, and learning events |
| `references/skill-plan-guide.md` | What to include when planning a skill via /ce:plan |
| `references/skill-structure.md` | Skill anatomy, templates, progressive disclosure patterns |
| `references/cso-guide.md` | Description optimization for triggering accuracy (CSO) |
| `references/bulletproofing.md` | Testing methodology, pressure scenarios, rationalization defense |
| `references/expires-when.md` | `expires_when` frontmatter: value shape, clocks, column-0 rule |
| `references/learning-loops.md` | Self-improving feedback loop system and event schemas |
| `references/eval-guide.md` | How to write binary yes/no eval criteria for skill optimization |
| `references/autoresearch.md` | Autonomous hill-climbing loop protocol |
| `references/lint.md` | skill-doctor lint and routing eval: usage, presentation, gotchas |
| `agents/grader.md` | How to evaluate assertions against outputs |
| `agents/comparator.md` | Blind A/B comparison between two outputs |
| `agents/analyzer.md` | Deep analysis of benchmark results and version differences |

## Escalation Protocol

**STOP and ask the user before proceeding when:**
- Phase 4b (Autoresearch) baseline score is already 90%+ — confirm whether optimization is worthwhile
- Eval criteria are ambiguous or subjective — refine before running experiments
- A mutation causes a regression on guard assertions — stop the loop and report
- The skill's description optimization changes trigger behavior significantly (>20% delta on should-not-trigger queries)
- About to overwrite the original SKILL.md (autoresearch should only modify the working copy)
- Marketplace manifest update is needed and the repo has uncommitted changes

**Do NOT escalate (handle autonomously):** RED/GREEN eval cycles with parallel subagents; drafting and running assertions; launching the eval viewer; REFACTOR iterations based on feedback; packaging and deploying skills.

## Completion Status

```
SKILL: {skill-name}
═══════════════════════════
Planned: {yes/no — via /ce:plan or skipped}
Phase completed: {1-7 or specific phase name}
Eval results: {pass rate}% ({N}/{total} assertions passing)
Iterations: {count} (baseline → final)
Delta: {baseline score}% → {final score}%
Description optimized: {yes/no — train/test scores}
Deployed: {yes/no — packaged as .skill}
Marketplace: {in sync / needs update / N/A}
═══════════════════════════
```

## Verification of Claims

- **Eval pass rates must cite actual grading.json results**, not estimated from output review.
- **"Skill improved" must show before/after benchmark comparison**, not just the final score.
- **Description optimization scores must report both train AND test set performance** to show no overfitting.
- **Timing data (tokens, duration) must come from subagent completion notifications**, not estimates.
- **Marketplace sync claims must show the verification command output** (grep for the plugin name in marketplace.json).

## Gotchas

- **Phase 3 requires subagents** — parallel eval runs only work in Claude Code (and Cowork). Claude.ai users hit this mid-workflow. Check platform capability before starting Phase 3.
- **Timing data is ephemeral** — `total_tokens` and `duration_ms` appear only in the subagent completion notification. If not captured immediately to `timing.json`, the data is lost forever.
- **`expires_when` must be at column 0** — indented under a wrapped description, `--fix` deletes it silently.
