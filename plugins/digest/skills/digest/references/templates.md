# Digest reference: output templates (§6)

> Part of the `digest` skill. Section, Step, EVAL and Gotchas references point back to `SKILL.md`. Moved sections: §3 and §4 → `references/fetch.md`; §3b → `references/video.md`; §5d → `references/adoption-pass.md`; §6 → `references/templates.md`; §7b and §7c → `references/hyperscale-and-queue.md`; EVALs 1-15 → `references/quality-checks.md`; §9 batch mode → `references/batch.md`.

## 6. Output Template

Fill in the appropriate template based on URL type.

**For GitHub Repos:**

````markdown
---
connections:
{for each project mentioned in Project Connections with a specific, actionable recommendation:}
  - target: "{relative path to project's main doc in 01-Projects/}"
    type: {action-pending | informs | source-for}
    context: "{specific, actionable one-sentence explanation of the connection}"
---

# Digest: {owner}/{repo}

**Source**: {url}
**Type**: GitHub Repo
**Language**: {primary_language}
**License**: {license}
**Stars**: {stars} | **Forks**: {forks}
**Analyzed**: {YYYY-MM-DD HH:MM}
**Tags**: #{category}

---

## What It Does
{one paragraph}

## Code Evaluation

### Stack
{languages, frameworks, key dependencies}

### Architecture
{code organization, patterns}

### Quality Signals
{tests, CI, types, linting, docs}

### Maturity
{stars, activity, releases, issues}

## Security Assessment
**Risk Level**: {Low/Medium/High/Critical}

{bulleted findings with file paths, or "No issues found"}

## Code Review Highlights

### Strengths
{3-5 specific things the codebase does well}

### Concerns
{findings grouped by severity with file:line, confidence, and fix suggestions}

## Recommendations

### How We Could Use It
- {specific integration ideas per project}

### Adoption Risks
- {maintenance, breaking changes, missing features}

### Action Items
- {next steps}

### Project Connections
- {mapping to user's projects}

## Adoption Recommendations
{Conditional — see Section 5d. Include only when ALL trigger conditions hold (Frameworks section non-empty AND at least one `action-pending` connection AND content carries a transferable pattern). Skip the section silently otherwise.}

> Vault adoption pass — read N target docs against M frameworks. K hits, P partials, Q no-ops.

### {target file name} — `{relative/path/to/target.md}`
- **{Framework name} → Hit.** {One-sentence rationale citing target's current state.} **Edit:** {specific file-level proposal — section to add, heading to modify, etc.}
- **{Framework name} → Partial.** {What overlaps with what's already there, what's still missing.}
- **{Framework name} → No-op.** {One sentence on why it doesn't transfer.}

---

## README
```
{README content}
```

## Project Structure
```
{directory tree}
```
````

**For Local Files:**

````markdown
---
connections:
{for each project mentioned in Project Connections with a specific, actionable recommendation:}
  - target: "{relative path to project's main doc in 01-Projects/}"
    type: {action-pending | informs | source-for}
    context: "{specific, actionable one-sentence explanation of the connection}"
---

# Digest: {source_label}

**Source**: `{file_path}` (local file)
**Type**: {source_type}
**Size**: {file_size}
{if PDF:**Pages**: {page_count}}
**Analyzed**: {YYYY-MM-DD HH:MM}
**Tags**: #{category}

---

## Summary
{one paragraph — include [[wikilinks]] to matching vault notes}

## Key Claims
- {claims — include [[wikilinks]] where concepts match existing vault notes}

## Frameworks
- {reusable mental models, patterns, or structured approaches — skip section if none}

## Open Questions
- {what the content doesn't answer or raises for investigation — skip section if content is comprehensive}

## Sentiment
{assessment}

## Recommendations

### Content Ideas
- {ideas with angle/hook}

### Action Items
- {next steps}

### Project Connections
- {mapping to user's projects}

## Adoption Recommendations
{Conditional — see Section 5d. Include only when ALL trigger conditions hold (Frameworks section non-empty AND at least one `action-pending` connection AND content carries a transferable pattern). Skip the section silently otherwise.}

> Vault adoption pass — read N target docs against M frameworks. K hits, P partials, Q no-ops.

### {target file name} — `{relative/path/to/target.md}`
- **{Framework name} → Hit.** {One-sentence rationale citing target's current state.} **Edit:** {specific file-level proposal — section to add, heading to modify, etc.}
- **{Framework name} → Partial.** {What overlaps with what's already there, what's still missing.}
- **{Framework name} → No-op.** {One sentence on why it doesn't transfer.}

---

## Raw Content
```
{extracted text from the file}
```
````

For images, replace "Raw Content" with "Visual Description" containing a detailed description of the image content and any extracted text.

For data files (CSV/JSON/XML), replace "Key Claims" with "Data Summary" containing structure overview, key fields/columns, row counts, and notable patterns.

**For all other URL types:**

````markdown
---
connections:
{for each project mentioned in Project Connections with a specific, actionable recommendation:}
  - target: "{relative path to project's main doc in 01-Projects/}"
    type: {action-pending | informs | source-for}
    context: "{specific, actionable one-sentence explanation of the connection}"
---

# Digest: {source_label}

**Source**: {url}
**Type**: {source_type}
**Analyzed**: {YYYY-MM-DD HH:MM}
**Tags**: #{category}

---

## Summary
{one paragraph — include [[wikilinks]] to matching vault notes}

## Key Claims
- {claims — include [[wikilinks]] where concepts match existing vault notes}

## Frameworks
- {reusable mental models, patterns, or structured approaches — skip section if none}

## Open Questions
- {what the content doesn't answer or raises for investigation — skip section if content is comprehensive}

## Sentiment
{assessment}

## Recommendations

### Content Ideas
- {ideas with angle/hook}

### Action Items
- {next steps}

### Project Connections
- {mapping to user's projects}

## Adoption Recommendations
{Conditional — see Section 5d. Include only when ALL trigger conditions hold (Frameworks section non-empty AND at least one `action-pending` connection AND content carries a transferable pattern). Skip the section silently otherwise.}

> Vault adoption pass — read N target docs against M frameworks. K hits, P partials, Q no-ops.

### {target file name} — `{relative/path/to/target.md}`
- **{Framework name} → Hit.** {One-sentence rationale citing target's current state.} **Edit:** {specific file-level proposal — section to add, heading to modify, etc.}
- **{Framework name} → Partial.** {What overlaps with what's already there, what's still missing.}
- **{Framework name} → No-op.** {One sentence on why it doesn't transfer.}

---

## Raw Content
```
{original text from the page/post}
```
````

Choose a concise `{category}` tag based on the content topic (e.g., `ai-policy`, `texas-politics`, `datacenter`, `legal`, `media`, `saas`, `dev-tools`).
