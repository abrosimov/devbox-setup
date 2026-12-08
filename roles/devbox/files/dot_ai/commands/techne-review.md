---
description: Review changes using code reviewer agent
---

You are orchestrating the review phase of a development workflow.

## Parse Arguments

Check if user passed a model argument:
- `/techne-review opus` or `/techne-review --model opus` → use **opus**
- `/techne-review sonnet` or `/techne-review --model sonnet` → use **sonnet**
- `/techne-review` (no argument) → use **opus** (default)

## Steps

### 1. Compute Task Context (once)

```bash
CONTEXT_JSON=$(~/.claude/bin/resolve_context.py)
RC=$?
DEFAULT_BRANCH=$(.claude/bin/git-default-branch)
```

**If exit 0** — parse JSON fields: `PROFILE`, `VAULT`, `BRANCH`, `JIRA_ISSUE` (null when the
branch carries none), `BRANCH_NAME`. Artefacts are notes in `VAULT` (see `config` skill).
**If exit 1** — stderr names what is missing (the profile variable, `.vault-root`, or the vault
directory it names). Relay that line and stop; do not guess a location.

Store these values — pass to agent, do not re-compute.

### 2. Gather Review Context

```bash
git diff $DEFAULT_BRANCH...HEAD
```

Check if implementation plan exists at `{PLANS_DIR}/{JIRA_ISSUE}/{BRANCH_NAME}/plan.md` (see `config` skill).

Language detection is the agent's responsibility — `code-reviewer` runs `git diff --name-only` in its Step 1, classifies files by extension, and loads only the relevant `{lang}-engineer`/`{lang}-testing` skills. Polyglot diffs (e.g. Go backend + frontend) are reviewed stack-by-stack within a single invocation.

### 3. Run code-reviewer Agent

The unified `code-reviewer` agent handles Go, Python and TypeScript/React/Next.js. No language-specific routing required.

When invoking the Task tool, pass `model: "opus"` explicitly (or the user-specified model).

Example Task invocation:
```
Task(
  subagent_type: "code-reviewer",
  model: "opus",
  prompt: "Context: BRANCH={value}, JIRA_ISSUE={value}, BRANCH_NAME={value}, DEFAULT_BRANCH={value}\n\nUser's ask: {the user's request}\nDecisions already made: {decisions, or none}\nIn scope: {files/areas}\nOut of scope: {files/areas}"
)
```

If `JIRA_ISSUE` was resolved to `"none"` in Step 1, pass it through unchanged — the agent will skip Jira fetching and review the diff only.

The agent will:
- Analyze code against requirements
- Check for issues (errors, tests, patterns)
- Provide structured feedback with severity levels

### 4. After Completion

Present the structured feedback:
- Must Fix (Blocking)
- Should Fix (Important)
- Consider (Optional)
- Outside the task (for the user only)

If there are findings, without asking the user:

1. Send each finding's **Test** line to the matching test writer (`agent-communication`, *Proving a
   Review Finding*). Run independent writers in parallel. Drop a finding whose test is Not
   reproduced.
2. Send the confirmed defects, with their failing tests, and the remaining Should Fix and Consider
   findings to the matching software engineer agent.
3. Run this review again.

The loop and its stop conditions are in the `workflow` skill, section *Review–fix loop*.

If no findings remain:
> Review passed.

The reviewer reports only; the main session delivers (core §7):

- After each round, write the round's note to the vault (`config` skill, *Agent Working Records*),
  with the reviewer's **Feedback** section, and commit it with the `Agent-Run` trailer
  `{"run":"<slug>/<n>","agent":"code-reviewer","step":"review","round":<N>,"vault_note":"<path>"}`.
- Each test writer and engineer run inside the loop is committed on its own, naming the findings
  it closes in the trailer's `findings`, and pushed.
- When the loop ends — no open finding, or a stop condition of the `workflow` skill — open the
  PR/MR ready for review, or mark the draft ready, listing the findings still open with their ids.
  Never merge it; enable auto-merge only on the user's own repositories, as the global rules'
  delivery section allows.
