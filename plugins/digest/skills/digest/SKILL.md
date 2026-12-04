---
name: digest
description: Use when the user asks to digest, analyze, or save a specific URL or file (article, X post, GitHub repo, YouTube, PDF, doc, image) to Obsidian, or runs /digest. Not for URLs merely mentioned. Business cards export vCards; recipes and workouts go to Health.
version: 1.19.0
effort: high
---

# Digest

Fetch, analyze, and save any web content or local file to Obsidian with actionable recommendations.

## Step 0: Validate Before Proceeding

Confirm the input exists and is complete before classifying or fetching. Discovering a
bad input mid-pipeline produces a confusing partial result rather than a clean early error.

- **Confirm an input was provided.** If the user said "digest this" with no URL or file
  path attached, ask explicitly — don't infer from conversation history, which may reference
  multiple earlier links.
- **Batch mode.** If five or more URLs or file paths are in this message, stop
  sequential full-digest here and follow `references/batch.md` (Section 9). Batch
  mode still uses this skill per URL. Section 7c still runs once at the end of the batch.
- **For file paths: verify the file exists** before classifying input type. Run a quick
  existence check (`ls -la <path>`). A missing file caught here avoids a confusing failure
  buried inside the fetch or analysis step.
- **For URLs: confirm the URL is complete.** A URL that doesn't start with `http://` or
  `https://`, ends mid-domain, or has visible ellipsis (`...`) is likely a copy-paste
  truncation. Ask for the full URL — truncated URLs return generic error pages that get
  analyzed as if they were the intended content.

## Step 0b: Business-card short-circuit

When the input is one or more **images** or a **PDF**, read enough to see what it is
before classifying as a normal digest.

If the **primary content is business cards** and the user did not give a different
task, **stop the digest pipeline**. Follow `references/business-cards.md`: extract every
card, write vCard 3.0 files to iCloud Downloads, ask only for fields you cannot read.
Do not save a `web-analyses/` note. Do not present Summary / Key Claims / Recommendations.

A card incidental in the corner of an article, slide, or screenshot is not this path.

## Step 0c: Health keep-file (recipes, exercises, body)

When the **primary content is a recipe, an exercise or workout, or other health/body keep-file** (what to cook, how to move, stretch, sleep, recover) and the user did not give a different task, **stop the digest pipeline** (same stop as 0b). Fetch enough to retain the method. Write the keep-note. Do not write `web-analyses/`. Do not run Summary / Key Claims / Recommendations, adoption, 7, 7b, or 7c. Present only the keep-note path.

Save a short keep-note:

| Content | Path |
|---|---|
| Recipe or roundup | `02-Areas/Health/recipes/{slug}.md` |
| Exercise or workout | `02-Areas/Health/exercises/{slug}.md` |
| Other body/health | `02-Areas/Health/{slug}.md` |

`{slug}` is descriptive, lowercase, no date (vault 02-Areas naming). Check for an existing note on the same dish or movement and update it instead of duplicating.

Keep-note body: title, source URL, the list or steps James would need to cook or do it again. Skip project connections. Connect to `02-Areas/Health/health.md` with `extends` and a context that names what this note adds to the shelf.

A recipe buried inside an SEO or GTM article is not this path. Use the normal digest.

## 1. Overview

Given any URL or local file path, this skill: classifies the input type, fetches/reads content using the appropriate strategy, performs structured analysis, saves a markdown file to Obsidian, presents a concise summary with top recommendations, and appends James-only leftovers to the standing operator queue (Section 7c).

## 2. Input Classification

Determine the input type to select the right fetch strategy and file naming.

**Local File Paths** match these patterns:
- Absolute paths: `/Users/...`, `/home/...`, `/tmp/...`
- Home-relative paths: `~/...`
- Relative paths: `./...`
- iCloud paths: `/Users/*/Library/Mobile Documents/...`
- Common document extensions: `.pdf`, `.txt`, `.md`, `.docx`, `.doc`, `.csv`, `.json`, `.xml`, `.html`, `.htm`, `.rtf`, `.xlsx`, `.xls`, `.pptx`
- Image files (for visual analysis): `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.svg`
- Audio/video files (for transcription): `.mp3`, `.wav`, `.m4a`, `.mp4`, `.mov`, `.webm`

