---
name: config
description: >
  Task context and vault layout for agents and commands: PROFILE, VAULT, BRANCH, JIRA_ISSUE,
  BRANCH_NAME from resolve_context.py, the delivery-unit homes in the kadmos vault, and the
  settings hierarchy. Use when resolving where artefacts live, reading configuration
  variables, or placing a note.
problem: "Agents and commands hard-code paths and task variables, leading to inconsistent vault and branch resolution."
related: [shared-utils, workflow]
---

# Claude Code Configuration

Configurable paths and the task context every command and agent starts from.

## Task Context

**IMPORTANT**: Commands compute context ONCE and pass it to agents. Agents do not re-compute.

```bash
CONTEXT_JSON=$(~/.claude/bin/resolve_context.py)   # exit 0 = resolved; exit 1 = stderr says what is missing
DEFAULT_BRANCH=$(.claude/bin/git-default-branch)
```

| Variable | Source | Example |
|----------|--------|---------|
| `PROFILE` | `MNEMOSYNE_PERISTASEOS`, always read first; unset is an error, not a default | `personal` |
| `VAULT` | `.vault-root` at the repository top level, read under the profile's rule (below) | `/home/me/Projects/app/docs` |
| `BRANCH` | `git branch --show-current` | `PROJ-123_add_user_auth` |
| `JIRA_ISSUE` | first segment of the branch when it is `PROJ-123_...`; otherwise `null` | `PROJ-123` |
| `BRANCH_NAME` | the rest of the branch after that segment, or the whole branch | `add_user_auth` |
| `DEFAULT_BRANCH` | `.claude/bin/git-default-branch` | `main` |

A Jira issue is optional. It is the value of the `issue` field on the notes a task produces, never a
directory.

### Where the vault is

| `MNEMOSYNE_PERISTASEOS` | `.vault-root` holds | `VAULT` |
|---|---|---|
| `personal` | the name of one immediate child (`docs`) | `<repo>/docs` |
| `personal` | an absolute path, or the file is missing | error: on a personal machine the vault lives inside the repository |
| `work` | an absolute path (or `~/...`) outside the repository | that directory |
| `work` | a child name, or the file is missing | error: on a work machine the vault lives outside the repository |
| unset | anything | error: `make personal` / `make work` render the variable into the shell rc |

The vault is a kadmos vault: the root `.vault-spec.txtpb` that Lynkeus reads, kadmos's own folders
(`decisions/`, `open_questions/`, `standards/`, `templates/`, ...) and the delivery-unit homes below.
`resolve_context.py` refuses a vault whose root holds no `.vault-spec.txtpb`. The repository binds
to it through `.vault-root` only; the materialiser never writes that file.

When invoking agents via the Task tool, include in the prompt:
```
Context: PROFILE={value}, VAULT={path}, BRANCH={value}, JIRA_ISSUE={value or null}, BRANCH_NAME={value}, DEFAULT_BRANCH={value}
```

## Default Branch Detection

`.claude/bin/git-default-branch` picks, in order: `claude.defaultBranch` git config, the remote HEAD,
`init.defaultBranch`, then `main`. Override per repository with
`git config --local claude.defaultBranch develop`. An optional
`git config --local claude.integrationBranch build/stable` makes commands offer a local merge
alongside push and PR.

## Delivery Units

Pipeline artefacts are notes in the vault, one per unit, with a typed id and links in frontmatter.
The homes and subtypes are kadmos's (CAD-FR-19); coverage is derived by following links and is never
written by hand.

| Unit | Home | Id | Written by | Read by |
|------|------|----|------------|---------|
| Requirement (`kind: functional` or `quality`) | `requirements/` | `REQ-NNNNN` | TPM | planner, bdd-spec-writer, reviewer |
| Invariant (`status: prose` → `formal` → `checked`) | `invariants/` | `INV-NNNNN` | domain-expert (prose), domain-modeller (predicate) | SE, tests, formal-model-writer, observability-engineer |
| Scenario (one Given/When/Then; `covers`, `exercises`) | `scenarios/` | `SC-NNNNN` | bdd-spec-writer | planner, SE, integration tests, reviewer |
| Work stream (`implements`, `verifies`, `depends_on`, `agent`) | `workstreams/` | `WS-NNNNN` | implementation-planner | the one agent that executes it |
| Decision, open question | `decisions/`, `open_questions/` | `D-NNN`, `OQ-NNN` | any agent, per kadmos's skills | all |

Each home follows kadmos's dated layout (`requirements/2026/10/REQ-00012-fast-search.md`). A note
body is immutable once landed; a change is a successor note. An agent receives one id in its brief
(a `WS` for an implementer, a `REQ` for a scenario writer) and follows links from it; it never loads
a home wholesale.

Code and specs point back at notes with kadmos code anchors, one comment line:
`ariadne-kadmou[<slug>|implements|kadmos://oikos/requirements/2026/10/REQ-00012-fast-search.md]`
(`tests` for a test, `evidences` for a TLA+ property against `invariants/...#Statement`).

Structured outputs that are not notes (`se_<lang>_output.json`, rendered dashboards, migrations)
stay where their tool expects them in the repository, named in the work stream that produced them.

## Agent Working Records

