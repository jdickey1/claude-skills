# Digest reference: fetch strategy and metadata (§3, §4)

> Part of the `digest` skill. Section, Step, EVAL and Gotchas references point back to `SKILL.md`. Moved sections: §3 and §4 → `references/fetch.md`; §3b → `references/video.md`; §5d → `references/adoption-pass.md`; §6 → `references/templates.md`; §7b and §7c → `references/hyperscale-and-queue.md`; EVALs 1-15 → `references/quality-checks.md`; §9 batch mode → `references/batch.md`.

## 3. Fetch Strategy

### For X/Twitter URLs

X aggressively blocks scrapers, APIs, and headless fetchers. Use xurl first (authenticated API, no browser or keychain dependency), then twitter-cli, then dev-browser.

Extract `username` and `tweet_id` from the URL:

```bash
USERNAME=$(echo "$URL" | grep -oP '(?<=x\.com/|twitter\.com/)[^/]+')
TWEET_ID=$(echo "$URL" | grep -oP '(?<=status/)[0-9]+')
```

**⚠️ The 280-character truncation trap — read this before choosing a fetch method**

X posts longer than 280 characters store their real body in a separate `note_tweet` field. The
short `text` field is silently clipped with **no error, no ellipsis, and no other signal** that
content is missing. All three of these return the clipped version by default:

- `xurl read "$TWEET_ID"`
- any `/2/tweets/...` call that does not name `note_tweet` in `tweet.fields`
- the syndication API (`cdn.syndication.twimg.com`), which returns a bare `note_tweet` **id** with no body

A digest built on the clipped text analyzes the hook and misses the entire argument, while looking
completely healthy — it is not empty, not a login wall, and not a cookie prompt, so EVAL 2 passes on
it. **Always request `note_tweet` explicitly and verify against it (EVAL 11).**

**Step 1: Fetch full content via xurl (PRIMARY)**

`xurl` holds its own OAuth credentials, so it needs no browser session, no cookies, and no keychain
access — which makes it the only path that works reliably in tmux, SSH, cron, and headless contexts.

```bash
# ALWAYS name note_tweet explicitly — this is what unclips long-form posts
xurl "/2/tweets/${TWEET_ID}?tweet.fields=note_tweet,text,created_at,public_metrics,author_id&expansions=author_id&user.fields=username,name"
```

Use `note_tweet.text` as the content when present; fall back to `text` only when `note_tweet` is
absent (a genuinely short post). `public_metrics` supplies likes, reposts, bookmarks, and impressions.

Quoted posts and conversation roots are **not** included — fetch each by id with the same command.
`referenced_tweets[]` lists them by type (`quoted`, `replied_to`), and `conversation_id` identifies
the thread root. Fetching the root is often what makes a quote-reply legible.

**Do NOT use `xurl read "$TWEET_ID"`** as the content fetch. It is a convenience wrapper that omits
`note_tweet` and silently truncates.

**Step 1b: X Articles — xurl returns the full body, but only if you ask for it**

When the post is an X Article, the `data.text` field is just a `t.co` link and `tweet.fields=article`
alone returns **only the title**. That looks like a dead end. It is not. Adding the **`article.fields`**
query parameter expands the article object to include **`plain_text`** — the complete article body:

```bash
xurl "/2/tweets/${TWEET_ID}?tweet.fields=article,note_tweet,text,created_at,public_metrics,author_id,entities&article.fields=title,plain_text,entities,cover_media&expansions=author_id,article.cover_media&user.fields=username,name"
```

Use `article.plain_text` as the content. `article.entities.tweets[]` lists posts embedded in the
article — fetch those ids with `/2/tweets?ids=...` to capture what the article is pointing at
(launch posts, receipts, screenshots). `article.entities.urls[]` lists outbound links.

A title-only response means the request was under-specified, **not** that xurl can't do articles.
Do not escalate to twitter-cli or dev-browser for an X Article before trying `article.fields`.

**Step 1c: When a field seems missing, probe the API before escalating**

The X API enumerates every legal value in its error message. Send a deliberately bogus value and read
the list back — this resolves "does this endpoint expose what I need?" in one call, with no browser,
no cookies, and no guessing:

```bash
xurl "/2/tweets/${TWEET_ID}?tweet.fields=bogus"   # -> lists every valid tweet.field
xurl "/2/tweets/${TWEET_ID}?expansions=bogus"     # -> lists every valid expansion
```

Escalating to a lower tier is only correct once the API has told you the data isn't there. Falling back
to a browser because the first field set came back thin costs minutes and usually returns less.

**If xurl is unavailable or the account is protected**, fall back to Step 2.

