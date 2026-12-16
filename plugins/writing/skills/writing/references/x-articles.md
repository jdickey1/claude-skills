# X Articles (Long-Form)

> **Title + first 4 lines are everything.** The reader sees ONLY the title and opening before the "Show more" fold. If they don't expand, nothing else matters. For hook formulas and testing methodology, see [headlines.md](headlines.md).

## Why Native Articles Beat Link Posts

X's algorithm treats Articles as native content. No link penalty. Higher dwell time (users stay on-platform). Permanent placement on your profile. Full formatting: headers, bold, embedded media.

Dan Koe's X Article hit 150M+ views with 900K followers (historical observation; any explicit Article boost is unverified in open-source code defaults, though native on-platform dwell avoids link-out drop-off).

**Key data:** Non-Premium accounts posting external links get zero median engagement (March 2025 onwards). Native Articles bypass that entirely.

## Algorithm Signals That Matter

X Articles inherit the same open-source code defaults as posts (canonical table in [x-posts.md](x-posts.md#algorithm-reality-open-source-code-defaults-dec-15-2026); `xai-org/x-algorithm@613091db`, where weights multiply predicted probabilities, not counts). The signals that matter most for long-form Articles:

- **Copy-link shares (`20.0`) & mutual-follow replies (`20.0`):** Lead text scoring (`Like = 0.708`). Write specifics concrete enough to forward to a colleague, and engage with replies from mutuals.
- **Quotes (`7.0`) > plain replies (`5.0`):** Falsifiable claims and bolded takeaways insiders quote with their own commentary now outscore plain replies.
- **Discrete click-dwell (`0.385`) & continuous dwell (`0.0075` per sec):** Short 1-2 sentence paragraphs, whitespace, and a genuine curiosity gap keep readers expanding and scrolling.
- **Zero-weight signals (`0.0`) & negative risk:** Bookmarks and profile clicks carry `0.0` direct weight (use them only as quality proxies). Avoid baiting titles or off-niche drift that trigger `not_interested` (`-61.8`, heavier than mute at `-58.8`) across the `2,048`-action reader history window.

**The two highest-leverage structural choices:** Make the analysis specific enough that a reader copies the link to forward it (`20.0`) or quotes a claim with their own take (`7.0`), and end with a single-clause, debatable question that invites replies from mutuals (`20.0`) and peers (`5.0`).

## The Curiosity Gap (Most Important Concept)

The title + first 2-3 sentences must create a gap between what the reader knows and what they need to find out. The reader should feel INCOMPLETE after reading only the title.

### Titles That Work

| Pattern | Example |
|---------|---------|
| Consequence without cause | "Texas Has Two Power Systems Now. One of Them Didn't Exist Two Years Ago." |
| Tension / contradiction | "47 Power Plants Are Going Up Across America. None of Them Connect to the Grid." |
| Absurdity without resolution | "A Single Customer Is Getting a Dedicated 2,200 MW Power Plant. The Neighbors Have Questions." |
| Hidden variable | "Every Texas Datacenter Developer Knows Their Power Plan. Almost None Know This." |

### Titles That Fail

| Pattern | Example | Why It Fails |
|---------|---------|-------------|
| States the conclusion | "Water Will Decide Which Texas Data Centers Actually Get Built" | Reader already has the punchline |
| Generic problem + condescension | "Texas's 6.5 GW Boom Has a Water Problem Nobody's Solving" | "Nobody's" talks down to readers who ARE tracking it |
| Labels the phenomenon | "Off-Grid Datacenters Are Building a Shadow Power System" | Conclusion stated + banned "shadow" metaphor |
| Thesis as title | "Big Tech's Shadow Grid Is Everyone's Problem" | No gap. Just a position statement. |

### Opening Paragraph

The first 2-3 sentences DEEPEN the gap, they don't resolve it. Use a concrete comparison that feels almost unbelievable:

**Good:** "ERCOT has had 55 years to build 80 GW of dispatchable power. In just two years, datacenter developers have built or contracted half that amount."

**Bad:** "The hyperscale industry is quietly building a parallel energy system, and the 150 million Americans who depend on the existing grid are going to pay for it." (This is a thesis statement. It resolves the title instead of deepening curiosity.)

## Structure Rules

### Paragraph Length: 1-3 Sentences MAX

This is the single biggest quality gap in pipeline-generated articles. On mobile X, dense paragraphs are unreadable gray slabs. The best-performing article in the archive has 1-2 sentence paragraphs with bold stat anchors throughout.

**The pipeline enforces this programmatically** by splitting paragraphs >3 sentences after generation. But write short from the start.

### Bold Stat Anchors

Scanners (most readers) grab bold text first. Every article needs 3-5 bold stats or findings as visual anchors:

> **40 GW of private generation capacity is coming regardless.** The only question is whether the regulatory framework is ready when it arrives.

### Section Headers

2-3 headers per article using `##` format. Headers must be:
- Specific and informative ("28 Generators, One Chokehold" not "Background")
- Never condescending ("The Scale Nobody Is Tracking" assumes your expert audience isn't tracking it)
- Named after the insight, not the topic

### Word Count: 500-800 Words

Hard limit. Anything over 800 gets flagged by the programmatic pre-check. The best-performing article in the archive is ~700 words. Tight analysis gets shared. Bloated analysis gets abandoned mid-scroll.

## Closing: Always a Discussion Question

Every article MUST end with a specific, debatable question. This is the #1 reply driver.

**Works (single-clause questions only; avoid two-part `"X, or Y?"` splits):**
- "What single bottleneck will decide whether self-supplied datacenter power becomes permanent in Texas?"
- "Which piece of the Entergy-Meta concentrated-load model actually transfers to ERCOT's deregulated market?"
- "Where's the line between 'water-conscious design' and 'we added a recycling bullet point to the permit application'?"

**Fails:**
- "What do you think?" (generic, nobody feels compelled)
- "If you're navigating water permitting, reach out." (LinkedIn CTA, not X-native, generates zero replies)
- Any statement, no matter how strong, that isn't a question

## What NOT to Do

- **End with "reach out"** or any CTA variant (LinkedIn language, kills reply signal)
- **Use "shadow grid"** (implies interconnection where none exists; use "private generation," "self-supplied power," "behind the meter")
- **Repeat the same theme** within a 7-day window (the pipeline tracks recent article themes and blocks repeats)
- **Write 4+ sentence paragraphs** (the pipeline splits these automatically, but it's better to write short)
- **Use unprovable superlatives** ("most consequential in history," "unprecedented") when concrete comparisons exist
- **Throat-clear** ("Here's the tension," "Consider what's happening," "The deeper question is whether")
- **Hedge** ("nobody disputes," "it remains to be seen," "arguably")
- **Talk down** in headers ("The Scale Nobody Is Tracking," "What Most People Miss")
- **Add a hero/header image** unless it adds genuine information (the best-performing article had NO image)

## Gold Standard: The Revised Feb 15 Article

"Texas Has Two Power Systems Now. One of Them Didn't Exist Two Years Ago."

What it does right:
- Title creates genuine curiosity gap (two power systems? what?)
- Opening deepens with the ERCOT comparison (55 years vs 2 years)
- Bold stat anchors throughout for scanners
- 1-2 sentence paragraphs with whitespace
- Ends with a specific debatable question, not "reach out"
- No hero image (pure text, clean on mobile)
- ~700 words (within target range)
- No "shadow grid," no throat-clearing, no hedging
