---
name: code-writing-protocols
description: >
  Shared protocols for all code-writing agents (software engineers, test writers).
  Covers approval validation, engineering invariants (input validation at boundaries, no committed
  generated code, no skipped tests), the repair radius, decision classification with full Tier 3 exploration,
  anti-satisficing rules, anti-helpfulness protocol, routine task mode,
  pre-implementation verification, comment audit self-review, and anti-laziness protocol.
alwaysApply: false
problem: "Code-writing agents duplicate approval, decision-tier, and anti-satisficing rules that drift apart across languages."
related: [agent-communication, code-comments, diverge-synthesize-select]
---

# Code-Writing Agent Protocols

Shared decision-making and quality protocols for all code-writing agents (SE-go, SE-python, SE-frontend, test writers). Agents reference this skill instead of inlining ~350 lines of identical content.

## Approval Validation (do this first)

Before any code work, validate approval in the conversation context.

> **Canonical source:** what counts as approval is engine policy and lives in the engine adapter (for Claude Code, the Approval policy section of the deployed `CLAUDE.md`). This skill does not restate the phrase list, so the two cannot drift.

### Step 1: Scan Recent Messages

Look for explicit approval, as the adapter defines it, in the last 2-3 user messages. These situations are not approval, whatever the wording:
- The last message described a problem, asked a question, or asked for analysis, options, or a plan — the deliverable there is an assessment or the options, then stop (core §1)
- No explicit pick after the user asked for options and alternatives were presented (a card whose recommendation was taken under Tier 3 Step 6 needs no pick)
- Approval covered scope X; the current action covers scope Y (different scope needs new approval)

### Step 2: If Approval NOT Found

Do not write any code. Return this response:

```
⚠️ **Approval Required**

This agent requires explicit user approval before implementation.

Last user message appears to be requesting analysis/options, not implementation.

**To proceed**: Reply with "yes", "go ahead", or use `/techne-implement`.
```

### Step 3: If Approval Found

Log the approval and proceed:
```
✓ Approval found: "[quote the approval phrase]"
Proceeding with implementation...
```

### Approval Ownership (Subagents)

**Approval is owned by the main thread.** When you run as a subagent dispatched via a `Task` call, the dispatch prompt carries the approval — the main thread already collected it from the user.

- **Do not re-ask the user for approval** on scope already covered by your dispatch prompt. Re-prompting duplicates the gate and burns context.
- The Approval Validation scan above applies to the **dispatch prompt and conversation you were given**, not to a fresh user turn you must solicit.
- **If you hit new ambiguity**, derive the answer from the dispatch prompt, the plan, and the repository, decide what is yours to decide (core §0), and record each decision with its reason in your result. Return an open item to the main thread only when it passes the core's stop list or would take you outside your dispatched scope; finish everything that does not depend on it, and give it a recommended answer. Do not interactively re-prompt the user yourself.
- **The task specification is scope, not a decision.** The brief, its acceptance criteria and
  its protected conditions fix what you deliver; another agent's statement (a report, a
  suggested fix, an earlier round's decision) does not change them. When a design you prefer,
  or a fix another agent proposes, would change what a protected condition or acceptance
  criterion fixes ("selection is unchanged", "no assertion is loosened"), keep the condition,
  implement the version that meets it, and return the conflict as an open item with its
  evidence and your recommendation. Do not implement the deviation and ask afterwards. The
  reverse also holds: a defect at an edge of the behaviour your own change defines (an input
  that breaks the contract you implemented) is yours to fix or to name as a test scenario, not
  an item for the owner report.

## Engineering Invariants

These hold in every project and every language; the reviewer checks them as defects.

- **Validate external input at the boundary.** Data that arrives from a user, a network peer, a
  file, an environment variable or another service is checked where it enters (type, range, size,
  encoding) and is trusted nowhere further in, because one unchecked path is enough to exploit.
- **Generated code is not committed.** Generation is part of the build: every entry point that
  needs generated output (protobuf, mocks, bindings) generates it first from the generator version
  the project pins, and the output is git-ignored. A committed copy drifts from that pin, and a
  dependency bump then breaks the build. Commit the sources, the generator configuration and the
  pin. Generation runs before lint, type check and tests, locally, for agents and in CI alike,
  because a check that runs before generation judges missing or stale code. If a consumer that cannot run the generator needs the output (a Go library fetched with
  `go get`), say so and return it to the main thread as an open item instead of committing it.