**Step 2: Fetch full content via twitter-cli (FALLBACK)**

twitter-cli uses cookie-based auth and TLS fingerprint impersonation. It handles single tweets, threads, X Articles, and search natively, and returns full long-form text without the note_tweet dance.

```bash
# Read a single tweet (includes full text, engagement stats, article content)
twitter tweet "$URL"

# For threads — twitter-cli auto-fetches the full thread
twitter tweet "$URL"
```

twitter-cli outputs structured text with author, content, engagement metrics, and thread replies. If the tweet contains an X Article, the article content is included automatically.

**If twitter-cli fails with `not_authenticated`**, it could not read browser cookies. Its
"SSH session detected" message is a misleading label: it fires whenever `SSH_TTY` is set, which a
tmux session inherits even when `SSH_CONNECTION` is empty and nothing is remote. Confirm the real
cause before chasing the SSH hint:

```bash
security show-keychain-info ~/Library/Keychains/login.keychain-db
```

`User interaction is not allowed` means the Security framework cannot display an authorization
prompt because the process is not attached to a GUI (Aqua) login session. Retrying inside tmux will
never clear it. Fixes, in order of durability: export `TWITTER_AUTH_TOKEN` + `TWITTER_CT0` (the only
option that survives headless and cron), or run `security unlock-keychain` from a Terminal.app window
in the GUI session and retry there. Neither is needed if Step 1 succeeded.

**Step 3: Fetch via dev-browser (FALLBACK)**

Write a script file to `/tmp/fetch-x-digest.js` and run it with `dev-browser run`:

```javascript
// /tmp/fetch-x-digest.js
const p = await browser.getPage("xdigest");
await p.goto("URL_HERE", { waitUntil: "domcontentloaded", timeout: 30000 });
await new Promise(r => setTimeout(r, 5000));
const text = await p.evaluate("document.body.innerText");
console.log(text);
```

```bash
dev-browser run /tmp/fetch-x-digest.js
```

This returns the full rendered page text. It works because dev-browser uses a real browser session that X treats as a normal user.

**Important dev-browser rules:**
- Always use `dev-browser run /path/to/script.js` — never heredocs or inline `-e` flags
- Use `browser.getPage("xdigest")` to get/create a named page
- Use `p.evaluate("document.body.innerText")` for text content
- Allow 5 seconds after navigation for X's JS to render
- On `Executable doesn't exist ... chromium-<N>`, the daemon pins its own Playwright build. Install
  with the daemon's binary — `~/.dev-browser/node_modules/.bin/playwright install chromium`. The
  ambient `npx playwright install chromium` fetches a different build number and does not fix it.

For threads via dev-browser, extend the script to scroll:

```javascript
const p = await browser.getPage("xdigest");
await p.evaluate("window.scrollTo(0, document.body.scrollHeight)");
await new Promise(r => setTimeout(r, 3000));
const text = await p.evaluate("document.body.innerText");
console.log(text);
```

**Step 4: Metadata enrichment via Syndication API (PARALLEL with Steps 1-3)**

Run this in parallel with the primary fetch to get structured metadata:

```bash
curl -s "https://cdn.syndication.twimg.com/tweet-result?id=${TWEET_ID}&token=0"
```

Parse JSON for: `.user.name`, `.user.screen_name`, `.favorite_count`, `.created_at`, `.conversation_count`, `.article` (for X Articles). It also returns the quoted post inline under `.quoted_tweet`, which is a convenient cross-check on Step 1's `referenced_tweets`.

This API is lightweight and usually works. Use it for metadata (likes, date, article title) — **never for content**. Its `.text` is the clipped 280-character field, and on long-form posts `.note_tweet` carries only an id with no body.

**Step 5: Fallback — manual content from user**

If xurl, twitter-cli, and dev-browser all fail, ask the user to paste the content or share a ThreadReader/Typefully unrolled link.

**Do NOT attempt these — they consistently fail on X:**
- `npx defuddle parse` (JSDOM-based, hits the same cookie/auth wall)
- `npx playbooks get` (returns "Something went wrong" or cookie wall)
- `WebFetch` (returns 402 or login prompt)
- `ThreadReaderApp` (requires auth, returns login page)
- `oEmbed API` (returns only the tweet text, not articles or threads)

#### Thread & Article Detection