When the input is a file path (not a URL), classify as **Local File** and skip URL-based fetch strategies entirely.

**X/Twitter URLs** match these patterns:
- `https://x.com/{user}/status/{id}`
- `https://x.com/{user}/status/{id}?s=46`
- `https://twitter.com/{user}/status/{id}`

**GitHub Repo URLs** match these patterns:
- `https://github.com/{owner}/{repo}`
- `https://github.com/{owner}/{repo}.git`
- `https://github.com/{owner}/{repo}/tree/{branch}`

Do NOT match GitHub issue, PR, or file URLs (those use general web fetch):
- `https://github.com/{owner}/{repo}/issues/{id}` → general web
- `https://github.com/{owner}/{repo}/pull/{id}` → general web

**YouTube URLs** match these patterns:
- `https://www.youtube.com/watch?v={id}` (and the form without `www.`)
- `https://youtu.be/{id}`
- `https://www.youtube.com/live/{id}`
- `https://www.youtube.com/shorts/{id}`

YouTube URLs skip the 3-tier web fallback entirely — those tiers return player scaffolding, not content.

**All other URLs** are treated as general web content (articles, blog posts, docs, etc.).

## 3. Fetch Strategy

Read the matching section of `references/fetch.md` before fetching. It holds every command, flag and fallback.

| Input | Order | Rules that bite |
|---|---|---|
| X/Twitter | xurl with `tweet.fields=note_tweet,...` → twitter-cli → dev-browser → ask the user to paste. Syndication API in parallel, metadata only | Name `note_tweet` on every fetch or long posts clip at 280 chars silently (EVAL 11). X Articles need `article.fields=plain_text` (EVAL 12). Probe with a bogus field value before escalating. Never use defuddle, playbooks, WebFetch, ThreadReaderApp or oEmbed on X. Walk threads per Gotchas |
| YouTube | `yt-dlp --skip-download --no-simulate` caption track as `json3`, flattened to `/tmp/digest-yt.txt` | No `.json3` written → §3b audio path. Split long transcripts; a truncated read looks complete |
| GitHub repo | `gh repo view` → shallow clone → README → layout → security scan → background code review (>500 LOC) → clean up with `find -delete` | Issue, PR and file URLs are general web, not repos |
| Other URLs | Tier 1 `npx defuddle parse --md` → Tier 2 `npx playbooks get` → Tier 3 WebFetch | Log why each tier failed. All three fail → tell the user |
| Local files | Read tool (PDF ≤20 pages per call), pandoc or python-docx, openpyxl, python-pptx, VPS `transcribe` for media | Reject unsupported binaries. Warn on >50MB (non-media) or >500MB (media) |

## 3b. Video Content Handling

Video on any URL (X native video, YouTube with captions disabled, embedded players) is downloaded and transcribed. Detection, download, `transcribe` model choice and cleanup are in `references/video.md`. Always clean up `/tmp/digest-audio.wav` and `/tmp/digest-video.mp4`, even on failure. Set `source_type` to include `Video` when a transcript was used.

## 4. Metadata Extraction

Per-type `source_label`, `source_type` and extra fields are in `references/fetch.md` (§4). For web pages fetched by defuddle, pull `title`, `author`, `published`, `domain` from `npx defuddle parse "$URL" --json`; treat empty strings as absent.

## 5. Analysis Instructions

### 5a. Vault Wikilinking

Before writing the analysis, query the Obsidian vault for existing notes that match key concepts in the fetched content. This connects new digests to the knowledge graph automatically.

```bash
# Get a list of all note titles in the vault (excluding web-analyses/ to avoid self-linking)
ssh nonrootadmin "find /home/obsidian/automation-vault -name '*.md' -not -path '*/web-analyses/*' -not -path '*/.trash/*' | sed 's|.*/||;s|\.md$||'" > /tmp/vault-notes.txt
```

