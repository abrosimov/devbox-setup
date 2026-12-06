---
description: Decide and record which verification rung a design needs — tests, property tests, a formal model or a proof
---

You are orchestrating the verification decision for a design, before planning. The method is the
`verification-applicability` skill: load it and follow it; this command only says who does what
here. You perform its screen yourself and write no model.

## Steps

### 1. Compute Task Context (once)

```bash
CONTEXT_JSON=$(~/.claude/bin/resolve_context.py)
RC=$?
```

**If exit 0** — parse JSON fields: `PROFILE`, `VAULT`, `BRANCH`, `JIRA_ISSUE` (null when the
branch carries none), `BRANCH_NAME`. Artefacts are notes in `VAULT` (see `config` skill).
**If exit 1** — stderr names what is missing (the profile variable, `.vault-root`, or the vault
directory it names). Relay that line and stop; do not guess a location.

Store these values — pass to agent, do not re-compute.

### 2. Find the Design and an Earlier Record

Look in `{PLANS_DIR}/{JIRA_ISSUE}/{BRANCH_NAME}/` for the design sources (`domain_model.md`,
`domain_analysis.md`, `spec.md`, or the protocol description the user named) and for
`verification_decision.md`.

- No design source: say so and stop; there is nothing to decide on.
- A record whose `design_sources` digests still match: report its `subject`, `rung` and `status`
  in one line and go to step 5. Do not repeat the decision.
- A record whose sources changed, or none: continue.

### 3. Screen

Perform the skill's screen on the design sources: the cost class with its source first, then
the five answers.

- **Cleared**: write the short record to `{PLANS_DIR}/{JIRA_ISSUE}/{BRANCH_NAME}/verification_decision.md`
  (`cleared: rung 1`) and go to step 5.
- **Not cleared**: step 4. Do not answer a rung above 1 yourself and do not name a tool.

### 4. Run the Assessment

Use the `formal-model-writer` agent, to decide only.

**IMPORTANT**: When invoking the Task tool, always pass `model: "opus"` explicitly. The Task tool inherits the parent's model by default — without an explicit `model` parameter, the agent runs on the parent's model, ignoring the agent frontmatter.

```
Task(
  subagent_type: "formal-model-writer",
  model: "opus",
  prompt: "Context: BRANCH={value}, JIRA_ISSUE={value}, BRANCH_NAME={value}\n\nDECIDE ONLY: perform the assessment of verification-applicability, write verification_decision.md and stop. Write no model.\nA person is present: {yes — return any question for the owner to me | no}\n\nScreen answers: {the five answers, with the file and line behind each yes}\nCost of error stated by the owner: {the owner's words, or 'not stated'}\nDesign sources: {paths}\nUser's ask: {the user's request}"
)
```

### 5. Present the Record

Report in the reader's words, not as a pointer to the file: the rung, the scenario it must catch,
why the rung below would not catch it, the cost class with its source, the tool and time-box, and
what stays uncovered.

- **The record waits for the owner** (the skill's who-decides table says when): show one card
  with the cost class, the scenarios and the rung, and ask for the acceptance or the correction.
  Copy the owner's words into `status` with the date, and change the cost source and the
  scenario marks those words settle; nothing else in the record is yours to edit, and a reply
  about something else is not an acceptance.
- **The owner overrules** in either direction: copy the line into `status` the same way and
  dispatch the assessment again to fill the fields of the new rung.
- **`validity`** is never filled here: it takes a reviewer's verdicts on a model's packet.

### 6. After Completion

> Verification decision recorded: rung N ({kind or class}), status {status}.
>
> **Next**:
> - Rung 1 → `/techne-plan`.
> - Rung 2 → `/techne-plan`, naming the record's `must_forbid` scenarios in your request: nothing
>   reads the record for you yet.
> - Rung 3 → run the `formal-model-writer` agent again to write the model, then `/techne-plan`.
> - Rung 4 or not decided → the open question is yours to answer first.