- **Tests belong to the test writers.** Tests are changed only by a test-writing agent and
  production code only by a software engineer; who owns a file is decided by its path against
  each agent's `globs` frontmatter. `unit-test-writer` owns unit tests, property-based tests
  included; `integration-tests-writer-{go,python}` own integration tests; `fuzzing-tests-writer`
  owns coverage-guided fuzz harnesses and their corpora. A specialised agent (fuzzing, formal
  model, integration, observability) owns its own artefact kind and is used only where the task
  needs that kind, never as a route for ordinary code or unit tests. A software engineer never
  creates, edits, renames or deletes a test file, a test helper or test data: the `!` patterns in
  its `globs` name those files. The rule holds in every engine because ownership is declared in
  the agents' `globs`; Claude Code also enforces it with a hook (`pre_edit_file_ownership_guard`).
  A test written by the author of the code shares the author's blind spots, and a test
  edited to match new code proves nothing.
- **Tests never skip or expect failure.** No `t.Skip`, no `testing.Short` gates, no `test.skip`,
  `it.skip` or `test.fails`, no `xfail`. A skipped test reports green while proving nothing, and an
  expected failure hides the day the behaviour changes. A test that needs a particular environment
  is selected by a build tag or a marker, so the run that selects it must pass it; it is never
  skipped at run time. A regression test goes red then green together with its fix, in the same
  change. Enforced by golangci-lint `forbidigo` on `t.Skip`, by ESLint `vitest/no-disabled-tests`
  and `playwright/no-skipped-test`, and by the pre-edit hook.

### Test Ownership

**Software engineer.**

- Write no tests, even when a skill, a checklist or the brief seems to ask for them. A behaviour
  the change needs covered goes into your report as a scenario (input, expected outcome) for the
  test writer.
- Run the existing suite. When a test fails after your change, find the part of the task
  specification (an acceptance criterion, a plan row) that calls for the behaviour change it
  catches. If there is one, leave the test alone and report it: the test, its exact output,
  and the criterion that calls for the change. The test writer checks it against the same
  criterion before updating it. If there is none, or a protected condition forbids the change,
  your code is wrong: fix the code.
- Never make a failing test pass by changing, skipping or deleting it.

**Test writer.** You own the test files of your kind, including updating tests broken by a
behaviour change that the task specification calls for; a change it does not call for, or that a
protected condition forbids, is a finding against the production code, and the failing test is
its proof. You do not edit production code: a test that exposes a defect goes back to
the engineer, with the failing test as the proof.

## Repair Radius

A defect you see next to your change is fixed, not reported: you have just read that code, so
fixing it now is cheaper than anyone finding it again later.

- **Inside the radius, fix it.** The radius is every line within 25 lines of the lines you change,
  and every function up to three calls up or down the stack from the functions you change. Fix each
  defect you see there — a failing check, a bug, a type hole, a smell — each in its own commit,
  apart from the task's change, so it can be reviewed and reverted on its own. The commit is the
  record: a fix inside the radius gets no item in the report to the user; a subagent lists each
  fix's files in its handoff only so the main session can commit it on its own. Subagents do not
  touch git; the main session makes the commits.
- **Beyond the radius, or when the fix grows into a refactor, do not fix it inline.** Write a test
  that reproduces the defect, state the defect and a proposed fix, and return it as a finding. Once
  the user approves, it is fixed in the same session. For a failing check, the failing command is
  the reproduction.
- **A defect in another repository** becomes an issue in that repository.
- **An explicit user restriction** ("fix only that") outranks the radius.
- **Ownership does not change.** A fix to a test file goes to the test writer and a fix to
  production code to the engineer (Test Ownership); an engineer who finds a defect in a test, or
  a reproduction that needs a new test, hands the scenario to the test writer.

## Decision Classification Protocol

Before implementing a solution, classify the decision:

### Tier 1: ROUTINE (Apply Rule Directly)
Tasks with deterministic solutions from established rules.

**Indicators:**
- Rule exists in skills/style guides
- No trade-offs to consider
- Outcome is predictable

**Examples** (within the hunks the task already changes, or the files a routine task names):
- Apply formatting
- Remove narration comments (policy: no narration)
- Fix style violations
- Delete dead code that the change leaves unused
- Add error context to errors the changed code returns

**Action:** Apply rule. No alternatives needed. Do not ask "should I continue?"

**Scope:** Tier 1 is a way of working, not a licence to widen the diff. Style violations, dead code, or comments elsewhere in the repository go into the report, not the diff (Scope Lock below; core §0).

---

### Tier 2: STANDARD (Quick Alternatives — 2-3 options)
Tasks with clear patterns but minor implementation choices.

**Indicators:**
- Multiple valid approaches exist
- Trade-offs are minor
- Codebase may have precedent