**Matching rules:**
- Compare note titles (case-insensitive) against key terms, proper nouns, tools, frameworks, and concepts in the fetched content
- Only link on first mention in each section (Summary, Key Claims, Frameworks) — don't over-link
- Minimum 3-character match to avoid false positives on short words
- Prefer exact matches; skip partial matches that could be ambiguous (e.g., don't link "Arc" if the note is "Arc-Invoice" and the content is about architecture)
- If a concept matches multiple notes, pick the most specific one

**Where to insert wikilinks:**
- Summary paragraph: link key concepts and proper nouns
- Key Claims bullets: link tools, frameworks, and named entities
- Frameworks section: link referenced mental models if they already exist as notes

**Example:** If the vault contains a note called "Model Context Protocol" and the content mentions MCP, write `[[Model Context Protocol|MCP]]` on first mention.

If the vault query fails or returns empty, skip wikilinking silently — it's an enhancement, not a requirement.

### 5b. Claim Provenance (Quantitative and Tactical Claims)

Before Sentiment or Recommendations, inspect **each load-bearing claim** (percentages, citation counts, "X is Y% of Z", ranking lifts, engine-specific tactics). Do not wait for a viral-thread gate. Do not score the whole piece LOW/MEDIUM/HIGH from an all-three-flags count.

**Missing source excludes the number from prioritization.** If a figure has no source URL, you may still describe the author's argument; do not use the number in recommendations or as a planning input.

**Vendor ownership alone does not invalidate a method.** Record that the author owns the measuring tool as a limitation (incentive, closed sample). Still judge the method, sample, and design on their merits.

**Classify each claim as one of:**

| Class | Meaning |
|-------|---------|
| documented rule | First-party engine or platform rule. Scope the tactic to that engine. |
| measured observation | Empirical result with enough provenance to retain (list below). Observational associations do not establish causation; experimental effects remain bounded by the study design and conditions. Neither is a universal production guarantee. |
| hypothesis | Plausible mechanism, untested or under-specified. Directional only. |
| unsupported | No source, unreproducible headline, or design too thin to use. Do not prioritize. |

**A retained empirical claim (measured observation) needs:** source URL; publication date and check date; measurement context; method or study design; and limitations. Also require engine, product, and mode for AI claims; numerator and denominator for rates or proportions; and sample, geography, and language where material and applicable. Mark non-applicable fields as such; they are not missing evidence. If applicable evidence is unknown, say so and drop the number from prioritization (hypothesis or unsupported). Do not invent the missing fields.

**Engine-scope tactics.** A documented Google disclaimer (https://developers.google.com/search/docs/fundamentals/ai-optimization-guide, 2026-07-10) means: do not present that tactic as a Google Search input; scope it to engines it still applies to. If Google classifies it as spam (inauthentic mentions, scaled content abuse), reverse it for every engine. A well-sourced number does not rehabilitate a spam tactic. Warn and scope; never block the digest.

**Effect on output:**
- **Sentiment** may note claim classes in one line when the piece is promotional or vendor-authored. Do not collapse the piece to a single credibility grade from a flag count.
- **Recommendations** must not act on unsupported or unsourced numbers. Adopt a tactic only when it is a documented rule or a measured observation with the provenance list above, scoped to that evidence's engine and conditions.

This section is the public principle. If a private AEO playbook is installed, you may use it as an optional triangulation procedure. Public digest runs stay valid without it.

**Example:** A thread stating "LinkedIn beats YouTube + Wikipedia for AI citations" from a vendor selling an AEO monitoring tool, citing "our data" with no methodology, sample, engine, or denominator. Classify the headline number **unsupported**. Do not prioritize it. Treat other tactics in the same piece as **hypothesis** until a sourced study supplies the provenance list.

### 5c. Structured Analysis

Analyze the fetched content and produce all of the following:

**Summary**: One paragraph digest of the content's main point or argument. Include `[[wikilinks]]` to matching vault notes.

**Key Claims**: Bulleted list of specific assertions, data points, or statements made. Include `[[wikilinks]]` where concepts match existing vault notes.

**Frameworks**: Bulleted list of reusable mental models, patterns, or structured approaches presented in the content. Examples: "3-layer memory stack", "PARA method", "Jobs to Be Done framework". Only include if the content presents a named or clearly structured pattern — skip this section entirely if the content is purely factual/news with no frameworks.

**Open Questions**: Bulleted list of what the content doesn't answer, leaves ambiguous, or raises for further investigation. What would you want to know next? What claims need verification? Skip this section if the content is comprehensive and self-contained.

**Sentiment**: Brief assessment of tone and intent (e.g., promotional, critical, informational, provocative).

**For GitHub Repos, replace Summary/Key Claims/Sentiment with these sections:**

**What It Does**: One paragraph explaining the repo's purpose, target audience, and core functionality.

**Code Evaluation**:
- **Stack**: Languages, frameworks, key dependencies
- **Architecture**: How the code is organized (monorepo, MVC, serverless, etc.)
- **Quality signals**: Tests present? CI/CD? Types? Linting? Documentation quality?
- **Maturity**: Stars, recent commits, release cadence, open issues vs. closed

**Security Assessment** (from the scan in Step 5):
- **Risk level**: `Low` / `Medium` / `High` / `Critical`
- **Findings**: Bulleted list of specific issues found (with file paths)
- **Missing protections**: What security measures are absent that should be present
- If no issues found, say so explicitly — don't invent problems

**Code Review Highlights** (from the background code review in Step 5b):
- **Strengths**: 3-5 specific things the codebase does well (architecture choices, patterns, testing approach)
- **Concerns**: 3-5 specific issues found by the code review, with file paths, confidence ratings, and suggested fixes
- Group findings by severity: Critical > Important > Quality
- Include the total finding count: "Code review found N issues (X critical, Y important, Z quality)"

**Recommendations** (for repos):

- **How We Could Use It**: Specific ways this repo could benefit our projects. Be concrete — name the project, describe the integration, explain the value. Consider whether to use as-is, fork and modify, or just borrow patterns/ideas.

- **Adoption Risks**: What could go wrong — maintenance burden, breaking changes, vendor lock-in, missing features we'd need to build.

- **Action Items**: Concrete next steps if we decide to use it.

- **Project Connections**: Map to relevant projects (same project list as below — only list genuine connections).

**For all other URL types, use the standard analysis sections above, plus:**

**Recommendations**:

- **Content Ideas**: Specific content pieces this could inspire. Include format (X post, podcast episode, newsletter, blog post) and the angle or hook. Be concrete, not generic.

- **Action Items**: Concrete next steps — people to contact, tools to try, strategies to implement, research to do, events to attend.

- **Project Connections**: Map the content to relevant projects. Consider:
  - Winning on Issues (political podcast — conservative politics, policy, elections)
  - JDKey (government affairs consulting — lobbying, policy analysis, regulatory issues)
  - Hyperscale (datacenter/AI infrastructure newsletter — data centers, power, compute, AI policy)
  - DLG / Dickey Law Group (law firm — legal issues, regulatory compliance, business law)
  - Sharper Stories (content/storytelling)
  - Link2s (link management / SaaS tools)
  - PodStyle Video (podcast production, video content)
  - VidPublish (video publishing platform)
  - TRU / Texas Republicans United (Texas conservative politics)

  Only list projects with a genuine connection. Explain how the content maps to each.

  **Structured connections:** When generating Project Connections, prepare structured `connections:` entries for the output template's YAML frontmatter. Choose the connection type based on the relationship:

  | Situation | Type | Example |
  |-----------|------|---------|
  | Content contains a recommendation the project should act on | `action-pending` | "Consider adopting this caching pattern for API responses" |
  | Content directly informs or provides context for a project | `informs` | "Market data relevant to Hyperscale newsletter coverage" |
  | Content is raw material that could be used to produce project output | `source-for` | "Interview quotes usable for Winning on Issues episode" |

  `action-pending` is the default when unsure. Only include connections where the recommendation is specific enough to be actionable — not every project mention warrants a frontmatter connection.

  **Connection rules:**
  - Target must be a specific `.md` file path (e.g., `01-Projects/Hyperscale/Hyperscale News - Project Design.md`), never a directory
  - Context must be a specific, actionable one-sentence explanation (not "Related to this project")
  - No same-directory connections (digest files are all in `web-analyses/`, so never link to other `web-analyses/` files)
  - Consider reverse links: if this digest `informs` a project doc, that project doc could get a `source-for` back to this digest during the next vault interconnection audit (private `obsidian-vault` skill)

### 5d. Vault Adoption Pass (conditional)

Run only when ALL hold: the Frameworks section is non-empty, at least one connection is `action-pending`, and the content carries a transferable workflow, model, technique or rubric. Then read `references/adoption-pass.md` and follow it: at most 5 target docs, a Hit / Partial / No-op verdict per framework, an `## Adoption Recommendations` section between Recommendations and Raw Content, no auto-edits to project docs. Queue James-only Hits in Section 7c.

## Binary Quality Checks

EVAL 1-15 live in `references/quality-checks.md`. Use them when grading digest output. EVAL 11 (X truncation) is the only gate that catches a clipped `note_tweet`.

## Anti-Patterns

| Banned Pattern | Why | Instead Do |
|----------------|-----|-----------|
| Invent security findings without code evidence | False security claims erode trust | Only flag issues found in actual source code |
| Write connections to files outside 01-Projects/ | Violates vault structure conventions for `web-analyses/` digests | Target must be a specific .md in 01-Projects/; Step 0c keep-notes may `extends` `02-Areas/Health/health.md` |
| Recommend adoption without considering maintenance burden | Uncritical adoption leads to tech debt | Always include "Adoption Risks" for repos |
| Use generic connection context ("Related to this project") | Unactionable connections add noise | Context must be a specific, actionable sentence |
| Same-directory connections | Digest files are all in web-analyses/ | Never link to other web-analyses/ files |
| Dismiss X post as "engagement bait" without fetching replies | Thread content lives in replies, not the hook tweet | Always attempt reply fetching before judging content completeness |
| Analyze an X post's `text` field when `note_tweet` exists | Silently drops most of a long-form post while looking healthy | Request `tweet.fields=note_tweet` and analyze `note_tweet.text` |
| Escalate off xurl because a response came back thin | Under-specified requests look identical to missing data; the fallbacks are slower and often fail (keychain, browser launch) | Probe with a bogus field value to get the API's legal field list, then re-request |
| Treat an X Article as unreachable via xurl | `article.fields=plain_text` returns the complete body | Request `tweet.fields=article&article.fields=plain_text` before any fallback |
| Over-wikilink with forced matches | Noisy links reduce signal and clutter the graph | Only link exact or near-exact matches on first mention per section |
| Skip vault query entirely | Misses the compounding value of connecting new content to existing knowledge | Always attempt the vault note query; skip silently only on failure |
| Run the full vault digest on a photo or PDF of business cards | Wrong artifact — user wants contacts, not an analysis note | Short-circuit to vCard export (`references/business-cards.md`) |
| Dump a recipe or workout into `web-analyses/` | Those are keep-files James cooks or does again, not project analysis | Short-circuit to `02-Areas/Health/recipes/`, `exercises/`, or `02-Areas/Health/{slug}.md` (Step 0c) |
| Dump every recommendation into the operator Word list | The list is James's daily to-do, not a digest dump | Queue at most 5 James-only leftovers via Section 7c |
| Prioritize unsourced percentages from vendor threads | Headline numbers without provenance become planning inputs | Classify each claim (documented rule / measured observation / hypothesis / unsupported); exclude unsourced numbers from recommendations |
| Score a whole piece LOW because three flags fired | All-three-flags grades hide mixed claim quality and treat vendor ownership as disqualifying | Judge claims, not the author; vendor-owned methods can still be valid |

## 6. Output Template

Fill the matching template from `references/templates.md`: GitHub repo, local file, or all other URL types. Every template starts with YAML `connections:` frontmatter (5c rules) and ends with Raw Content (README and tree for repos; Visual Description for images; Data Summary replaces Key Claims for CSV/JSON/XML). Pick a concise `{category}` tag (e.g., `ai-policy`, `datacenter`, `legal`, `dev-tools`).

## 7. Save Instructions

Skip when Step 0b or Step 0c — those paths already wrote their artifact.

Save to the vault's `web-analyses/` directory (external content analysis, not PARA-categorized):

```
/home/obsidian/automation-vault/web-analyses/YYYY-MM-DD-{slug}.md
```

**Remote access:** If not running on the VPS, use SSH: `ssh nonrootadmin` with `sudo -u obsidian` for file writes.

**File naming by input type:**

- **Local Files**: `YYYY-MM-DD-file-{filename-slug}.md` (e.g., `2026-03-20-file-q1-infrastructure-report.md`)
- **X/Twitter**: `YYYY-MM-DD-{username}-{tweet_id}.md` (e.g., `2026-02-23-elonmusk-1234567890.md`)
- **GitHub Repos**: `YYYY-MM-DD-gh-{owner}-{repo}.md` (e.g., `2026-02-27-gh-jjenglert1-gtm-engineer-starter-kit.md`)
- **YouTube**: `YYYY-MM-DD-youtube-{channel-slug}-{title-slug}.md` (e.g., `2026-07-31-youtube-rich-rebuilds-lucid-reshell.md`)
- **Web pages**: `YYYY-MM-DD-{domain}-{path-slug}.md` (e.g., `2026-02-23-techcrunch-com-ai-startup-raises.md`)

**Slug rules:**
- Use today's date for `YYYY-MM-DD`
- Lowercase everything
- Replace non-alphanumeric characters with hyphens
- Collapse multiple hyphens into one
- Trim to reasonable length (max ~60 chars for the slug portion)
- Before writing, check if the file already exists. If it does, inform the user and ask whether to overwrite

## 7b. Hyperscale DB Source Registration (conditional)

Skip when Step 0b or Step 0c. After saving, register the source in `hyperscale_db` `sources` only when BOTH gates hold: the topic is substantively data centers / AI infrastructure, AND it is durable citable reference material (never X posts, GitHub repos, or ephemeral news). Insert with `ON CONFLICT (url) DO NOTHING` over `ssh hyperscale`, never invent a URL, and report the returned id. Full gates, SQL and field conventions: `references/hyperscale-and-queue.md`.

## 7c. Operator queue (Word in iCloud + 9am launchd)

Run **once** per run, after all inputs are saved. Queue at most 5 James-only leftovers (he must do it, this session cannot, it has a concrete next step plus a vault path or live URL, and it is not a Content Idea, No-op or Partial). Write the items to `/tmp/digest-operator-items.md` and run `scripts/update-operator-queue.sh` with that file as `$1`. Skip for Step 0b, when nothing qualifies, or mid-batch. This is a launchd job: never an agent reminder, Graph task or email. Gate, item shape, exact command and script behavior: `references/hyperscale-and-queue.md`.

## 8. Presentation

When Step 0c, present only the keep-note path (no recommendations, no hyperscale id).

For normal digests, after saving, present inline:

1. One-line summary of the content.
2. Top 2-3 recommendations (mix of content ideas and action items).
3. Full file path where the analysis was saved.
4. If registered in hyperscale_db: the sources id (or "already registered as id N").
5. If 7c ran: the script's `added` / `open` / `word` lines. If skipped, omit.

Keep the inline presentation brief — the full analysis is in the file.

## Gotchas
- **Local file path ambiguity** — A string like `report.pdf` could be a relative path. If a bare filename is provided without a path prefix (`/`, `~/`, `./`), check the current working directory first, then ask the user to confirm the full path if not found.
- **Large PDFs** — The Read tool has a 20-page-per-call limit for PDFs. For documents over 20 pages, loop through page ranges. For very large PDFs (100+ pages), read the first 40 pages and the last 10 pages, then summarize with a note about partial coverage.
- **DOCX without tooling** — `pandoc` or `python-docx` may not be installed. Check availability before attempting conversion. If neither is available, escalate to the user.
- **xurl is the preferred X fetcher** — `xurl "/2/tweets/${TWEET_ID}?tweet.fields=note_tweet,..."`. It carries its own OAuth credentials, so unlike twitter-cli and dev-browser it needs no browser, cookies, or keychain, and works in tmux, SSH, cron, and headless runs. It handles long-form posts (`note_tweet`) **and X Article bodies** (`article.fields=plain_text`, Step 1b). Fall back to twitter-cli, then dev-browser. npx defuddle, npx playbooks, WebFetch, ThreadReaderApp, and oEmbed all consistently fail on X due to auth walls — never use them. The syndication API (`cdn.syndication.twimg.com`) still works for metadata (likes, dates, article titles) but not full content.
- **Don't abandon xurl on a thin first response** — a title-only article, an empty field, or a short body means the *request* was under-specified far more often than it means the data is absent. Probe with a bogus field value (Step 1c) to get the API's own list of legal fields before dropping to a lower tier. twitter-cli's keychain auth fails by design in tmux/SSH and dev-browser costs a browser launch, so a premature escalation usually trades one working call for several failing ones.
- **X long-form posts truncate at 280 characters with no error** — the real body lives in `note_tweet`, and `xurl read`, the default `/2/tweets` field set, and the syndication API all return the clipped `text` instead. Nothing in the response looks wrong, so the failure survives every content check except EVAL 11. Name `note_tweet` in `tweet.fields` on every X fetch, and treat a short body plus `reply_count: 0` as a prompt to verify rather than a conclusion that the post is thin.
- **Video temp files accumulate** — If transcription fails, /tmp/digest-audio.wav and /tmp/digest-video.mp4 persist on the shared VPS. Always run cleanup even on transcription failure.
- **Vague project connections** — "Related to Hyperscale" will be rejected. Every frontmatter connection needs a specific, actionable context like "500MW expansion data directly relevant to Q1 infrastructure coverage."
- **X threads live in replies — and the xurl walk only reaches back 7 days** — Most X "threads" are a hook tweet with the real content in self-replies, and the syndication API only returns the parent tweet. Check `created_at` before choosing a tool. Within ~7 days, walk the thread with xurl: `xurl "/2/tweets/search/recent?query=conversation_id%3A${TWEET_ID}%20from%3A${USERNAME}&tweet.fields=note_tweet,text&max_results=20"`. URL-encode the space and colons — an unencoded query returns a parse error, not results. Filter to `from:` the author to separate self-replies (the thread body) from the crowd's replies. **Outside the window the endpoint returns `{"meta":{"result_count":0}}` with HTTP 200 — no error, no warning, indistinguishable from a genuinely reply-less post.** Verified: post `2045133175320707513` (2026-04-17) walks to zero while the syndication API reports `conversation_count: 27`. So never read `result_count: 0` on an older post as "no thread" — skip the walk entirely and use twitter-cli, which auto-fetches the full thread in one call, then dev-browser scrolling. `/2/tweets/search/all` would lift the window but returns 403 on this OAuth 2.0 User Context tier; there is no upgrade path.
- **ThreadReaderApp is user-supplied only** — it is on the never-drive list (auth wall), and it survives solely in the Step 5 manual fallback where the *user* pastes an unrolled link. When one arrives that way, verify the returned thread is the right one: it sometimes serves a different thread by the same author, especially for very recent posts.
- **Vault wikilinking false positives** — Short note titles (e.g., "Arc", "DLG") can match unrelated content. Only link when the context clearly matches the note's subject. When in doubt, skip the link. Also watch for notes with similar names (e.g., "Claude" the project vs "Claude" the AI model) — pick the one that matches context.

## 9. Multiple Inputs

If five or more URLs or file paths are in the same message, use batch mode: read `references/batch.md` and follow its pipeline (collect, dedupe, triage table, digest once per URL at the assigned depth and lane, synthesis matrix for DLG / JD Key / Hyperscale / Spokecast, queue once). Do not sequential-full-digest the list.

Otherwise, if multiple URLs or file paths are detected in the current context, process each one sequentially. After all are processed, present a summary table:

| Source | Type | Top Recommendation | File Saved | hyperscale_db |
|--------|------|--------------------|------------|---------------|
| @user1 | X Post | {brief rec} | /path/to/file.md | — |
| techcrunch.com | Article | {brief rec} | /path/to/file.md | id 19 |

Then run Section 7c **once** for the whole batch (not once per URL). One line under the table: `Operator queue: added N (open M). Word: {path}`.

## Escalation Protocol

**STOP and ask the user before proceeding when:**
- A local file path doesn't exist or can't be read (don't guess alternative paths)
- A file type is unsupported or requires missing tooling (e.g., `.docx` without pandoc)
- All fetch tiers fail for a URL (don't silently produce an empty digest)
- Content appears paywalled, login-walled, or restricted — ask if the user has access or wants a different approach
- GitHub repo security scan finds CRITICAL issues (hardcoded secrets, active vulnerabilities)
- Unsure whether a project connection is genuine or forced — when in doubt, ask rather than include a weak connection
- The URL points to content that may be legally sensitive (court filings, sealed documents, DMCA'd content)
- Video transcription fails and the page content alone is insufficient for meaningful analysis
- A business-card field (usually handwriting) cannot be read with high confidence — ask for that field only; write the rest of the batch

**Do NOT escalate (handle autonomously):**
- Reading local files that exist and are in supported formats
- Falling back between fetch tiers (Tier 1 → 2 → 3)
- Classifying input type and selecting fetch/read strategy
- Generating project connections for clearly relevant content
- Dispatching background code review agents for GitHub repos
- Registering a hyperscale-relevant source in hyperscale_db (Section 7b) — the insert is idempotent; the only escalation case is a qualifying local file with no findable canonical URL
- Running Section 7c (append to the standing queue, rewrite Word, bootstrap launchd)
- Business-card photos/PDFs: merge vs split, include handwriting, include socials, staffer vs principal, save location — defaults live in `references/business-cards.md`

## Completion Status

When the digest is complete, report:

```
DIGEST: {source_label}
═══════════════════════════
Input type: {Local File / X Post / GitHub Repo / Article / etc.}
Fetch method: {Read tool / Tier 1 / Tier 2 / Tier 3 / pandoc / etc.}
Content length: {word count of raw content}
Connections: {count} project connections proposed
File saved: {full path}
Code review: {dispatched/completed/skipped/N/A}
Hyperscale DB: {registered id N / already registered id N / skipped — not hyperscale-relevant / skipped — no canonical URL}
Operator queue: {added N, open M / skipped — none qualified / skipped — business-card / skipped — health keep-file / skipped — batch, run once at end}
═══════════════════════════
```

## Verification of Claims

- **Every project connection must cite specific content** from the source that justifies the connection. "Related to Hyperscale" is not evidence — "Article discusses 500MW datacenter expansion in Texas" is.
- **Security findings for GitHub repos must cite file paths and line numbers**, not just categories.
- **"No issues found" in security assessment must state what was checked**, not just the absence of findings.
- **Fetch tier fallback must log why the previous tier failed** (e.g., "Tier 1 returned login wall", not just "fell back to Tier 2").
- **Frontmatter connection targets must be verified to exist** before writing them.
- **Hyperscale DB registration claims must show the psql SELECT output** (id + name) — "registered" without a returned id is unverified.
- **Empirical numbers retained in Recommendations must carry provenance:** source URL, publication/check date, measurement context, method or study design, and limitations. Require engine/product/mode for AI claims, numerator/denominator for rates or proportions, and sample/geography/language where material and applicable. Mark non-applicable fields as such. State any unknown applicable evidence and drop the number from prioritization; never invent it. Vendor ownership is a limitation, not an automatic invalidation.

## Learning

When this skill runs, append observations to `.learnings.jsonl`:

```json
{"timestamp": "ISO-8601", "skill": "digest", "event_type": "edge_case", "context": "Tier 1 fetch failed on paywalled article — fell back to Tier 2 successfully"}
{"timestamp": "ISO-8601", "skill": "digest", "event_type": "user_correction", "context": "User removed project connection to DLG — content wasn't actually relevant to legal work"}
```

Track these patterns:
- Tier fallback ratio (how often does defuddle fail and fall through to playbooks or WebFetch?)
- X fetch-path success rate (how often does xurl suffice vs. needing twitter-cli/dev-browser for an X Article? any EVAL 11 truncation misses caught after the fact?)
- Which project connections get removed by users? (signals forced connections)
- Security assessment accuracy for GitHub repos (did flagged issues matter?)
- Video transcription success rate
- Local file type distribution (which formats are digested most?)
- PDF page count vs. content quality (do large PDFs need full reads or are partial reads sufficient?)
- DOCX/XLSX tooling availability (how often is pandoc/openpyxl missing?)
- Wikilinking hit rate (how many vault notes match per digest? which sections get the most links?)
- Frameworks extraction rate (what % of digests have extractable frameworks vs. skipping the section?)
- Open Questions usefulness (do users act on the open questions or ignore them?)
- Hyperscale DB registration rate (how often do both 7b gates fire? any user corrections on gate judgment — registered when it shouldn't have been, or vice versa?)
- Business-card short-circuit (did a card-only paste still produce a vault digest? any merge/handwriting misses?)
- Operator queue (how often 7c adds items? any user correction that a Content Idea or agent-editable Hit was queued?)