A record another agent or a later session must find is a note in `VAULT`, never a file under
`.hermetic/` or `$TMPDIR`: both lie outside Git, and nothing recovers them once they are gone. Two
records qualify: the decision log of an autonomous run, the review–fix loop (`workflow` skill) and
the agents' feedback on each other's work (`agent-communication`, *Feedback on Upstream Work*). The
loop is iterative, so each round is a note of its own: a later round links to the earlier one and
never rewrites it.

| Field | Value |
|-------|-------|
| Path | Review round: `{VAULT}/agent_artifacts/<yyyy>/<mm>/review-<slug>-r<N>.md`, `<N>` the round from 1. Decision log: `{VAULT}/agent_artifacts/<yyyy>/<mm>/decisions-<slug>.md`, one per run. Feedback: `{VAULT}/agent_artifacts/<yyyy>/<mm>/feedback-<slug>-<agent>-<n>.md`, one per agent run that gave any, `<n>` counting that agent's runs on the branch from 1. `<slug>` is the branch with `/` written as `-`, or the job name the user gave |
| Frontmatter | `note_id` (the creation time as 14 digits, `yyyymmddHHMMSS`, quoted), `created` (`yyyy-mm-dd`), `type: note`, `subtype: agent-artifact`, `language: en`, `authorship: agent`, `branch`, `issue` when `JIRA_ISSUE` is set, and `run`, the id of the agent run whose commit carries the note (`commit-and-pr-text`, *Agent trailers*). A review round adds `round: <N>`, `reviewed_runs` (the runs it reviewed: every run on the branch in round 1, the runs since the previous round afterwards), `commit` (the head it reviewed, a hint only: a rebase or a fast-forward merge changes it) and, from round 2, `follows: "<note_id of round N-1>"`. A feedback note adds `from_agent`, `about` (the agents or artefacts its items concern) and `round` inside a review–fix loop. Link to commits through run ids, never through commit ids alone |
| Body | British English, whatever language the conversation is in; the sections the `workflow` skill names for the record. A round lists every finding still open, with the round that raised it, so the latest round alone gives the state. A finding keeps the id `R<round>-F<n>` of the round that raised it for its whole life; commits name it in the `findings` field of their `Agent-Run` trailer. A feedback note is the agent's section verbatim |
| Lifecycle | Immutability starts when the note lands on the default branch (`main`/`master`); until then the body may be corrected. A round is not edited to record the next one: the next round is a new note. After landing, a correction is a successor note with `supersedes: "<note_id>"` |

- Before the first write, the context must have resolved: when `resolve_context.py` exits 1, relay
  its stderr and stop. Do not fall back to `.hermetic/`.
- On a personal machine the vault is inside the repository, so the note is committed with the
  branch's other changes. On a work machine the vault is a separate directory: say in the report
  that the note was written there, and leave its commit to the owner of that vault.
- `agent-artifact` is a kind every kadmos vault admits without a contract. This layout is interim
  until kadmos states one: kadmos `requests/2026/12/06/devbox-setup/CAD-FR-34-agent-working-records-have-a-home-and-a-format.md`.
  When it lands, its home and format replace this table.
- The conversation ledger (`response-templates`, T4) stays in `.hermetic/state/`: it tracks one
  conversation, and kadmos records no conversations.

## Settings Hierarchy

Claude Code merges settings from multiple scopes. **More specific scopes override broader ones.**

| Priority | File | Scope | Tracked? |
|----------|------|-------|----------|
| 1 (highest) | `.claude/settings.local.json` | Per-project, per-developer | gitignored |
| 2 | `.claude/settings.json` | Per-project, shared | committed |
| 3 (lowest) | `~/.claude/settings.json` | Global baseline | Ansible-deployed |

**Merge rules:**
- `defaultMode`: overridden by more specific scope
- `allow` / `deny` arrays: **additive** (concatenated across all scopes)
- Evaluation order: deny (checked first) > allow (checked last)

### Global `~/.claude/settings.json`

Deployed by Ansible. Contains:
- **deny**: Security floor (destructive ops, secrets, force push, publishing) — projects can't weaken these
- **allow**: All language tooling (Go, Python, Frontend, Docker, Observability), git safe ops, system utils

### Project `.claude/settings.json`

Optional. Use when a project needs additional permissions beyond the global baseline, or wants to restrict certain operations. Create manually as needed.

### `settings.local.json` — Personal Overrides

For per-developer customization. Common use cases:

| Use Case | What to Add |
|----------|-------------|
| **Push without prompting** | `"allow": ["Bash(git push *)"]` |
| **Database CLIs** | `"allow": ["Bash(psql *)", "Bash(mongosh *)", "Bash(redis-cli *)"]` |
| **API testing** | `"allow": ["Bash(curl *)", "Bash(http *)"]` |
| **Ansible (devbox project)** | `"allow": ["Bash(ansible *)", "Bash(ansible-playbook *)", "Bash(ansible-lint *)", "Bash(ansible-galaxy *)"]` |
| **Stricter mode** | `"defaultMode": "plan"` |

Example `.claude/settings.local.json`:

```json
{
  "permissions": {
    "allow": [
      "Bash(git push *)",
      "Bash(psql *)"
    ]
  }
}
```

**Note:** `settings.local.json` is gitignored and preserved across Ansible deploys. Each developer maintains their own.
