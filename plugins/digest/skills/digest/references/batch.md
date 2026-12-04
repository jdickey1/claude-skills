# Digest reference: batch mode (§9)

> Part of the `digest` skill (absorbed from the former private `digest-batch` overlay). Use when five or more URLs or file paths arrive in one message, or the user says "digest these" / "digest batch". Use plain digest for one URL or file. Skip when the job is a live AEO panel or `/seo-aeo`.

`SKILL.md` still owns fetch, analysis, save, and operator-queue for each URL. Batch mode owns triage, depth, CLI lane, and the keep/try/ignore matrix. Do not sequential-full-digest the list.

## Outcome

Every input URL is skip, card, full, or Health keep, with a vault path or a skip reason. No URL is fetched twice. A synthesis matrix maps keeps to DLG, JD Key, Hyperscale, and Spokecast against incumbents. Next consumer is James (what to try) or a later session that applies a keep.

**Done when:** the triage table exists; every assigned URL has a note or skip reason; synthesis exists; digest §7c ran once or was correctly skipped; no paid API was called.

## Authority

Batch mode authorizes vault `web-analyses/` writes (skip/card/full as today) and `02-Areas/Health/` keep-file writes, one operator-queue pass, and handoff prompts for work this CLI cannot uniquely do. Health keep notes do not get analysis sections, project connections, or 7c leftovers. It does not authorize paid search APIs, live engine probes, sending mail, or building a new outreach/AEO tool.

If the URL list is missing, ask for it. That is the only required user input.

## Pipeline

Order is load-bearing. Do not fetch before the table exists. Do not synthesize from original pages.

1. **Collect.** Normalize URLs. Expand `t.co`. Drop tracker query params. Truncated URLs (ellipsis, mid-host) are blockers, not fetches.
2. **Dedupe.** Cards/fulls: skip when `web-analyses/` already has that URL or tweet id. Do not overwrite without asking. Health-candidate URLs: dedupe against `02-Areas/Health/**` source URL and dish/movement slug; if found, update that note and skip a new file.
3. **Triage.** Fill the table. Show it. Then fetch this CLI's rows in the same turn unless a row is obviously wrong.

| # | URL | Type | Topic | Depth | Lane | Already in vault? |
|---|---|---|---|---|---|---|

Type: `x` / `web` / `github` / `youtube`. Topic: `aeo` / `gtm` / `both` / `health` / `other`. `health` → Health keep (recipe, exercise/workout, other body/health). Recipes are not `other`. `other` is not a skip. It is a fall-through to public digest for non-health off-theme URLs.

