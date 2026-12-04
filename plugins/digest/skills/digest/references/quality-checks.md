# Digest reference: binary quality checks (EVAL 1-15)

> Part of the `digest` skill. Section, Step, EVAL and Gotchas references point back to `SKILL.md`. Moved sections: §3 and §4 → `references/fetch.md`; §3b → `references/video.md`; §5d → `references/adoption-pass.md`; §6 → `references/templates.md`; §7b and §7c → `references/hyperscale-and-queue.md`; EVALs 1-15 → `references/quality-checks.md`; §9 batch mode → `references/batch.md`.

## Binary Quality Checks

When evaluating digest output quality, use these binary checks:

**EVAL 1: Input correctly classified**
Question: Was the input type (Local File, X/Twitter, GitHub Repo, General Web) correctly identified?
Pass: Fetch/read strategy matches input pattern (file paths use Read tool, URLs use fetch tiers)
Fail: Wrong strategy used (e.g., URL fetch for a local file path, or Read tool for a URL)

**EVAL 2: Content successfully fetched**
Question: Did the fetch return meaningful content (not a login wall, cookie prompt, or empty page)?
Pass: Raw content section contains actual page/post text
Fail: Raw content is empty, contains "JavaScript is not available", or is a login prompt

**EVAL 3: Actionable recommendations**
Question: Do all recommendations reference specific projects and describe concrete next steps?
Pass: Every recommendation names a project and explains the integration/action. Skip when Step 0c (keep-note has no recommendations).
Fail: Any recommendation is generic ("could be useful for marketing")

**EVAL 4: Project connections are genuine**
Question: Are all listed project connections actually relevant (not forced)?
Pass: Each connection has a specific, actionable context sentence
Fail: Any connection is vague or the project link is a stretch

**EVAL 5: Code review dispatched for GitHub repos**
Question: For GitHub repos with >500 LOC, was a background code review agent dispatched?
Pass: Agent launched in background, findings incorporated into digest
Fail: No code review for a non-trivial repo, or findings not incorporated

**EVAL 6: Frontmatter connections valid**
Question: Do all YAML frontmatter connections point to real files with valid types?
Pass: All targets are specific .md file paths; all types are action-pending/informs/source-for. Applies to `web-analyses/` digests. Skip Step 0c keep-notes (they use `extends` targeting `02-Areas/Health/health.md`; `extends` is not a legal type on digest frontmatter).
Fail: Any target is a directory, any type is invalid, or any context is generic

**EVAL 7: Thread replies fetched for X/Twitter posts**
Question: For X/Twitter posts, were thread replies attempted before concluding the post is complete?
Pass: xurl, twitter-cli, or dev-browser used as fetch method; thread/article content captured — with xurl, that means the `conversation_id` walk in Gotchas ("X threads live in replies"), not just the parent fetch; for posts older than ~7 days, that walk was skipped in favor of twitter-cli or dev-browser
Fail: Post dismissed as "engagement bait" or "missing promised content" without attempting to fetch replies, OR a `result_count: 0` from `/2/tweets/search/recent` on a post older than 7 days was read as "no thread" rather than an out-of-window miss

**EVAL 8: Vault wikilinking attempted**
Question: Was the vault queried for existing notes and wikilinks inserted where concepts match?
Pass: Vault note list was fetched; wikilinks appear in Summary and/or Key Claims for matching concepts
Fail: No vault query attempted, or wikilinks are missing despite obvious matches (e.g., content mentions "Model Context Protocol" and that note exists)

**EVAL 9: Vault adoption pass when triggered**
Question: When the trigger conditions in Section 5d hold (Frameworks section non-empty AND at least one `action-pending` connection AND content carries a transferable pattern), was the adoption pass performed?
Pass: Adoption Recommendations section appended with Hit/Partial/No-op verdicts for each (framework × target) cell, capped at 5 target docs, including at least one No-op or Partial when applicable
Fail: Pass was skipped despite triggers firing, OR pass ran but only reported Hits (suppressing No-ops), OR pass exceeded the 5-target cap, OR pass auto-edited a project doc instead of recording recommendations in the digest

**EVAL 10: Hyperscale DB registration when triggered**
Question: When both Section 7b gates hold (substantively about data centers/AI infrastructure AND citable reference material), was the source registered in hyperscale_db?
Pass: INSERT with ON CONFLICT (url) DO NOTHING executed via ssh hyperscale; resulting id (new or pre-existing) reported in completion status; notes field carries citable stats + digest path
Fail: Registration skipped despite both gates holding, OR an X post/GitHub repo/ephemeral news item was registered, OR a URL was invented for a local file with no canonical publisher URL, OR a duplicate row was created

**EVAL 11: X long-form content not silently truncated**
Question: For X/Twitter posts, was `note_tweet` requested, and does the captured Raw Content match its full length?
Pass: The fetch named `note_tweet` in `tweet.fields` (or used twitter-cli/dev-browser, which return full text); when `note_tweet` exists, Raw Content contains its complete body
Fail: Raw Content ends mid-sentence around 280 characters, OR the fetch relied on `xurl read` / default `tweet.fields` / syndication `.text`, OR `note_tweet` was present in the response but the shorter `text` was analyzed
Note: EVAL 2 cannot catch this — truncated content is not empty and not a login wall, so it passes every other content check while missing most of the argument. This is the only gate that detects it.

**EVAL 12: X Article body captured before escalating**
Question: For X Articles, was `article.fields=plain_text` requested via xurl before falling back to twitter-cli or dev-browser?
Pass: Raw Content contains the full `article.plain_text` body; any escalation to a lower tier happened only after the API itself showed the field was unavailable
Fail: Digest analyzed only the article title/`preview_text`, OR the run escalated to twitter-cli/dev-browser on a title-only response without trying `article.fields`

**EVAL 13: Business-card images/PDFs export vCards, not a vault digest**
Question: When the only input was an image or PDF whose primary content is business cards, were vCards written to iCloud Downloads and the vault digest skipped?
Pass: One vCard per person (same person merged), files under `business-cards-YYYY-MM-DD/` in iCloud Downloads, no `web-analyses/` file, asked only for unreadable fields
Fail: A vault digest was written for a card stack, OR the run waited for the user to ask for vCards, OR cards were skipped because the user did not say "export"

**EVAL 14: Operator leftovers landed on the standing queue**
Question: After the run, were James-only Hits/Action Items (cap 5) passed to `update-operator-queue.sh`, and were Content Ideas / No-ops / Partials / agent-editable vault Hits left out?
Pass: Script ran with only qualifying items, or skipped because none qualified / business-card short-circuit / health keep-file / mid-batch; completion status reports added/open; no agent scheduler was used
Fail: Recommendations dumped wholesale, OR qualifying James leftovers were only mentioned in chat, OR an agent/Graph/email reminder was created instead of launchd, OR 7c ran per-URL in a batch instead of once

**EVAL 15: Recipes and exercises land in Health, not web-analyses**
Question: When the primary content was a recipe, exercise, or other health/body keep-file, was a short keep-note written under `02-Areas/Health/` and the `web-analyses/` digest skipped?
Pass: Keep-note at recipes/, exercises/, or Health root; source URL present; no Key Claims / project connections / operator-queue leftovers from that input
Fail: A `web-analyses/` analysis note was written for a recipe roundup or workout, OR the run asked whether to save it
