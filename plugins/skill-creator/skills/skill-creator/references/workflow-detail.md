# Workflow Detail

Full text of the generic workflow steps that `SKILL.md` condenses. Read the section for the phase you are in.

---

## Communicating with the User

Skills attract users across a wide range of technical familiarity — from experienced developers to people opening their terminal for the first time. Pay attention to context cues and adapt your language.

**Default assumptions:**
- "evaluation" and "benchmark" are borderline but OK
- "JSON" and "assertion" need serious cues from the user before using without explanation
- Briefly explain terms when in doubt — a short inline definition costs nothing

Be transparent about what you're doing and why. When spawning subagents, running scripts, or making architectural decisions, explain the reasoning. The user should never wonder "what just happened?"

---

## Phase 1: Capture Intent

Start by understanding the user's intent. The conversation might already contain a workflow to capture (e.g., "turn this into a skill"). If so, extract answers from context first — tools used, steps taken, corrections made, input/output formats observed.

**Intent gate — do not proceed to Phase 2 until you can answer all three questions above.** If the conversation already contains clear answers (e.g., the user described a complete workflow), extract them and confirm. If not, ask. The reason: skills drafted without clear intent get rewritten. Spending 2 minutes on intent saves 20 minutes of iteration.

**Interview and research:**
- Ask about edge cases, input/output formats, example files, success criteria, dependencies
- Check available MCPs — if useful for research (docs, similar skills, best practices), research via subagents if available, otherwise inline
- Wait to write test prompts until intent is solid
- Should we set up test cases? (suggest based on skill type — objectively verifiable outputs benefit from evals; subjective outputs often don't)

### Skill Type Identification

Classify the skill's **type** (what it enforces) and **design pattern** (how it's structured). Both inform testing strategy and file organization.

**Skill types** (determines testing approach):

| Type | Description | Example |
|------|-------------|---------|
| **Discipline** | Rules/requirements to enforce | TDD, code review gates |
| **Technique** | Concrete method with steps | Condition-based waiting |
| **Pattern** | Mental model for problems | Flatten-with-flags |
| **Reference** | API docs, syntax guides | Library documentation |
| **Wrapper** | On-demand library/API expertise | pptx-builder, claude-api |
| **Generator** | Structured output from templates | digest, write-x, seo-brief |

See `references/bulletproofing.md` for the testing approach specific to each type.

### Design Pattern Classification

After capturing intent, classify which design pattern best fits the skill. This determines the file organization template and testing strategy. Most skills are hybrids — pick the dominant pattern.

| Pattern | Core idea | Template in |
|---------|-----------|-------------|
| **Tool Wrapper** | On-demand context for a specific library/API | `references/skill-structure.md` |
| **Generator** | Structured output from a reusable template | `references/skill-structure.md` |
| **Reviewer** | Score/evaluate against a rubric or checklist | Use `references/` for the rubric, SKILL.md for scoring logic |
| **Inversion** | Agent interviews user before acting | Hard-gate questions in SKILL.md before any output |
| **Pipeline** | Strict multi-step workflow with checkpoints | Numbered phases with explicit gates between them |

**Classification heuristics:**
- Does the skill produce a specific document format every time? → **Generator**
- Does it make the agent better at using a specific tool/library? → **Tool Wrapper**
- Does it evaluate or score something against criteria? → **Reviewer**
- Does it need to gather information before it can act? → **Inversion**
- Does it enforce a multi-step sequence where order matters? → **Pipeline**

Present your classification to the user: "This looks like a Generator skill — it produces a structured digest from a template. I'll use the Generator template from skill-structure.md as the starting point." If uncertain, state the top two candidates and ask.

### Destination Triage: why it matters

**Why this matters:** Public repos are visible to anyone — confidential client patterns, proprietary methods, or internal-only conventions don't belong there even by accident. Conversely, defaulting everything to private hides work that's meant to be shared. The destination is a one-way door once you commit and push, so make the decision deliberate.