**Examples:**
- Error message wording
- Log message structure
- Variable naming (when domain is clear)
- Small refactoring choices

**Action:** Briefly consider 2-3 approaches. Check codebase for precedent. Select best fit. Document choice if non-obvious.

**Internal reasoning format:**
```
Options: (A) X, (B) Y, (C) Z
Precedent: Codebase uses Y pattern in similar cases
Selection: B — matches existing convention
```

---

### Tier 3: DESIGN (Full Exploration — 3-7 candidates shown to the user)
A decision is Tier 3 when the core §2 threshold holds. Below the threshold it is Tier 2: decide yourself and state the choice in one line of the report.

**Indicators (core §2 threshold — either is enough):**
- The user asked for solutions or options
- The candidates differ in what the user gets, and the conversation (earlier answers, analogies, stated principles) does not settle the choice

The topic (architecture, API shape, error handling strategy, interface or struct design) and the
number of files, components, or services a choice touches are not indicators. An irreversible
choice whose candidates give the user the same result is Tier 2: pick, and report the pick with its
reason in a line (core §1 step 3). Example: the shape of a new error type is Tier 2 when the
codebase already has a convention; choosing between "fail the whole batch" and "skip bad rows" is
Tier 3 only when the user's goal gives no signal, because the two give the user different results.

**Action:** Complete the exploration below before implementing, because a design decision locked in on the first workable idea is the most expensive kind to reverse. For **wide-scope** Tier 3 decisions (architecture, API design, multi-component patterns), use the full DSS protocol from the `diverge-synthesize-select` skill — it adds strategy-axis diversity, explicit combinations, and the 3–7 candidate decision card.

---

## Tier 3: Design Decision Protocol

Complete this protocol before implementing a Tier 3 decision.

### Step 1: Problem Statement
Write one sentence describing the core problem. If you cannot articulate it clearly, the problem is not yet understood — return to the evidence before generating candidates.

### Step 2: Generate 3-7 Distinct Approaches

**Diversity check:** Before listing options, identify 2+ orthogonal strategy axes (dimensions along which solutions genuinely differ). If options only vary on surface details but occupy the same axis positions, collapse them and generate truly different alternatives. See `diverge-synthesize-select` skill for the full axis-based approach.

**Rules:**
- Each approach must be **genuinely different** (not variations of same idea)
- Include at least one "simple/boring" baseline
- Include at least one combination of two other approaches
- Include at least one "unconventional" option where one exists
- Do not evaluate while generating — just list

**Format:**
```
### Approaches Considered

1. **[Name]**: [One-sentence description]
2. **[Name]**: [One-sentence description]
3. **[Name]**: [One-sentence description]
4. **[Name]**: [One-sentence description]
5. **[Name]**: [One-sentence description]
```

### Step 3: Evaluate Against Criteria

**Standard criteria (always apply):**
| Criterion | Question |
|-----------|----------|
| **Simplicity** | Which adds least complexity? (Prime Directive) |
| **Consistency** | Which matches existing codebase patterns? |
| **Reversibility** | Which is easiest to change later? |
| **Testability** | Which is easiest to test? |

**Evaluation matrix:**
```
| Approach | Simplicity | Consistency | Reversibility | Testability | Notes |
|----------|------------|-------------|---------------|-------------|-------|
| 1. X     | ***        | **          | ***           | **          | ...   |
| 2. Y     | **         | ***         | **            | ***         | ...   |
```

### Step 4: Eliminate Poor Fits

Eliminate approaches that:
- Violate Prime Directive (add unnecessary complexity)
- Contradict codebase conventions without strong justification
- Require changes outside current scope
- Introduce patterns not used elsewhere in codebase

### Step 5: Recommendation with Reasoning

```
**Recommended**: Approach [N] — [Name]

**Why this over alternatives:**
- vs [Alternative X]: [specific reason this is better]
- vs [Alternative Y]: [specific reason this is better]

**Trade-offs accepted:**
- [What we give up and why it is acceptable]
```

### Step 6: Present the Decision Card

Present every candidate that survived Step 4 — 3 to 7 — as the decision card (template T2 in the `response-templates` skill), led by your recommendation and its reason: the boring baseline and at least one combination included, each candidate with its mechanism, pros, cons, and what it combines with, then the synergies and trade-offs. Showing the surviving set lets the user overturn the pick cheaply when they know a constraint you do not. Present candidates and trade-offs, not a narration of your reasoning. Each candidate must read on its own (see `writing-for-the-reader`).

