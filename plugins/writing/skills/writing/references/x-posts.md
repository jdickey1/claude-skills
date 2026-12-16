# X/Twitter Posts

> **Headlines are 80% of the work.** For hook formulas, testing methodology, and platform-specific headline optimization, see [headlines.md](headlines.md).

## Algorithm Reality (Open-Source Weights, Dec 15, 2026)

The For You feed uses a Grok-based transformer predicting engagement probabilities per post per user (`xai-org/x-algorithm`, commit `613091db`, checked 2026-12-15). **Weights multiply predicted probabilities, not raw counts.**

| Action | Published Weight | Ratio vs. Like (`0.708`) | What Drives It |
|--------|------------------|--------------------------|----------------|
| Post video (`PostVideoWeight`) | **25.0** | ~35x | Someone re-posting/reacting to your clip (caveat: X has not documented whether this tracks "Post Video" or "React with Video," and `P(post_video)` is likely tiny on most posts) |
| Copy-link share | **20.0** | ~28x | Reference-grade facts or analysis worth forwarding to a colleague |
| Reply between mutual followers | **20.0** (`5.0` + `15.0` boost) | ~28x | Substantive back-and-forth inside your mutual niche circle |
| Quote tweet | **7.0** | ~10x | Falsifiable claims, sharp numbers, or takes insiders want to quote with commentary (now beats plain replies) |
| Plain reply | **5.0** | ~7x | Specific, debatable questions experts feel compelled to answer |
| Share via DM | **5.0** | ~7x | Useful intel worth sending privately |
| Follow author | **4.0** | ~5.6x | Consistent niche expertise that earns a follow from the post |
| General share | **2.118** | ~3x | Broadly shareable takes |
| Repost | **1.0** | ~1.4x | Clean, quotable lines |
| Like | **0.708** | 1x (baseline) | Agreement, useful information |
| Click-dwell / continuous dwell | `0.385` / `0.0075` per sec | — | Short paragraphs, whitespace, hooks that hold attention |
| Bookmarks, profile click, 10s video view (`VqvWeight`), video open | **0.0** | 0x | Zero direct ranking weight (keep bookmarkability only as a proxy for copy-link/dwell) |
| Block author | **-31.2** | -44x | Alienating readers |
| Mute author | **-58.8** | -83x | Repetitive or noisy posting |
| Not interested | **-61.8** | -87x | Off-niche posts, cheap outrage bait, or spammy formatting (now heavier than mute) |
| Report | **-234.0** | -330x | Policy violations, spam |

**Two structural rules from the Dec 15 update:**
- **Doubled reader history (`MaxSeqLengthScoring`: `1,024 -> 2,048`):** The ranker reads twice as many recent user actions. Topical consistency compounds over a longer window, and off-niche posts that trigger `not_interested` (`-61.8`) linger longer.
- **Video-only list gates (no VQV bonus):** `VqvWeight` (10s view) and video opens score `0.0`, while expected watch time adds `0.005`/s. Posts enter X's video-only lists only if **every** media attachment runs longer than 10 seconds (never mix a photo or ≤10s clip into a video post), and X keeps only one copy of a shared video file per feed.

### Time Decay & Cutoff

Posts are dropped from For You at **48 hours** (`MAX_POST_AGE`), and cold-start candidates cap at **2 hours**. The first 30-60 minutes are critical for building early momentum and engaging with mutual replies.

## What the Algorithm Does NOT Use

- **Hashtags**: The For You algorithm literally does not parse them. They only affect Search/Explore (a separate system). Skip them entirely.
- **Post text for ranking**: Text is only checked against user muted keywords, never fed to the ML ranking model.

## Posting Strategy

### 1. Decouple Links from Posts (BIGGEST IMPACT)

Posts with external links get 50-90% reach reduction. The algorithm learns from engagement patterns: link posts get less dwell time and on-platform interaction. Fix:

```
[Main post: strong text, no link]

Self-reply: "Full analysis: [link]"
```

### 2. Fewer, Better Posts (2-3 Per Day Max)

The author diversity scorer applies exponential decay. Post 1 gets full score. Each subsequent post from the same account gets a diminishing multiplier. By Post 5, visibility is heavily penalized. Space 2-3 hours apart minimum.

**Quality over quantity.** Three posts that each trigger replies and reposts beat five posts where the last three get buried.

### 3. Design for Copy-Links, Quotes, and Mutual Replies (Not Likes)

Copy-link shares (`20.0`) and mutual-follow replies (`20.0`) lead text scoring, and quotes (`7.0`) now beat plain replies (`5.0`) while reposts sit at `1.0`. Write claims specific enough to forward to a colleague or quote-tweet with commentary, and end substantive posts with a specific, debatable question experts feel compelled to answer without drifting into cheap outrage that risks `not_interested` (`-61.8`).

- Good: "Is self-supplied datacenter power a permanent feature, or a transitional phase?"
- Bad: "What do you think?" (generic, no one feels compelled)
- Bad: "What's your take?" (LinkedIn-style, feels off-platform on X)

### 4. Use @ Mentions Consistently

Tag companies/organizations mentioned in every post. Creates notification-driven engagement and potential reposts from tagged accounts.

### 5. End with the Strongest Line (NEVER Recycle)

The final line triggers the repost impulse. Don't end with a URL, hashtag string, or "Read more at..."

