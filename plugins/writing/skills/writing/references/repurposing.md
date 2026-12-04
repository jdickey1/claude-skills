# Repurposing Long-Form

Turn one long-form piece (an article, a blog post, a podcast transcript, an interview) into short versions for other platforms. Each version is written for its platform. Cutting the source down until it fits is not repurposing.

Use this when the user hands over a long piece and asks to "repurpose", "spin this out", "turn this into a thread and a LinkedIn post", or "distribute this". For one platform only, go straight to that platform's guide.

## Capture intent

1. **Source.** A file, a URL, or pasted text. Read the whole thing.
2. **Which versions?** Default: newsletter issue, X thread, LinkedIn post, and a republished article. The user may want only some.
3. **Voice.** Run the Pre-Write Context Check in SKILL.md. Load the shop overlay if one is installed. Don't guess the voice.
4. **Anchor line.** If the source is long, ask the user for its strongest line, quote, or number. Every version carries it.

## The versions

Each platform guide owns its own rules. Where a number here differs from the guide, the guide wins.

### Newsletter issue

- **Length:** start at 400-900 words. A news briefing runs as long as its new facts, and no longer ([newsletters.md](newsletters.md)).
- **Shape:** hook (1 paragraph), the main development (2-3 paragraphs), why it matters to this reader (1 paragraph), what to watch (1-2 bullets).
- **Subject line:** if the voice rules score subject lines, write 3 candidates with a reason for each. If not, use the source headline. The subject, headline, and preview name the same fact ([newsletters.md](newsletters.md), [headlines.md](headlines.md)).
- Short prose paragraphs. Don't turn the piece into a wall of bullets.

### X thread

- **Length and structure:** follow Threading Best Practices in [x-posts.md](x-posts.md) (5-7 posts, one point each, under 280 characters). Aim for 240-270 characters per post so a late edit still fits.
- **Hook post:** a claim and what's at stake. No URL in the hook. The link goes in a self-reply ([x-posts.md](x-posts.md), "Decouple Links from Posts").
- **Middle posts:** one idea each. No teaser lines that only promise the next post.
- If the source explains a rule, a statute, a bill, or hearing testimony, use [x-explainer-threads.md](x-explainer-threads.md) instead.

### LinkedIn post

- Follow the Text Post spec in [linkedin.md](linkedin.md): length, short paragraphs, the closing discussion question, hashtags, and the link in the first comment.
- Pick a different angle from the X thread. LinkedIn rewards a slower argument with more context.

### Republished article (Medium or a similar platform)

- **Length:** 800-1,500 words. Keep it shorter than the source when the source runs past 1,500.
- **Shape:** title, subtitle, 3-5 H2 sections, one pull quote, a closing call to action.
- **Angle:** move from news to evergreen. Frame the piece so it still reads well in six months.
- **Headings and links:** use headings that say what the section covers. No keyword quota. Link to the source article, and use the platform's canonical-URL setting when you republish most of the text.
- A shop overlay may own the voice for a named platform such as Medium. Load it first.

### Web or blog post

If the source is a transcript or an interview that isn't on the site yet, the web post becomes the canonical version that the others link to. Use [web-copy.md](web-copy.md), including the answer-first structure.

## Process

1. Read the source in full. Write its thesis in one sentence before you draft anything.
2. Read the voice rules.
3. Pull out the anchor line.
4. Draft in this order: newsletter, X thread, LinkedIn post, republished article. Each one uses the anchor from its own platform's angle.
5. Run the Self-Audit Pass and the Pre-Publish Checklist from SKILL.md on each version. Each version is a separate piece of content and gets its own pass.
6. Deliver each version under its own label, with its word or character count.

## Output template

```
# Versions: [source title]

Source: [file path or URL]
Voice: [voice name, or "neutral"]
Anchor: "[the strongest line]"

## Newsletter issue ([N] words)
Subject line candidates:
1. [candidate]: [reason]
2. [candidate]: [reason]
3. [candidate]: [reason]

[body]

## X thread ([N] posts)
Post 1/[N] ([chars]):
[hook]

Post 2/[N] ([chars]):
[...]

Self-reply: [link]

## LinkedIn post ([N] chars)
[body]

First comment: [link]

## Republished article ([N] words)
Title: [...]
Subtitle: [...]

[body with H2 sections]
```

## Repurposing mistakes

| Mistake | Why it fails |
|---------|--------------|
| The same paragraph in every version | Each platform rewards a different structure. Readers who follow you on two platforms see the copy. |
| Cutting the source until it fits | The result keeps the source's pacing and loses its argument. Rebuild from the anchor. |
| A URL in the X hook | It cuts reach. Put the link in a self-reply. |
| One angle for all versions | The newsletter, thread, post, and article each need their own reason to exist. |

The universal rules (no em dashes, no banned buzzwords, no reframes, no slop patterns) apply to every version. They are in SKILL.md and [ai-slop-patterns.md](ai-slop-patterns.md). Don't restate them here.

## Stop and ask

- The source is under 400 words. It isn't long-form, and extra versions add noise.
- The topic carries legal risk and you can't check the source's claims.
- No voice rules exist and the user hasn't named a tone.
- The source still has placeholders or TKs. Fix the source first.