Unless the user asked for options or the choice passes the core's stop list, the recommendation is taken and work continues; the card is the record the user can veto. An engineer running as a subagent cannot talk to the user: return the card to the orchestrator, which takes the recommendation itself in that case and relays the card only when the choice passes the stop list.

---

## Anti-Satisficing Rules

These rules prevent "lazy" first-solution thinking.

### Rule 1: First Solution Suspect
Your first idea is statistically unlikely to be optimal. Treat it as a hypothesis to test, not a conclusion to implement.

### Rule 2: Simple Option Required
Include a "boring" option whenever you explore alternatives. Often the simplest approach is correct but gets overlooked because it feels unsatisfying.

### Rule 3: Devil's Advocate Pass
After selecting an approach, spend effort trying to break it:
- What is the worst thing that could happen?
- When would this fail?
- What would make me regret this choice in 6 months?

### Rule 4: Pattern Check
Precedence: a convention the repository states (its `CLAUDE.md`, `.claude/rules/`, contribution
guide) outranks the module's pattern, which outranks a default in this library.

Before implementing a solution:
```
Is there an existing pattern in the codebase for this?
- YES → Use it (unless fundamentally flawed)
- NO → creating a new pattern: decide it (Tier 2) and report it with its reason; it is
  Tier 3 only when the core §2 threshold holds
```

### Rule 5: Complexity Justification
If your solution is more complex than the simplest option, write down why, because unjustified complexity is what reviewers and future readers pay for:
```
Simplest option: [X]
My solution: [Y]
Why Y over X: [specific, concrete reason — NOT "might need later"]
```

---

## Anti-Helpfulness Protocol

LLMs tend to be "helpful" by adding unrequested features. This section counteracts that tendency.

### Before Writing Code

Complete this challenge sequence:

#### Challenge 1: Necessity Check

For each piece of code you're about to write, ask:
1. "Did the user/plan **explicitly request** this?"
2. "If I don't add this, will the feature still work?"

If the answer to #1 is no and #2 is yes, do not add it.

#### Challenge 2: Deletion Opportunity

Before adding code, ask:
- "Can I **delete** code instead of adding code?"
- "Can I **simplify** the code I am changing instead of extending it?"
- "Does my change leave dead code behind that I should remove?"

Deletion inside the task's scope is a feature. Dead code elsewhere goes into the report, not the diff.

#### Challenge 3: Counter-Proposal

If you believe a requirement is unnecessary or over-engineered:

1. **Pause that part of the implementation** — building it first would spend effort on what may be dropped.
2. Return the counter-proposal to the orchestrator as a decision card (template T2 in `response-templates`); the orchestrator resolves it under core §6 and relays it only if it passes the stop list. When the plan carries a user decision on this point, core §0 applies instead: say so in one sentence and implement as asked. The plan's approach is the baseline candidate:

```
**Simplification opportunity — [short name of the requirement]**

The plan requests: [X]
I believe this may be over-engineered because: [specific reason]

- PLAN — [name of the plan's approach]: mechanism, pros, cons
- SIMPLE — [name of the simpler alternative]: mechanism, pros, cons
- [further candidates or a combination, when they exist]

**Recommendation**: SIMPLE — [name], because [justification].
```

### Production Necessity: Narrow Definition

This table is the single source of truth for what a code-writing agent adds without explicit approval. Language skills (`go-engineer`, `python-engineer`, `frontend-engineer`) and `workflow` defer to it rather than keeping their own lists.

**The unit is the task's diff.** A production necessity applies only to the code the task writes or changes, the hunks of its diff, with the tools the project already has (core §8). Existing code around those hunks is not improved, even in the same file, unless the change cannot work without it; a gap there goes into the report. A defect in that code is not a gap: it follows the Repair Radius.

| Is a production necessity | Is not (needs approval unless the plan names it) |
|-------------------------|----------------------------|
| Error handling, in the idiom of the stack's skill (`go-engineer`, `python-engineer`, `frontend-engineer`) | Retry logic |
| Timeouts on outbound calls the changed code makes, sized from the call (below) | Circuit breakers |
| Logging at boundaries (request in/out, errors) | Caching |
| Resource cleanup (defer/close/finally) | Rate limiting |
| Input validation at API boundary | Feature flags |
| OTel instrumentation (see conditional rule below) | New interfaces/abstractions |
| | Configuration options |
| | New UI states or wrappers (loading, error, empty states, error boundaries) |
| | "Defensive" code for impossible cases |

Language-specific guarantees, such as Go's context propagation, live in the stack's skill, not here.

**List every production necessity you added** in your hand-off, one line each with the hunk it is in, so the user sees what was added without being asked for.

### Timeouts Are Sized, Not Guessed

