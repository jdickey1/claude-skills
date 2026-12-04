# Lint (formerly skill-doctor)

Static audit of every `SKILL.md` under `~/.claude/skills/` and `~/.claude/plugins/cache/`. Finds broken references, dark skills (no trigger phrases), routing collisions, orphan scripts, and broken or orphan skill symlinks. Zero dependencies, runs in seconds. Mechanical checks only.

Scripts live in this skill: `scripts/skill-doctor.mjs` (static lint) and `scripts/skill-routing-eval.mjs` (live routing eval). Tests: `node --test <skill-creator>/scripts/test/`.

## When to run

- After installing or updating a plugin
- Before shipping a new skill
- Monthly maintenance
- When the user suspects a skill isn't firing ("I wrote X but Claude never uses it")

## Fix mode

`--fix` only touches frontmatter `description`; body stays untouched. Run against source repos (`--root ~/Projects/my-plugin`), not `~/.claude/plugins/cache` — cache copies get overwritten on the next plugin update. Always `--fix-dry` first, then git-diff after `--fix` to review before committing. Keep `expires_when:` at column 0 or `--fix` deletes it (see `references/expires-when.md`).

Note: `--root <dir>` scans `<dir>/.claude/skills` and `<dir>/.claude/plugins/cache`, not `<dir>` itself.

## Routing eval (skill-routing-eval)

Static checks tell you a description *looks* routable. The routing eval tells you whether Claude actually picks the right skill for real intents. Drop a `skill.evals.json` next to any `SKILL.md`:

```json
{
  "positives": ["intent that should route here", "another phrasing", ...],
  "negatives": ["unrelated request", "different skill's job", ...]
}
```

Then:

```bash
node ${CLAUDE_PLUGIN_ROOT}/skills/skill-creator/scripts/skill-routing-eval.mjs
```

Each positive should route to the skill's name; each negative should NOT. The tool reports positive/negative pass rates per skill. Responses are cached by `(model + full skill catalog + intent)` hash so unchanged descriptions don't re-bill. Useful flags: `--skill <name>` for one skill, `--no-cache` to force re-run, `--model <id>` to swap routers (defaults to `claude-haiku-4-5`, ~$0.30 for 100 skills × 15 intents), `--concurrency <n>` (default 4), `--cache-dir <dir>` (default `~/.claude/skill-doctor/cache`), `--json`, `-v`. Requires `ANTHROPIC_API_KEY`. Exit codes: `0` all pass / `1` some failures / `2` hard error.

The eval is *separate* from the static audit — run it when you change a description or add a new skill, not on every audit pass.

## How to present results

1. Run the CLI and capture stdout.
2. Summarize the error and warning counts in one line. If the exit code is 0, say so in one line and stop.
3. Group findings by check (`frontmatter`, `scripts`, `symlink`, `dark-skill`, `collision`, `orphan`) — the CLI already does this, don't re-sort.
4. Name the top 3-5 highest-impact findings (errors first, then collisions, then dark skills) and one concrete next action — not a generic "review the warnings" but something like "Rewrite `write-headline` description to disambiguate from `write-web`."
5. For each finding, recommend the concrete fix:
   - `frontmatter` short description → rewrite with "USE WHEN …" trigger clause
   - `scripts` missing file → check if path is stale or script was renamed
   - `symlink` broken → re-point the link or delete it; orphan → link the skill dir that holds `SKILL.md`, not its parent
   - `orphan` → either reference it from a skill or delete it
   - `collision` → rewrite one description to disambiguate
   - `dark-skill` → add explicit trigger phrases ("Use when X", "Whenever Y")

## Gotchas

- **User-level skills in `~/.claude/skills/`** have no plugin wrapper, so `pluginDir` resolves to `~/.claude`. The orphan check skips this case to avoid flagging harness-level scripts (statusline, update-plugins, etc.) as plugin orphans.
- **Script resolution tries skill-local first, then plugin-level.** A reference like `bash scripts/measure.sh` resolves to `<skillDir>/scripts/measure.sh` (compound-engineering convention) or `<pluginDir>/scripts/measure.sh` (older convention). Only flagged as missing if neither exists.
- **Teaching plugins (plugin-dev, skill-creator) produce false-positive script errors.** Their SKILL.md bodies include code-fenced *examples* like `bash scripts/test.sh` to teach users what to write, but those scripts don't actually exist in the plugin. Verify each script error against the skill body before filing as a real bug — it may just be pedagogical prose.
- **Jaccard is a weak collision signal.** It catches shared vocabulary, not shared *intent*. A warning pair isn't automatically broken — skim both descriptions and decide.
- **Dark-skill heuristic is a regex.** Skills with prose descriptions ("handles payroll" or "for billing workflows") may trip the warning despite routing fine in practice. Confirm by running a test prompt through Claude before rewriting.
- **Plugin cache dedup keeps newest mtime per (source/plugin/skill).** If a plugin was installed from two different marketplaces, both copies are scanned separately — that's intentional.
- **Symlinked skills are not linted.** The symlink check only verifies top-level links in `<root>/.claude/skills`; discovery does not follow links, so checks 1-5 skip linked skill dirs.