4. **Digest once** on the assigned lane at the assigned depth. After fetch, if primary content is a keep-file (recipe / exercise / other body), retag to Health keep and stop; do not keep a Full assignment. Follow public digest Step 0c (do not fork it): recipes `02-Areas/Health/recipes/{slug}.md`, exercises `02-Areas/Health/exercises/{slug}.md`, other body `02-Areas/Health/{slug}.md`. Connect those notes to `02-Areas/Health/health.md` with `extends`. No analysis sections, no project connections, no 7c leftovers from those notes. Parent context keeps URL, type, one-line verdict, vault path. Raw content stays in the note.
5. **Synthesize** from those notes only. Read [Incumbents](#incumbents) below before filling the matrix.
6. **Queue once.** Digest §7c for the whole batch (cap 5 James-only leftovers). Content ideas stay in the notes.

Independent fetches on this CLI go out in one response. Serialize only when one URL's result changes another's lane. Narrate the table before the first fetch, a short progress line if the batch is large, and the matrix at close. A step is done only when the file or table row exists.

## Depth

| Depth | When | Output |
|---|---|---|
| Skip | Duplicate, missing/unreadable, or no access | One row: skip + reason |
| Card | On-theme AEO / SEO / GTM short posts and opinion threads | Card template below. No raw dump. No adoption pass |
| Full | On-theme named workflow, sourced measurement, or a repo that might be used | Public digest, including claim provenance. Adoption pass only if digest's three triggers hold |
| Full (fall-through) | Not AEO / SEO / GTM, and not a health keep-file | Public digest runbook. Do not card-ignore as "none" |
| Health keep | Recipe, exercise/workout, or other body/health | Digest Step 0c. `02-Areas/Health/recipes/{slug}.md`, `02-Areas/Health/exercises/{slug}.md`, or `02-Areas/Health/{slug}.md`. No web-analyses, no matrix row |

Skip is a fetch failure, not a topic judgment. A YouTube course thread, a TTS repo, or a morning-paper bot still gets a standard digest. A recipe or workout does not: it is a keep-file.

If the on-theme table is almost all full, re-triage those rows. Fall-through fulls do not count against that mix.

## Lane

Assign by unique capability of the running CLI, not by which model is smarter. Current mapping on this machine:

| Lane | Takes | Does not take |
|---|---|---|
| Grok 4.6 (SuperGrok OAuth, 500k) | All X. Short web. Cards that need search | Vault adoption against 5 project docs. GitHub clones. Re-digesting Claude notes |
| Claude Code | Full AEO/framework pieces. Final keep/try/ignore | Tweet fetches. Repo clones |
| Codex `gpt-6-astra` (weekly window is the real cap) | GitHub repos, code-shaped GTM kits | X threads. Adoption pass. Extra-high effort on listicles |

Astra's real cap here is weekly. Spark's five-hour bar is a different allowance.

This CLI does in-lane rows itself. For other lanes, emit a paste-ready prompt (URLs + depth + "do not refetch work assigned elsewhere"). Do not wrap another vendor as a silent subprocess. If a lane fails (X auth, clone, paywall), record the miss and continue. Do not silently send that URL to a second vendor.

X content uses digest's `note_tweet` / `article.plain_text` path. Native X thread tools count. Syndication `.text` does not.

## Card template

ALWAYS use this structure. One heading, then eight lines, then stop.

```markdown
# Card: {source_label}

**Source**: {url}
**Type**: {x | web | github | youtube}
**Claim class**: documented rule | measured observation | hypothesis | unsupported
**Verdict**: keep | try | ignore
**Project**: {DLG | JD Key | Hyperscale | Spokecast | none}
**Why**: {one sentence}
**Incumbent**: {what this would replace, or none}
**Path**: web-analyses/{filename}
```

Filename follows digest's slug rules. Save under vault `web-analyses/`.

## Synthesis matrix

New Claude session preferred (notes only, no refetch). If this CLI already holds the note paths and the batch is small, synthesize here.

| Source | Keep / try / ignore | DLG | JD Key | Hyperscale | Spokecast | Why (one line) | Incumbent it would replace |

Optional: Codex reads only the **keep** rows and files disagreements. No refetch.

## If it breaks

| Failure | Move |
|---|---|
| This CLI cannot see digest | Point at the live skill path (`SKILL.md` and this file); do not copy them |
| X body clips at 280 | Re-fetch with `note_tweet` / `article.plain_text`. Do not analyze the stub |
| Claude 5-hour window exhausted | Finish cards on Grok. Hold full digests and synthesis |
| Codex weekly window low | Leave GitHub; do not dump repos onto Opus |
| List never arrives | Stop. Setup is not the batch |

## Learning

Append a JSON line to the digest skill directory's `.learnings.jsonl` (with `"mode": "batch"`) when the user corrects a lane or depth, a URL is silently sent to a second vendor, or a keep names no incumbent. No user content or URLs in `context`. Event types follow digest's journal (`user_correction`, `edge_case`).

## Incumbents

Read this when classifying keep / try / ignore, and when a tactic would change a site, playbook, or outreach stack. A keep must name what it would replace or add. If it matches an incumbent, the row is try or ignore unless it closes a documented gap.

### SEO / AEO

- SEO skill v3 (`seo`) plus `reference/claim-register.md` and `reference/aeo.md`
- Google AI optimization guide pinned 2026-07-10. Do not restore FAQ/HowTo rich-result advice, GPTBot-as-citation, or guaranteed schema lifts
- AEO measurement runbook: live Google / ChatGPT / Perplexity panels are operator-Chrome, not this batch. DLG first capture waits on the operator-capture kit (PR #65), not these notes
- GSC CLI + Umami already collect search and traffic. DataForSEO / Keywords Everywhere / Serper are paid; this batch must not call them

### GTM / list building / cold outreach

- JD Key morning lead desk and DC prospecting sheet (Excel + Outlook/LinkedIn drafts)
- Graph mail is drafts only. `backlink-outreach.mjs` is a draft queue, not a sender
- Common Crawl backlink script is a domain-level floor, not a weekly per-URL tool
- Do not recommend buying an SDR, a new CRM, or a second outreach stack

### Projects this batch scores against

| Project | Score as | Do not treat a keep as |
|---|---|---|
| DLG | AEO / site usefulness | Live citation-panel work |
| JD Key | AEO and GTM | Sending outreach or naming clients |
| Hyperscale News | AEO and GTM | Digest §7b registration of X posts or GitHub repos |
| Spokecast | AEO and GTM | Payout, deploy, or launch-gate changes |

Off-theme URLs still run public digest except health keep-files (recipes/exercises/other body → Step 0c Health keep, not this matrix). Do not force a keep/try/ignore against this table.

### Vault paths

- SOP pointer: `01-Projects/Claude/digest-cross-cli-routing.md`
- First-batch runbook: `01-Projects/Claude/digest-cross-cli-routing-plan.md`
- Notes land in `web-analyses/` (skip/card/full only)
- Health keep: `02-Areas/Health/recipes/{slug}.md`, `02-Areas/Health/exercises/{slug}.md`, `02-Areas/Health/{slug}.md`
