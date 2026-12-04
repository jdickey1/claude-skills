# Digest reference: Hyperscale DB registration and operator queue (§7b, §7c)

> Part of the `digest` skill. Section, Step, EVAL and Gotchas references point back to `SKILL.md`. Moved sections: §3 and §4 → `references/fetch.md`; §3b → `references/video.md`; §5d → `references/adoption-pass.md`; §6 → `references/templates.md`; §7b and §7c → `references/hyperscale-and-queue.md`; EVALs 1-15 → `references/quality-checks.md`; §9 batch mode → `references/batch.md`.

## 7b. Hyperscale DB Source Registration (conditional)

Skip when Step 0b or Step 0c — those paths already exited. Do not register a health keep-file in hyperscale_db.

Citable data-center reference material should land in the `hyperscale_db` `sources` table automatically, so Hyperscale News content work can find it later without anyone remembering to register it by hand. Run this step after saving the digest.

**Register when BOTH are true:**

1. **Topic gate** — the content is substantively about data centers / AI infrastructure: siting, power/grid, water, land use, noise, opposition politics, tax/abatement policy, or messaging research on any of those. A passing mention of data centers in unrelated content does not qualify.
2. **Citability gate** — it is reference material Hyperscale would cite: a report, white paper, survey, academic/analyst essay, government document, or a recurring publisher worth tracking. Do NOT register X/Twitter posts, GitHub repos, or ephemeral news items — news flows in through `feed_sources`/`raw_articles`; the `sources` table is for durable citable references.

If either gate fails, skip silently (note "not hyperscale-relevant" in the completion status and move on).

**Schema** (see vault `01-Projects/Hyperscale/hyperscale-db-quick-reference.md` for the full DB reference): `name` and `url` are both NOT NULL and UNIQUE. Access is `ssh hyperscale "psql -d hyperscale_db ..."` (peer auth, no password).

**URL requirement:** for local files, find the canonical publisher URL (search the publisher's site) — that is what goes in `url`. If no canonical URL exists anywhere, skip registration and tell the user why; never invent a URL to satisfy the constraint.

**Insert pattern** — write the SQL to a temp file and pipe it (avoids quoting bugs), always with conflict protection so re-digesting the same source is a no-op:

```sql
INSERT INTO sources (name, url, source_type, category, notes)
VALUES
('{Publisher} - {Short Title}',
 '{canonical url}',
 '{source_type}', '{category}',
 '{2-3 sentences: what it is, the load-bearing citable stats, local PDF path if any,
   vault digest path (web-analyses/YYYY-MM-DD-....md), and any caution flags}')
ON CONFLICT (url) DO NOTHING;
SELECT id, name FROM sources WHERE url = '{canonical url}';
```

If the SELECT returns a row but the INSERT reported `INSERT 0 0`, the source was already registered — report the existing id rather than re-inserting.

**Field conventions** (match existing rows; coin new values sparingly):

- `source_type`: `white_paper` (reports, surveys, research decks), `article` (essays, journalism, substantive Substack analysis), `website` (recurring publishers tracked as an org).
- `category`: pick the closest existing value — `Datacenter`, `Policy`, `Polling`, `Energy`, `Nuclear`, `Computing`, or `Commentary`. Coin new values sparingly.
- `notes`: this is what a future session sees first. Lead with the citable numbers, include where the digest and any local PDF live, and flag adversarial framings the source contains that house rules say to rebut rather than repeat (e.g., abatements-erode-tax-base).

## 7c. Operator queue (Word in iCloud + 9am launchd)

After all inputs in this run are saved (Section 7 / 7b), run 7c **once**. Queue James-only leftovers onto the standing to-do. That rewrites the iCloud Word copy and bootstraps the 9am launchd reminder if any box is open and the plist is present.

**Skip when any of these hold:**
- Step 0b business-card short-circuit
- Zero items pass the gate below
- This is not the last input in a batch (Section 9: run 7c once after the summary table)

**Step 0c (per-item, not run-level):** omit leftovers from Step 0c inputs; still queue qualifying items from any normal digest in this run. A mixed recipe+SEO paste still runs 7c for the SEO digest leftovers.

**Gate — queue an item only when ALL are true:**
1. James has to do it (a UI, fill from his knowledge, score a live page, export, comment, or ship).
2. This session cannot finish it (not a vault or code edit the agent can apply now).
3. It has a concrete next step plus a vault path and/or a live URL James can open.
4. It is not a Content Idea, No-op, or Partial.

Cap **5** new items per run. Prefer Adoption Hits that pass the gate; Action Items may qualify. Do not dump the Recommendations section into the queue.

**Item shape:**

```markdown
- [ ] {one-line action}
  - Vault: [[{note}]] (`{relative/path.md}`)
  - Live: <https://...>
```

Write those blocks to `/tmp/digest-operator-items.md`. Then run (pass the file as `$1`; do not pipe or heredoc):

```bash
bash "$HOME/.claude/plugins/marketplaces/claude-skills/plugins/digest/skills/digest/scripts/update-operator-queue.sh" /tmp/digest-operator-items.md
```

The script appends (deduped by first-line text against both open and checked boxes) to vault `05-Commitments/open/digest-operator-queue.md`, writes `Digest operator checklist.docx` in iCloud Downloads, and bootstraps `com.jdkey.digest-hits-nudge` if any `- [ ]` remains and the plist exists. A missing `launchd loaded` line means the 9am job was not started. Vault markdown checkboxes are the source of truth. The Word copy is for reading. Checking a Word box does not stop the nudge.

This is a launchd job. Do not create an agent reminder, Graph/Tasks item, or email.

Read the script's `added N` / `open M` lines for the completion status and the inline presentation.