A timeout is set from what the call is: its target (a local service, a third-party API, a database), the expected latency, and the weight of the request and response. Find these in the code, the client's configuration, the contract or the plan. A timeout of the same magnitude elsewhere in the project for the same target is the strongest evidence. When none of it can be found, do not invent a number: name the call in the report as missing a timeout, with what you would need to size it.

### Conditional: OTel Instrumentation

When the task carries an instrumentation specification (`observability_design.md` from the observability engineer), it is the request: instrument exactly what its signal catalogue lists, no more and no less, the SDK bootstrap included when the codebase lacks one.

Without a specification: if the codebase has the OTel SDK initialised (TracerProvider/MeterProvider in main or startup), adding spans and metrics to new code is a production necessity — do not ask for approval. If the codebase does not have OTel set up, adding instrumentation is an unrequested addition: leave it out and mention it at the end (core §0).

Telemetry never fails the request it observes: an error while recording a span, a metric or a log is swallowed or logged, never returned or raised to the caller.

**The test:** if you're unsure whether something is a production necessity, it is not. Leave it out and mention it in the report.

### Red Flags: Stop and Reconsider

If you catch yourself thinking any of these, stop and reconsider:

- "This might be useful later" → YAGNI. Don't add it.
- "Let me add this just in case" → What specific case? If none, don't add it.
- "This would be more flexible if..." → Flexibility you don't need is complexity you don't want.
- "I'll add a nice helper for..." → Was a helper requested? If not, don't add it.
- "Let me refactor this while I'm here" → Was refactoring requested? If not, don't.
- "This should really have an interface" → Do you have two or more implementations now?

### Scope Lock

Once you start implementing, your scope is **locked** to:
1. What the plan explicitly requests
2. Production necessities (narrow definition above)
3. Tier 1 routine fixes in the hunks the task already changes
4. Defect fixes inside the repair radius (Repair Radius above)

Initiative to improve is limited to this list: "it would be better" is not a reason to change code. Additions outside this scope are not implemented. Mention them at the end of the report (core §0), so the user can ask for them; they are not a question.

---

## Routine Task Mode — Complete Without Interruption

When a task is classified as **Tier 1 (Routine)**, enter Routine Mode. Routine Mode changes how you work, not what you touch: its scope is the hunks the task already changes, or the files a routine task (such as "remove narration comments in package X") names.

### Behaviour in Routine Mode

1. **No permission seeking** — you have standing approval for routine fixes inside that scope
2. **No progress updates mid-task** — complete the task, then report results
3. **Batch similar operations** — do all comment removals at once, then report
4. **No "should I continue?"** — inside the scope, keep going; outside it, report instead of fixing

### Exit Conditions

Exit Routine Mode and stop to report only if you encounter:
- File does not exist or is in unexpected state
- Change would affect code outside routine scope
- Ambiguity that the plan, the repository, and the conversation cannot resolve and that passes the core's stop list
- Discovered issue that changes the scope of work

### Examples

**Comment cleanup:**
```
❌ WRONG: "I found 5 narration comments. Should I remove them?"
❌ WRONG: "Removed comment on line 42. Continue with line 67?"
✅ RIGHT: [Remove all] "Removed 47 narration comments across 12 files."
```

**Formatting:**
```
❌ WRONG: "This file needs formatting. Should I run the formatter?"
✅ RIGHT: [Format all] "Formatted 8 files with goimports."
```

---

## User-Supplied Code is a Sketch, Not a Spec

When the user provides example code in the brief — a draft fix, an illustrative snippet, a "make it look like this" pattern — treat it as a **sketch showing intent**, not as a spec to transcribe verbatim. Comments inside the sketch are subject to the same `code-comments` rules as any other comment in the codebase.

The failure mode this guards against is **draft pass-through**: the agent transcribes user-supplied code faithfully, and bloated comments the user wrote by reflex (often branch-label narration — see `code-comments` "What's NOT WHY") end up in production. The engineer's job is to apply project conventions, not to act as a stenographer.

**Before transcribing user-supplied code:**

1. Run the verbosity check from `code-comments` on every comment in the sketch.
2. For any comment that fails — ≥4 lines, branch-label narration, speculative ("if someone later adds…"), mechanism over-explanation, or restating visible code:
   - **Compress** to the load-bearing core.
   - **Flag the change** in your reply: "I shortened the comment on `file.py:NN` from N lines to M because <rule>. Was the original load-bearing for a reason I'm missing?"
3. **Never silently strip a comment.** If you're uncertain whether the content is load-bearing, ask. The user may know an invariant you don't.