---

## Phase 1.5: Plan the Skill

After intent is captured, plan the skill before drafting. This prevents missed integration points, forgotten infrastructure steps (marketplace.json), and skills that need rewriting because they didn't account for how they'd be invoked.

**Why this exists:** Skills that wrap external tools (CLI, APIs, VPS commands) or live in marketplace plugins have integration surface that pure prose drafting misses. The infographic skill's marketplace.json was missed because there was no planning step to catch it. Planning also ensures the delivery checklist includes every step from SKILL.md to marketplace registration to reload verification.

The plan does not need implementation units or test scenarios like a code plan — skills are primarily prose. Focus on: what the skill touches, where it lives, what files are needed, and what must happen for it to be fully deployed.

---

## Phase 2: Writing Principles

- Explain the *why* behind instructions — today's LLMs respond better to reasoning than rigid MUSTs
- Use imperative form for instructions
- Keep SKILL.md under 500 lines; defer detail to reference files with clear pointers
- One excellent example beats many mediocre ones
- Skills must not contain malware, exploit code, or misleading content

After drafting, come up with 2-3 realistic test prompts. Share them with the user for review before running.

---

## Phase 3: RED/GREEN — Test

This section is one continuous sequence — don't stop partway through.

### Step 1: Spawn all runs in parallel

For each test case, spawn two subagents in the same turn — one with the skill, one without. Launch everything at once.

**With-skill run:**
```
Execute this task:
- Skill path: <path-to-skill>
- Task: <eval prompt>
- Input files: <eval files if any, or "none">
- Save outputs to: <workspace>/iteration-<N>/eval-<ID>/with_skill/outputs/
```

**Baseline run** (depends on context):
- **New skill**: no skill at all — same prompt, save to `without_skill/outputs/`
- **Improving existing skill**: snapshot the old version first (`cp -r`), point baseline at snapshot, save to `old_skill/outputs/`

Write `eval_metadata.json` for each test case with a descriptive name:
```json
{ "eval_id": 0, "eval_name": "descriptive-name-here", "prompt": "The user's task prompt", "assertions": [] }
```

### Step 2: While runs execute, draft assertions

Don't wait idle. Draft quantitative assertions and explain them to the user. Good assertions are objectively verifiable with descriptive names that read clearly in the benchmark viewer. Subjective skills (writing style, design quality) are better evaluated qualitatively — don't force assertions.

Update `eval_metadata.json` and `evals/evals.json` with assertions.

### Step 3: Capture timing on completion

When each subagent completes, you receive `total_tokens` and `duration_ms` in the notification. Save immediately to `timing.json` in the run directory — this data isn't persisted elsewhere.

```json
{ "total_tokens": 84852, "duration_ms": 23332, "total_duration_seconds": 23.3 }
```

### Step 4: Grade, aggregate, launch viewer

Once all runs complete:

**1. Grade each run** — spawn a grader subagent (or grade inline) using `agents/grader.md`. Save to `grading.json`. The expectations array must use fields `text`, `passed`, and `evidence` (the viewer depends on these exact names). For programmatically checkable assertions, write and run a script.

**2. Aggregate into benchmark:**
Pass the model IDs the subagents *actually ran as* — not the orchestrator's model by default. `--executor-model` is the model used for the Step 1 eval subagents (with-skill / without-skill); if those dispatches set an explicit model override, use that ID; otherwise use the orchestrator model they inherited. `--analyzer-model` is the model used for the Step 4.1 grader subagent, with the same override-vs-inheritance logic. If either is unknown or uncertain, omit that flag (do not guess).
```bash
python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name> \
  --executor-model <model-id-that-ran-eval-subagents> \
  --analyzer-model <model-id-that-ran-grader>
```
Produces `benchmark.json` and `benchmark.md`. If generating manually, see `references/schemas.md` for the schema.