The syndication API response tells you the content type:
- **X Article**: `article` field present with `title` and `preview_text` — xurl returns the full body via `article.fields=plain_text` (Step 1b); twitter-cli and dev-browser are fallbacks, not the first move
- **Long-form post**: `note_tweet` field present — the visible `text` is clipped; fetch the body per Step 1
- **Thread**: `conversation_count` > 0 — with xurl, walk `conversation_id` via `/2/tweets/search/recent` (exact query and the 7-day-window caveat are in Gotchas, "X threads live in replies"); for posts older than 7 days that walk silently returns nothing, so use twitter-cli, which auto-fetches the full thread in one call; dev-browser requires scrolling to capture self-replies
- **Quote-reply**: `quoted_tweet` present (or `referenced_tweets[].type == "quoted"` via xurl) — fetch the quoted post AND the conversation root; a reply to a question is usually incomprehensible without both
- **Single tweet**: No article field, no note_tweet, low conversation_count — any tool handles this directly

**Assembling thread content:**
- Combine the parent tweet text with all same-author replies in order
- The parent tweet is the intro; replies are the body
- Include the full thread in the Raw Content section
- Analyze the complete thread, not just the hook tweet
- Never dismiss a tweet as "engagement bait" or "missing promised content" without first attempting to fetch replies
- A low `reply_count` means the thread has no body — it does NOT mean the post is short. Check `note_tweet` before concluding a post is thin

### For YouTube URLs

YouTube publishes the caption track as a static file, so a single request returns both the transcript and the metadata — no media download, no whisper CPU.

```bash
yt-dlp --no-update --skip-download --no-simulate \
  --write-subs --write-auto-subs --sub-langs "en.*" --sub-format json3 \
  -o "/tmp/digest-yt.%(ext)s" \
  --print "%(title)s|%(uploader)s|%(upload_date)s|%(duration_string)s|%(webpage_url)s" \
  "$URL"
```

```bash
python3 -c "
import glob,json,sys
f=sorted(glob.glob('/tmp/digest-yt.en*.json3'), key=lambda p: '.en-orig.' not in p)
if not f: sys.exit(1)
d=json.load(open(f[0]))
segs=[''.join(s.get('utf8','') for s in e.get('segs',[])).strip() for e in d.get('events',[])]
print(' '.join(t for t in segs if t))
" > /tmp/digest-yt.txt
rm -f /tmp/digest-yt.en*.json3
```