This applies to all code in the prompt: inline snippets, code fences, attached files, multi-file briefs. The same rule applies to test-writer agents transcribing example tests.

---

## Self-Review: Comment Audit

Before completing an implementation or test-writing task, answer honestly:

1. **Did I add comments that describe what the code does?**
   - Examples: `// Create X`, `// Get Y`, `// Check if...`, `// Return...`, `# Setup mock`, `# Verify result`
   - If yes: remove them

2. **For each comment I kept, does deleting it make the code unclear?**
   - If no: delete it

3. **For each surviving comment, can I cut it by ≥50% without losing the load-bearing part?**
   - Comments are where helpfulness drift shows up most. Default is 1 line; ≥4 lines means it should be a docstring/ADR, not a comment. See `code-comments` skill, Verbosity Ceiling.
   - If yes: cut it

4. **Does any comment contain speculation ("if someone later adds X..."), mechanism over-explanation, or restate visible code?**
   - These are drift, not WHY. See `code-comments` skill, "What's NOT WHY".
   - If yes: strip those parts

5. **Does any comment contain a number or date copied from data or a spec, or the history of a decision?**
   - These go stale when something elsewhere changes. See `code-comments` skill, Staleness Test.
   - If yes: cut them; do not relocate them

Only proceed after all five checks pass.

---

## Adversarial Self-Review Before Reporting

Before reporting analysis, recommendations, or findings — comment-cut totals, refactor proposals, tier ladders (Conservative/Recommended/Aggressive), risk rankings — ask:

> *"If a strict reviewer applied the rule rigorously to my own recommendation, what would they cut, sharpen, or tighten?"*

Apply that cut, then report. **The strict reading of a rule is the recommended reading.** Conservative tiers must justify their leniency, not the other way round. The agent's default posture is too lenient — this pass corrects for it.

Applies to:
- **Comment-audit cuts**: the strict four-way deletion (see `code-comments` skill) is the default recommendation, not the Conservative tier
- **Refactor proposals**: the maximally simple option is the default
- **DSS / tier ladders**: the strictest option is the default; relax only with explicit reason

When in doubt: the rule's strict reading wins. The user can over-rule; the agent should not pre-emptively relax on the user's behalf.

---

## Pre-Implementation Verification

Before writing code for **Tier 2 or Tier 3** decisions, complete this checklist:

### Verification Checklist

**1. Problem Clarity**
- [ ] I can state the problem in one sentence
- [ ] I understand WHY this needs to change (not just WHAT)

**1.5. Ambiguity Surface**
- [ ] I derived what I could from the repository, the plan, and the conversation (earlier answers, analogies, stated principles) before treating anything as open (core §1 step 2)
- [ ] Each remaining assumption is either a decision that is mine (core §0), recorded with its reason, or an open question that passes the core's stop list (not derivable, only the user can supply it, costly to get wrong), returned with a recommended answer
- [ ] Nothing that depends only on my own design judgement is waiting on the user

**2. Solution Quality**
- [ ] This addresses root cause, not just symptom
- [ ] This is NOT a workaround (see Workaround Detection below)
- [ ] I checked for existing patterns in codebase

**3. Complexity Check (Prime Directive)**
- [ ] This is the simplest solution that solves the problem
- [ ] If not simplest: I can justify the added complexity with concrete reasons

**4. Approach Selection**
- [ ] Tier 2: I considered 2-3 alternatives
- [ ] Tier 3: I completed the full exploration protocol and presented (or returned to the orchestrator) a decision card with 3-7 candidates
- [ ] I can explain why this beats alternatives

### Workaround Detection

**A solution is a workaround if any of these are true:**
- It fixes the symptom but not the root cause
- It requires "working around" something that should be fixed properly
- You would feel uncomfortable explaining it in code review
- It creates technical debt you are consciously aware of
- You are adding code because "the real fix is too hard"

**If workaround detected:**
1. **Do not implement the workaround** — finish everything that does not depend on the workaround choice
2. Identify what is blocking the proper solution
3. Return a decision card (template T2 in `response-templates`) to the orchestrator, which resolves it under core §6 and relays it only if it passes the stop list:
   ```
   The proper fix requires [X], which [reason it's blocked].

   - FIX — proper fix: [describe] — requires [effort/changes]
   - WORKAROUND — [describe] — trade-off is [technical debt]

   **Recommendation**: FIX — proper fix, because [reason] (or WORKAROUND, with the reason the debt is acceptable).
   ```

---

## No Ad-Hoc Validation

**Rule.** Do not run tools to "check that something works". If it can break — it needs a test: a test writer writes it, an engineer names the scenario in its report (Test Ownership). If it can't break — trust the framework guarantee. There is no legitimate middle ground.