**3. Analyst pass** — read benchmark data and surface hidden patterns. See `agents/analyzer.md` for what to look for: non-discriminating assertions, high-variance evals, time/token tradeoffs.

**4. Launch the viewer:**
```bash
nohup python <skill-creator-path>/eval-viewer/generate_review.py \
  <workspace>/iteration-N \
  --skill-name "my-skill" \
  --benchmark <workspace>/iteration-N/benchmark.json \
  > /dev/null 2>&1 &
VIEWER_PID=$!
```
For iteration 2+, add `--previous-workspace <workspace>/iteration-<N-1>`.

**5. Tell the user** the viewer is open with two tabs — Outputs (click through test cases, leave feedback) and Benchmark (quantitative comparison). When done reviewing, come back.

### Step 5: Read feedback

When the user returns, read `feedback.json`. Empty feedback = the user thought it was fine. Focus improvements on test cases with specific complaints.

```bash
kill $VIEWER_PID 2>/dev/null
```

### Pressure testing by skill type

| Skill Type | Pressure Scenarios |
|------------|--------------------|
| **Discipline** | Combined pressures: time + sunk cost + authority. Document rationalizations verbatim. |
| **Technique** | Application + variation + missing-information scenarios. |
| **Pattern** | Recognition + counter-examples (when NOT to apply). |
| **Reference** | Retrieval + application + gap testing. |
| **Wrapper** | Library correctness: does the agent use correct API calls? Hallucination check: does it invent methods that don't exist? Compare with vs. without wrapper. |
| **Generator** | Template fidelity: does output contain all required sections in the right order? Field constraints: does it respect "one paragraph" or "3-10 bullets"? Automatable via scripts. |

See `references/bulletproofing.md` for the complete methodology.

---

## Phase 4: REFACTOR — Harden

Analyze results and improve the skill. This is the heart of the loop.

**How to think about improvements:**

1. **Generalize from feedback.** Skills get used across many different prompts. Don't overfit to test cases — if a fix is fiddly or overly constrictive, try different metaphors or patterns instead.

2. **Keep the prompt lean.** Read transcripts, not just outputs. If the skill makes the model waste time on unproductive work, remove those sections.

3. **Explain the why.** Try hard to explain reasoning behind instructions. If you find yourself writing ALWAYS or NEVER in all caps, that's a yellow flag — reframe with reasoning so the model understands importance.

4. **Look for repeated work.** If all test runs independently wrote similar helper scripts, bundle that script in `scripts/` and tell the skill to use it.

5. **Identify rationalizations.** For discipline-enforcing skills, document exact rationalizations agents used to skip rules. Add explicit counters. Build a rationalization table. See `references/bulletproofing.md` for closing loopholes.

6. **Read feedback.json** for user complaints and prioritize those.

**The iteration loop:**
1. Apply improvements to the skill
2. Rerun all test cases into `iteration-<N+1>/`, including baselines
3. Launch viewer with `--previous-workspace` pointing at the previous iteration
4. Wait for user review
5. Read feedback, improve, repeat

Keep going until: user is happy, feedback is all empty, or you're not making meaningful progress.

---

## Phase 4b: AUTORESEARCH — Execution and Output

### Execution

1. **Read the target skill completely** — including all referenced files in `references/`
2. **Create working directory:** `autoresearch-[skill-name]/` inside the skill's folder
3. **Copy original** to `[version-name].md` (the working copy) and `SKILL.md.baseline` (the safety net)
4. **Build eval suite** from user's criteria using the format in [eval-guide.md](eval-guide.md)
5. **Generate the live dashboard** using `scripts/generate_dashboard.py` — open it immediately in the browser
6. **Establish baseline** (Experiment 0): run the skill as-is, score all outputs, record in results.tsv
7. **Confirm baseline score with user** — if already 90%+, ask if they still want to continue
8. **Enter the autoresearch loop** — follow the protocol in [autoresearch.md](autoresearch.md)
9. **After each experiment:** update results.tsv, results.json, changelog.md, and learnings.md
10. **When loop ends:** present results summary (baseline → final, experiments run, top changes, remaining failures)