A strong closer works ONCE. Never reuse a closing line across posts. The audience remembers, and repetition trains the algorithm to predict low engagement (already seen this, low dwell time). Generate a fresh closer every time.

**Closer structures that work:**
- Contrast/paradox: "The industry that tracks every kilowatt can't tell you how many gallons it drinks."
- Three-word punch: "No disclosure. No permits. No recourse."
- Reframe: "The grid isn't slow. It's full."
- Consequence: "The next drought won't ask permission."

### 6. 280 Characters Is the Hard Limit

Posts that fit in the viewport without "Show more" get higher completion rates and dwell time. Write to 280 chars or less. If a detail is interesting but not essential for the hook to land, cut it.

When a post runs long, shorten the notation before you cut a fact. These are X-only; spell everything out again on LinkedIn, the web, and in newsletters.

- Dates as m/d or m/d/yy ("10/12", "1/1/28", "4/9/27"), times as "5pm CT"
- "&" for "and"; "$50k" for "$50,000"; "25MW+" for "25 megawatts or more"
- Keep a figure verbatim inside a quote from the record, and in the citation a close depends on
- Drop articles and helper verbs when the meaning survives ("Request is canceled & @ERCOT_ISO notified")

## Post Template

```
[Opening hook: drama, tension, or provocative claim, NOT background context]

[1-2 sentences: proof, analysis, insider detail]

[Closing line: quotable, repostable, strongest take, ORIGINAL every time]

@relevant_accounts
```

Self-reply:
```
Full analysis in the latest @ProjectHandle briefing:
[link]
```

## What NOT to Do on X

- **Recycle closing lines** across posts (audiences notice, algorithm penalizes)
- **Post 5+ times a day** from one account (exponential decay kills posts 4-5)
- **LinkedIn-style closing questions** ("What's your take?") feel off-platform
- **Engagement bait** without substance triggers not-interested/mute
- **Generic trend observations** ("Datacenters are growing") get zero traction
- **Posting all content at once** guarantees diminishing returns
- **Optimizing for clicks** (takes users off-platform, reduces dwell)
- **List-then-conclude** structure (put the punchline FIRST, data underneath)
- **Context-before-drama** hooks (lead with the human moment, not the background)

## Threading Best Practices

Threads get ~63% higher engagement than single tweets. Use them for the strongest narrative arc from each briefing.

> **Explaining a rule, a legal gap, a bill, or hearing testimony?** Use [x-explainer-threads.md](x-explainer-threads.md) instead. It has four variants. Some deliberately override the length, character, closer, and link-placement rules below.

- **5-7 tweets optimal** (7 is sweet spot)
- Tweet 1: HOOK. Must work as a standalone post. End with thread indicator.
- Each tweet: ONE clear point, under 280 chars, blank lines between beats
- Build a **narrative arc**, not a list of facts. Thesis > evidence > conclusion.
- Second-to-last tweet: most quotable/screenshot-worthy line
- Final tweet: specific debatable question + project mention (link in self-reply)
- Each tweet must create forward momentum (reader needs the next one)

### Soft Transitions Across Tweets

Cold openers ("A 'zero-water' closed-loop facility...") read as discrete posts. **Threading words like "But" or "And" at the start of pivot tweets binds the thread into a continuous argument:**

- Cold opener T5: "A 'zero-water' closed-loop datacenter fed by a coal plant..."
- Soft transition T5: "**But** a 'zero-water' closed-loop datacenter fed by a coal plant..."

Use soft transitions when a tweet pivots from positive cases to a counter-case (T5 in a 6-tweet thread typically does this), or when a tweet extends an argument from the previous one. **One or two soft transitions per thread is the limit.** Every tweet starting with "But" reads as a list of contradictions.

### Hook Signals Continuation

T1's hook tweet ends with the thread emoji 🧵, but the line before it should *also* signal continuation. A period feels terminal; a colon explicitly promises the next tweet:

- Period (terminal): "Two operating Texas datacenters show the spread. 🧵"
- Colon (continuation): "Two operating Texas datacenters show the spread: 🧵"

Small change, real lift on the click-through to T2.

## Format Mixing

Don't post the same structure every day. Mix across days:

| Format | Frequency | Algorithm Signal |
|--------|-----------|-----------------|
| Hot take / bold claim | Daily | P(quote) (7.0), P(reply) (5.0) — guard against P(not_interested) (-61.8) |
| Stat callout / checklist with context | Daily | P(copy_link) (20.0), P(dwell) |
| Thread (5-7 tweets) | 2-3x/week | P(dwell), P(quote), P(follow) (4.0) |
| Expert question | Daily | P(mutual_reply) (20.0), P(reply) (5.0) |
| Standalone native video (>10s, no mixed photo) | When visual/tape earns it | Video-only lists, watch time (0.005/s), P(post_video) (25.0) |

## Timing

- Best windows: 9-11 AM and 2-4 PM in audience timezone
- Post daily for algorithm favorability; space posts 2-3 hours apart (author-diversity decay)
- Engage with first replies within 30-60 minutes, prioritizing mutual followers (20.0 vs 5.0)
- 80/20 split: 80% value, 20% promotional; stay tightly in-lane (`MaxSeqLengthScoring` 2,048 + `not_interested` -61.8)