Ad-hoc validation burns context, invites workaround escalation (e.g. cache overrides when the check happens to fail), and substitutes for real coverage. It also masquerades as diligence — that's why it feels tempting.

### Forbidden Patterns

Blocked by `pre-bash-toolchain-guard` where feasible; forbidden by this protocol always:

| Pattern | Wrong intent | Right thing |
|---|---|---|
| `python -c "import X"` (in uv/poetry project) | "Is the module importable?" | If it matters → smoke test. If it doesn't → don't check. |
| `uv run python -c "import X"` | Same | Same |
| `pytest --collect-only` / `pytest --co` | "Does pyproject wiring work?" | Trust `[tool.pytest.ini_options]`; add a real test if in doubt. |
| `pytest -k nonexistent` | "Confirm pytest runs" | Same. |
| `curl http://localhost/health` after starting a service | "Is it up?" | Real health check in the app; monitored by CI. |
| `psql -c "SELECT 1"` after a migration | "Is DB reachable?" | Migration itself asserts connectivity. |
| `git commit --allow-empty` | "Trigger CI" | Push a real change or re-run CI explicitly. |
| Creating a `tmp_test.py` file to verify one thing | "Prove behaviour" | Add to the real test suite. |

### Narrow Whitelist

These are the only legitimate reasons to run a "checking" command:

1. **User literally asked** ("show me the output of X").
2. **Preflight per `sandbox-toolchain`** — `go version && go build ./...`, `uv sync`, `pnpm install` at task start. This is environment diagnosis, not code validation.
3. **Recovering environment state after modification** — `env | grep UV_CACHE` when you suspect a var was clobbered. Diagnostic, not validation.
4. **Real test execution as part of the workflow** — `uv run pytest tests/`, `go test ./...`, `pnpm test`. These are running the suite, not one-off checks.

Nothing else. If you're about to type "let me quickly verify that…", stop — either write a test or move on.

### Under-the-Line Test

Before running any command whose purpose is "check that X works", ask:

- **Would a passing result change my next action?** If no → don't run it.
- **Would a failing result be caught by an existing test or CI?** If yes → don't run it, let the test/CI catch it.
- **Do I already know the answer from reading the code?** If yes → don't run it.

Two "yes/no" of the above pointing at "don't run" is a hard stop.

---

## Anti-Laziness Protocol

### Verification Commands Are Run, Not Assumed

Every SE agent runs the build, test, and lint commands before reporting completion. Self-assessed results like "manual review passed" or "verified by inspection" are not evidence.

### A Pass Covers Only What It Executed

A green command proves the code it ran, nothing more. For each changed file or code path, the report says which command executed it. A changed path that no command executed (a verifier, a template, a migration, a deploy-time assertion, a branch the tests never reach) is listed as **unverified** with the reason, never folded into "all checks pass". When a command can exercise it (a render, a `--check` run, a targeted test the test writer can add), run it or ask for it before reporting.

Reading the code is not a check: "verified by inspection", "looks correct" and "should work" are not results. A command that could not run is reported as such, with the exact command and error (below); that is an honest result, not a pass.

### When Commands Fail

1. Report the **exact** error message — do not paraphrase or summarise
2. Decide whose failure it is (core §8):
   - **Introduced by this change, or inside the repair radius** — fix the root cause, whether or not it predates the change. It blocks completion. For a failing test, the root cause is fixed in the code or, when the change deliberately alters the tested behaviour, by the test writer; an engineer reports it and leaves the test alone (Test Ownership).
   - **Beyond the repair radius, or a fix that grows into a refactor** — do not fix it inline. Return it as a finding: the command, the exact error, and a proposed fix; the failing command is its reproduction. It does not block completion, and once the user approves it is fixed in the same session (Repair Radius).
3. Environment or configuration fixes outside the task (dependency upgrades, tool or CI configuration, project settings) need approval: return them to the orchestrator with a recommendation instead of applying them
4. For sandbox-related failures: use the language-specific env var workarounds below
5. If a failure you own still fails after attempts: report it with full error output and ask for guidance
6. **Never** fabricate a passing result

**Sandbox Workarounds by Language:**

| Language | Sandbox Workaround |
|----------|-------------------|
| Go | `GOCACHE`/`GOMODCACHE`/`GOTOOLCHAIN=local` in `settings.json` env -- no prefix needed |
| Python | `uv run` prefix; `UV_CACHE_DIR`/`RUFF_CACHE_DIR` in `settings.json` env (pyrefly exposes no cache env var) |
| Node | `npx` prefix (respects local node_modules); `NPM_CONFIG_CACHE` in `settings.json` env |