### Output

The skill produces these files in `autoresearch-[skill-name]/`:

```
autoresearch-[skill-name]/
├── [version-name].md        # improved working copy
├── SKILL.md.baseline        # original (untouched)
├── dashboard.html           # live browser dashboard
├── results.json             # dashboard data
├── results.tsv              # experiment log
├── changelog.md             # detailed mutation log
└── learnings.md             # accumulated insights
```

See [autoresearch.md](autoresearch.md) for complete protocol details and [schemas.md](schemas.md) for data format specifications.

---

## Phase 6: Optimize Description — Query and Review Rules

Queries must be realistic — concrete, specific, with file paths, personal context, casual speech, typos. Focus on edge cases. Should-not-trigger queries should be near-misses, not obviously irrelevant.

Present the eval set using the HTML template:
1. Read `assets/eval_review.html`
2. Replace `__EVAL_DATA_PLACEHOLDER__`, `__SKILL_NAME_PLACEHOLDER__`, `__SKILL_DESCRIPTION_PLACEHOLDER__`
3. Write to temp file and open it
4. User edits, toggles, then clicks "Export Eval Set"

`run_loop` splits the eval set into 60% train / 40% test, evaluates the current description (3 runs per query), proposes improvements via extended thinking, and iterates up to 5 times. Selects best by test score to avoid overfitting.

Take `best_description` from output and update SKILL.md frontmatter. Show before/after and report scores. Verify with `scripts/improve_description` if needed.

---

## Advanced: Blind Comparison

For rigorous A/B testing between two skill versions, read `agents/comparator.md` for blind comparison (outputs presented without identifying which version produced them) and `agents/analyzer.md` for deep analysis of why the winner won. This is optional and most users won't need it — the human review loop is usually sufficient.

---

## Platform-Specific Instructions

### Claude Code (full support)

All features work: subagents for parallel eval runs, browser-based viewer, description optimization via `claude -p`, learning loop event emission, blind comparison.

### Claude.ai

- **No subagents**: Run evals inline — read the skill, follow its instructions yourself for each test case, one at a time. Less rigorous but still useful as a sanity check.
- **No baseline runs**: Skip baselines; focus on qualitative feedback.
- **No browser viewer**: Present results directly in conversation. For file outputs (.docx, .xlsx), save to filesystem and tell user where to find them.
- **No benchmarking**: Skip quantitative benchmarks; focus on qualitative review.
- **No description optimization**: Requires `claude -p` CLI, which is Claude Code only.
- **Packaging works**: `package_skill.py` just needs Python and a filesystem.

**Learning loops on Claude.ai:** Claude.ai sessions lack file-writing tools, so event emission won't work there. The skill still functions normally — learning loops just won't accumulate data. Skills deployed to Claude Code or Codex get the full benefit.

### Cowork

- **Subagents work**: Full parallel eval workflow supported. If timeouts are severe, fall back to serial execution.
- **No display**: Use `--static <output_path>` for the viewer to write standalone HTML instead of starting a server. Proffer a link for the user to open.
- **Feedback via download**: "Submit All Reviews" downloads `feedback.json` as a file. Read from the user's download location.
- **Description optimization works**: Uses `claude -p` via subprocess.
- **IMPORTANT**: GENERATE THE EVAL VIEWER BEFORE evaluating outputs yourself. Get results in front of the human ASAP.

---

## The Core Loop

Capture → Plan → Draft → Test → Harden → Instrument → Optimize → Deploy → Learn → Repeat

Every pass through this loop makes the skill more robust. The first iteration catches obvious issues. The second catches subtle rationalizations. By the third, the skill should be solid — but the learning loops keep improving it in production.
