# Digest reference: vault adoption pass (§5d)

> Part of the `digest` skill. Section, Step, EVAL and Gotchas references point back to `SKILL.md`. Moved sections: §3 and §4 → `references/fetch.md`; §3b → `references/video.md`; §5d → `references/adoption-pass.md`; §6 → `references/templates.md`; §7b and §7c → `references/hyperscale-and-queue.md`; EVALs 1-15 → `references/quality-checks.md`; §9 batch mode → `references/batch.md`.

### 5d. Vault Adoption Pass (conditional)

The digest by itself catalogues *what was learned*. The adoption pass turns that into *what to change in our vault*. It is gated to avoid spending reads on digests that don't carry transferable patterns.

**Trigger conditions — run the pass only when ALL are true:**

1. The digest produced a non-empty **Frameworks** section (i.e., the content named or clearly structured at least one reusable pattern).
2. At least one project connection was generated with type `action-pending` (frameworks that only `inform` or are `source-for` don't propose change to existing systems).
3. The content is not breaking news, single-fact reportage, or pure commentary — it must carry a workflow, mental model, technique, or rubric that could be applied somewhere.

If any condition fails, skip the pass silently. Pure-news digests stay fast.

**What the pass does:**

For each `action-pending` connection target (cap at **5** to bound cost):

1. Read the target doc from the vault.
2. For each Framework in the digest, decide one of three verdicts:
   - **Hit** — the target has a concrete gap this framework fills. Cite the specific section/heading where the change would land and propose a one-sentence file-level edit.
   - **Partial** — the target already addresses the same goal differently, OR has shipped something in the same shape but not identical. Note the overlap and what's still missing.
   - **No-op** — the framework looks adjacent but doesn't actually transfer (e.g., the target's volume/architecture/audience makes the pattern wrong-shaped). Say so explicitly with one sentence of reasoning. No-ops are valuable: they record "we considered this and chose not to."
3. If the target appears in fewer than half of the digest's frameworks, that's normal — not every framework needs to land everywhere.

**What the pass does NOT do:**

- **It does not auto-edit project docs.** The digest is a knowledge artifact + a proposal. The user retains the decision to apply, defer, or reject each recommendation. Hits James must do himself (UI, fill, score, ship) are not applied here. Queue those in Section 7c.
- It does not invent new connection targets. Only the targets already justified in Project Connections are eligible.
- It does not exceed the 5-target cap. If more than 5 `action-pending` connections exist, prioritize by specificity of the framework match and note in the Adoption Recommendations section that some targets were deferred.

**Output:**

Append a new section titled **`## Adoption Recommendations`** to the digest (between Recommendations and Raw Content). Structure:

```markdown
## Adoption Recommendations

> Vault adoption pass — read N target docs against M frameworks. K hits, P partials, Q no-ops.

### {target file name} — `{relative/path/to/target.md}`
- **{Framework name} → Hit.** {One-sentence rationale.} **Edit:** {specific file-level proposal — section to add, heading to modify, etc.}
- **{Framework name} → Partial.** {What overlaps, what's still missing.}
- **{Framework name} → No-op.** {Why it doesn't transfer.}

### {next target file name} — `{path}`
...
```

Always include `No-op` and `Partial` results, not just `Hits`. Hiding them hides the reasoning that prevents over-applying patterns next time.

**Anti-patterns specific to the adoption pass:**

- Don't propose a Hit unless you can cite the target doc's current state. "Could add X" without referencing what's already there is speculation, not adoption analysis.
- Don't read more than 5 target docs per digest, even if more `action-pending` connections exist. If the digest has 8 actionable connections, the adoption pass is the wrong granularity — note the overflow and stop.
- Don't suppress No-ops. A clean No-op is the most valuable output for cross-domain pattern transfer; without it, the pass becomes a yes-machine.
- Don't auto-apply edits to project docs. Record Hits in the digest. Queue James-only leftovers in Section 7c.