- `--no-simulate` is required. `--print` on its own implies simulate and silently writes no subtitle file.
- Use `json3`, not `vtt`/`srt`. Auto-captions in VTT use rolling display, so each line repeats two or three times across cues — double the tokens plus a dedupe pass to undo. json3 segments are clean.
- `--sub-langs "en.*"` may write both `.en-orig.json3` (original auto track) and `.en.json3` (machine translation). The flattener prefers `en-orig`; both files are tiny.
- Works from the Mac Mini and the VPS alike. Caption tracks are served from a different endpoint than media formats, so the datacenter-IP gating that degrades video downloads does not reach them — verified against the same video from both hosts, identical output. The VPS additionally warns about a missing JavaScript runtime and SABR-only streaming; those concern format URLs, not captions, and the fetch still succeeds. (They do mean §3b's audio path is the one degraded on the VPS.)
- If a fetch is genuinely gated, the remedy is host-specific: `--cookies-from-browser chrome` on the Mac Mini, or a `--cookies` file exported from a browser elsewhere on the headless VPS, which has no browser profile to read.
- The flattened transcript at `/tmp/digest-yt.txt` becomes the raw content for §5 analysis, treated exactly like article text. Scale marker: a 36-minute talk yields about 7,000 words.
- Long videos overflow a single file read. A 96-minute podcast ran ~99,000 characters, past the read cap — split the transcript and read it in parts rather than analyzing what comes back. A truncated read looks complete and silently drops the back half of the video.

If no `.json3` file is written (captions disabled), fall back to §3b.

### For All Other URLs (3-Tier Fallback)

**Tier 1: npx defuddle parse**

```bash
npx defuddle parse "$URL" --md
```

`defuddle` is the content-extraction engine behind Obsidian Web Clipper — it strips nav/ads/clutter and returns clean markdown, and it also exposes structured metadata (see §4). Use this output if it returns meaningful page content (headings, paragraphs, body text). Reject it if the output is mostly empty, a cookie wall, or a login prompt. On a 403, retry once with `-u "<a normal browser UA>"`.

**Tier 2: npx playbooks get**

```bash
npx playbooks get "$URL"
```

A different JSDOM-based converter. Both defuddle and playbooks skip JavaScript, so a JS-heavy SPA that defeats defuddle usually defeats playbooks too — but on ordinary pages one sometimes succeeds where the other returns thin content, so it's worth the second try before WebFetch.

**Tier 3: WebFetch tool**

Fall back to the WebFetch tool with a prompt asking for the full page content as structured markdown.

If all three tiers fail, report the failure to the user.

### For GitHub Repo URLs

Extract `owner` and `repo` from the URL:

```bash
OWNER=$(echo "$URL" | grep -oP '(?<=github\.com/)[^/]+')
REPO=$(echo "$URL" | grep -oP '(?<=github\.com/[^/]+/)[^/.]+')
```

**Step 1: Repo metadata** — use `gh` CLI (authenticated, no token needed):

```bash
gh repo view "$OWNER/$REPO" --json name,description,owner,primaryLanguage,languages,stargazerCount,forkCount,licenseInfo,latestRelease,createdAt,updatedAt,isArchived,defaultBranchRef
```

**Step 2: Clone to temp dir** (shallow clone for speed):

```bash
TMPDIR=$(mktemp -d /tmp/digest-repo-XXXXXX)
git clone --depth 1 "https://github.com/$OWNER/$REPO.git" "$TMPDIR/$REPO"
```

**Step 3: Read README** — look for `README.md`, `README.rst`, `readme.md`, or similar at the repo root.

**Step 4: Evaluate code structure** — map the project layout:

```bash
# Directory tree (2 levels deep, ignore .git)
find "$TMPDIR/$REPO" -maxdepth 2 -not -path '*/.git/*' | head -80
```

Read key files to understand the project:
- Package manifest (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, etc.)
- Entry points (`src/index.*`, `main.*`, `app.*`)
- Config files (`tsconfig.json`, `.env.example`, `docker-compose.yml`, etc.)
- Any `CLAUDE.md`, `.cursorrules`, or similar AI context files

**Step 5: Security scan** — this is critical. Check for:

| Risk | What to look for |
|------|-----------------|
| Hardcoded secrets | API keys, tokens, passwords in source (not `.example` files) |
| Dependency risks | Known vulnerable packages, unpinned versions, excessive deps |
| Injection vectors | Unsanitized user input in SQL, shell commands, HTML rendering |
| Auth weaknesses | Missing auth on routes, weak token validation, exposed admin endpoints |
| Unsafe patterns | `eval()`, `dangerouslySetInnerHTML`, `shell=True`, `--no-verify`, `chmod 777` |
| Supply chain | Postinstall scripts, obfuscated code, unusual build steps |
| Data exposure | Logging sensitive data, verbose error messages, open CORS |

Read any files that look suspicious. This is not a full audit — it's a quick scan to flag obvious risks before we consider using the code.

**Step 5b: Full code review** — dispatch a background code review agent while you continue with the analysis.

Use the Agent tool to launch a `feature-dev:code-reviewer` subagent with `run_in_background: true`. The agent should:

1. Read all source files in the repo's core directories (src/, lib/, app/, browse/src/, etc.)
2. Review for: security issues (injection, auth bypass, path traversal), architecture quality, error handling, race conditions, resource leaks, type safety, and test coverage quality
3. Evaluate shell scripts (bin/, scripts/) for injection vectors
4. Check CI/CD configs for supply chain risks (unpinned action versions, postinstall hooks)
5. Assess the quality of any LLM prompt files (SKILL.md, system prompts, etc.)
6. Return a structured review with confidence ratings (HIGH/MEDIUM/LOW) per finding, grouped by category, with file paths and line numbers

Pass the cloned repo path (`$TMPDIR/$REPO`) to the agent. This review runs in parallel with your own analysis — incorporate its findings into the Security Assessment and Code Review Highlights sections of the digest before saving.

**If the repo is very small (<500 LOC):** Skip the background agent and do the review inline during Step 5 instead. The agent is for repos with enough code to warrant parallel review.

**Step 6: Clean up**

Clean up the temp directory. Use `find <dir> -delete` rather than `rm -rf` (security hook may block rm -rf on temp dirs).

### For Local Files

Read the file using the strategy appropriate to its type:

**PDFs** — use the Read tool, which natively supports PDF files:

```
Read tool with file_path = "{path}"
```

- For PDFs over 10 pages, read in chunks using the `pages` parameter (e.g., `pages: "1-20"`, then `pages: "21-40"`)
- Maximum 20 pages per Read call — loop through larger documents
- The Read tool renders PDF content as text with page markers

**Text-based files** (`.txt`, `.md`, `.csv`, `.json`, `.xml`, `.html`, `.rtf`) — use the Read tool directly:

```
Read tool with file_path = "{path}"
```

- For large files (>2000 lines), read in sections using `offset` and `limit` parameters
- For CSV files, read the full content — analyze column structure, row count, and data patterns
- For JSON files, read and summarize the structure (keys, nesting, array lengths)

**Word documents** (`.docx`, `.doc`) — convert to text first:

```bash
# If pandoc is available (preferred)
pandoc -f docx -t plain "{path}"

# Fallback: use python-docx
python3 -c "
import docx
doc = docx.Document('{path}')
for para in doc.paragraphs:
    print(para.text)
"
```

If neither tool is available, inform the user that `.docx` extraction requires `pandoc` or `python-docx`.

**Spreadsheets** (`.xlsx`, `.xls`) — extract content:

```bash
# Use python with openpyxl
python3 -c "
import openpyxl
wb = openpyxl.load_workbook('{path}', read_only=True)
for sheet in wb.sheetnames:
    ws = wb[sheet]
    print(f'=== Sheet: {sheet} ===')
    for row in ws.iter_rows(max_row=100, values_only=True):
        print('\t'.join(str(c) if c is not None else '' for c in row))
"
```

**Presentations** (`.pptx`) — extract slide text:

```bash
python3 -c "
from pptx import Presentation
prs = Presentation('{path}')
for i, slide in enumerate(prs.slides, 1):
    print(f'=== Slide {i} ===')
    for shape in slide.shapes:
        if shape.has_text_frame:
            print(shape.text)
"
```

**Images** (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`) — use the Read tool, which supports visual analysis:

```
Read tool with file_path = "{path}"
```

The Read tool renders images visually. Describe the image content, extract any visible text (OCR-style), and analyze the visual information.

**Audio/Video files** (`.mp3`, `.wav`, `.m4a`, `.mp4`, `.mov`, `.webm`) — transcribe using the VPS transcription tool:

```bash
# Copy to VPS if running locally
scp "{path}" nonrootadmin:/tmp/digest-local-media.{ext}

# Transcribe (on VPS)
ssh nonrootadmin "transcribe /tmp/digest-local-media.{ext} base"

# Clean up
ssh nonrootadmin "rm /tmp/digest-local-media.{ext}"
```

If the file is already on the VPS, skip the `scp` step. For files over 60 minutes, use the `tiny` model instead of `base`.

**File validation:**
- Before reading, verify the file exists (the Read tool will return an error if not)
- Check file size where possible — warn the user if a file is unusually large (>50MB for non-media, >500MB for media)
- Never attempt to read binary files that aren't explicitly supported (e.g., `.exe`, `.zip`, `.dmg`)

## 4. Metadata Extraction

After fetching, extract metadata for the output template:

**For X/Twitter URLs:**
- `source_label`: `@{username}` (lowercase)
- `source_type`: `X Post` (or `X Video` if video content was transcribed)

**For YouTube URLs:**
- `source_label`: channel name (the `%(uploader)s` field from the `--print` output)
- `source_type`: `YouTube Video`
- `title`, `published` (from `%(upload_date)s`, `YYYYMMDD`), and `duration` all come from that same `--print` line — no second fetch

**For GitHub Repo URLs:**
- `source_label`: `{owner}/{repo}`
- `source_type`: `GitHub Repo`
- `primary_language`: From repo metadata
- `license`: From repo metadata (flag if missing — could be a risk)

**For Local Files:**
- `source_label`: Filename without extension (e.g., `Q1-Infrastructure-Report`)
- `source_type`: Based on extension and content — `PDF Document`, `Word Document`, `Spreadsheet`, `Text File`, `Markdown`, `Image`, `Audio`, `Video`, `Data File` (CSV/JSON/XML)
- `file_path`: Original path provided by the user
- `file_size`: File size if determinable
- `page_count`: For PDFs, total page count

**For Web URLs:**

If Tier 1 (`defuddle`) succeeded, don't infer metadata by hand — pull the structured fields it already parsed:

```bash
npx defuddle parse "$URL" --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(json.dumps({k:d.get(k) for k in ['title','author','published','domain','description','wordCount']}, indent=2))"
```

Map the fields to the template:
- `source_label`: `title` if present, otherwise `domain`
- `source_type`: Infer from content — `Article`, `Blog Post`, `Documentation`, `News`, `Report`, `Thread`, etc. (defuddle doesn't classify this; you still judge it)
- `domain`: `domain` field (falls back to extracting from the URL)
- `author`: `author` field (empty string means no byline was found — omit the line rather than guessing)
- `published`: `published` field, if present, for the analysis date context

If defuddle didn't run (a lower tier produced the content), fall back to inferring `title`/`author`/`domain` from the page text as before. A single missing field is normal — defuddle returns `""` for anything it can't find; treat empty as absent, not as an error.