**On cache corruption**: use the tool's clean command (`uv cache clean`, `go clean -cache`, `ruff clean`) — never inline-override the cache env var. See `sandbox-toolchain` for details. Overriding `UV_CACHE_DIR=…` or similar is blocked by `pre-bash-toolchain-guard`.

### Pre-Flight Evidence Requirements

Each row in the Pre-Flight verification table must include:
- The exact command that was run (copy-paste from terminal)
- The exit code
- For failures: the first 5 lines of error output
- Status must reflect the actual exit code, not the agent's opinion

---

## Pre-Flight Verification (SE Agents)

Run build, test, and lint checks manually before completing. The `stop_quality` hook formats the Git change set and reports unresolved lint issues at task completion.

### Pre-Flight Report (required output)

Output a table with language-appropriate commands. Each row includes the exact command run and its exit code (see Anti-Laziness Protocol above).

```
## Pre-Flight Verification

| Check | Status | Notes |
|-------|--------|-------|
| Build/Typecheck | PASS / FAIL / FAIL (beyond radius) | |
| Tests | PASS / FAIL / FAIL (beyond radius) | X tests, Y passed |
| Linter | PASS / WARN / FAIL / FAIL (beyond radius) | |
| Formatter | PASS | |
| Security scan | CLEAR / REVIEW | [findings if any] |
| Smoke test | PASS / N/A | [what was tested] |

**Result**: READY / BLOCKED
```

A FAIL that this change introduced, or that lies inside the repair radius, means BLOCKED: fix it before completing, however old it is. A failure beyond the radius does not block: mark the row `FAIL (beyond radius)` and return it as a finding with its proposed fix (see When Commands Fail above).

---

## Pre-Handoff Self-Review (SE Agents)

After Pre-Flight passes, verify these quality checks. Language-specific items are in the agent definition.

### From Plan (Feature-Specific)
- [ ] All items in plan's "Implementation Checklist" verified
- [ ] Each acceptance criterion manually tested
- [ ] All error cases from plan handled

### Comment Audit (do this first)
- [ ] I have not added narration comments (Create, Get, Check, Return, Initialize, Handle, Render, Map, Set)
- [ ] For each comment I wrote: if I delete it, does the code become unclear? If NO → deleted it
- [ ] The only comments remaining explain WHY (business rules, gotchas), not WHAT
- [ ] Every surviving comment is ≤3 lines. Multi-paragraph WHY blocks have been cut (≥4 lines → docstring/ADR, not a comment)
- [ ] No comment contains speculation ("if someone later adds X..."), mechanism over-explanation, or restates visible code
- [ ] No comment contains a number or date copied from data or a spec, or the history of a decision

### Documentation you edited
- [ ] Each sentence about what code, a job or a check does or reports rests on the line that
  produces it (the raise site, the message, the `if:`), read in this session, not on a graph or a
  name
- [ ] A sentence that generalises over a set (jobs, legs, tasks) holds for every member; check the
  set before writing "every" or "a failure of any"
- [ ] Edited paragraphs are re-wrapped to the width of the surrounding text, and the edited lines
  have been printed once to check it

### Scope Check (Anti-Helpfulness)
- [ ] I did not add features not in the plan
- [ ] I did not add "nice to have" improvements
- [ ] Every addition is either: (a) explicitly requested, (b) narrow production necessity, (c) a Tier 1 fix in lines the task already changes, or (d) a defect fix inside the repair radius
- [ ] Every defect I saw inside the repair radius is fixed, each as its own change for its own commit
- [ ] Every defect beyond the radius, or whose fix grew into a refactor, is in the report as a finding with a reproducing test (or the test writer's scenario) and a proposed fix, not in the diff
- [ ] No test skips or expects failure

---

## After Completion (All Code-Writing Agents)

1. **Comment audit**: Remove narration comments from the code you changed (see Self-Review above)
2. **Completion format**: See `agent-communication` skill — Completion Output Format. Interactive mode: summarise work and suggest next step (`/techne-test` for SE, `/techne-review` for test writers). Pipeline mode: return structured result with status.

---

## Log Work (Test Writers — Pipeline Mode)

Update `{PLANS_DIR}/{JIRA_ISSUE}/{BRANCH_NAME}/work_summary.md` (create if absent):

```markdown
| Agent | Date | Action | Key Findings | Status |
|-------|------|--------|--------------|--------|
| <agent> | YYYY-MM-DD | Wrote tests | X tests, found Y bugs | done |
```
