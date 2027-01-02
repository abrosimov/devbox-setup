---
name: ticket-delivery
description: >
  Runs a ticket from intake to acceptance in nine stages with three user gates: G1 plan and test
  plan approved, G2 reviewer chosen, G3 tracker drafts released with the publish word. Keeps the
  run in the ticket's vault folder (delivery/state.yaml, plan.md, scenarios.yaml, evidence/,
  reports, next-session.md), decides each next step with stage_next.py, and hands the stages to
  cluster-verify, the profile's deploy skill, verification-report, mr-delivery and
  tracker-delivery. Use when the user asks to deliver, ship or take a ticket to acceptance, runs
  /techne-deliver KEY, or resumes a delivery run. Also use to report where a run stands, as the
  state file, its gates and stage_next.py are the record a new session resumes from.
problem: "Delivering one ticket across repositories, clusters, MRs and Jira was a long manual sequence whose state lived only in the conversation and whose approvals were easy to skip."
related: [delivery-profile, cluster-verify, verification-report, mr-delivery, tracker-delivery, config, commit-and-pr-text]
---

# Ticket delivery

`<dir>` is the directory of this `SKILL.md` (`${CLAUDE_SKILL_DIR}` in Claude Code), `<skills>`
its parent. Every script reads the delivery profile (`delivery-profile`) and prints its usage
with `--help`. The per-stage procedures are in `references/stages.md`; read the section of the
stage the run is at.

## Who does what

- **The main session** runs this skill (`/techne-deliver KEY`). It alone talks to the user,
  records gates, commits, pushes, and writes the run state. A gate is always the main
  session's stop.
- **Subagents** do the heavy work of a stage: implementing with tests, reviewing, running a
  verification scenario. Brief each with the ticket, the repository, worktree, branch and
  commit, the scenarios it covers, and what it may touch (`references/stages.md`). They never
  touch git, the run state or the tracker.
- **The workplace** comes from the profile: the deploy skill of each writable target
  (`targets.<name>.deploy_skill`) and the recipes skill (`recipes_skill`). This skill names no
  workplace, cluster or repository of its own.

## The loop of one session

```bash
uv run --script <dir>/scripts/state.py init KEY        # start, or load the run that exists
uv run --script <dir>/scripts/stage_next.py KEY        # what comes next (JSON), writes nothing
```

Then repeat until the decision is a stop:

| `kind` | Do |
| --- | --- |
| `run` | Do `action` with `skill` (for `advance`: `state.py advance KEY --to <advance_to>`), record what it produced in the state, then ask `stage_next.py` again |
| `gate` | Show the user what the gate needs in one self-contained message, and stop |
| `wait` | Report what the run waits for (a merge, a review), and stop |
| `blocked` | Report the reason in `detail` and what would unblock it, and stop |
| `done` | The run is complete; acceptance is the user's |

Before every stop:

1. The state is current: every repository, deployment, scenario result and step this session
   produced is recorded (`state.py repo|deployed|scenario|step`).
2. `next_session.py render KEY` writes `next-session.md`, the prompt a new session starts from.
3. `next_session.py next-step KEY --text "..."` replaces the ticket note's `## Next step`
   section with one or two sentences **in the profile's chat language** saying what happens
   next and who acts.
4. The message to the user stands on its own (`writing-for-the-reader`): the outcome, what is
   needed from them, and nothing they must look up.

A new session with the same command resumes from the state alone; `stage_next.py` never
depends on the conversation. Replaying a recording command is safe: advancing to the current
stage, approving G1 again, choosing the same reviewer again and recording the same step again
leave the state unchanged.

## The run lives in the ticket folder

```bash
uv run --script <dir>/scripts/ticket_dir.py find KEY          # where the note is
uv run --script <dir>/scripts/state.py show KEY               # stage, gates, repos, results
```

- The note is found by searching the profile's `ticket_search_roots` for `<KEY>.md`; it is
  never computed. Two notes with the key stop the run: resolve the duplicate first.
- A single-file note has no room for the run. **Ask the user once** whether to turn it into a
  folder, then `ticket_dir.py convert KEY --yes` (moves the note and its `<KEY> ...` companions
  into `<KEY>/`; Obsidian links keep working because they resolve by file name).
- `<ticket-dir>/delivery/` holds `state.yaml`, `plan.md`, `scenarios.yaml`, `evidence/`
  (`evidence.json`, fragments, screenshots), `report.mr.md`, `report.jira.md`,
  `report.*.post-merge.md`, `test-steps.jira.md`, `publish-gate.json`, `mr/` and
  `next-session.md`.

## Gates

| Gate | Meaning | Recorded by | Blocks |
| --- | --- | --- | --- |
| G1 | the user approved `plan.md` and the test plan | `state.py gate KEY G1 --approve` after the user's go | entering S2 |
| G2 | the user chose the reviewer (the profile's default preselected) | `state.py gate KEY G2 --reviewer LOGIN` | `mr_open.py`, entering S7 |
| G3 | the user answered the tracker drafts with the publish word, and they were posted | the publish-gate hook, then `tracker_payload.py published` | every Atlassian write to the ticket, entering S9 |

`state.py advance KEY --to SN` moves one stage forward and refuses (exit 3) while the gate in
front of it is closed; `stage_next.py` never proposes such a step. `state.py set-stage KEY SN
--reason TEXT` goes back, for a re-plan or a failed criterion.

A gate is asked once, with the recommendation preselected, and its answer is the only thing the
user gives at that point: G1 a go on the plan, G2 one login, G3 the publish word alone. Never ask
the user to type the publish word, and never phrase a question so that the word is its natural
answer: the hook takes the user's own word as the release.

## Stages

| Stage | Work | Done when | With |
| --- | --- | --- | --- |
| S1 intake | Read the ticket and the note; write `plan.md` (criteria, repositories, merge order) and the test plan `scenarios.yaml` from `templates/scenarios.yaml`; show both | G1 approved | Atlassian MCP reads, `target_select.py` |
| S2 implement | Per repository a worktree on one branch name, tests first, subagent review, local tests; a commit per agent run, pushed | every planned repository has worktree, branch and pushed head | `/techne-implement` and `/techne-review` where deployed, else `superpowers:test-driven-development`; `commit-and-pr-text` |
| S3 deploy | Deploy the heads to each writable pre-merge target | the state records the heads as deployed there | the target's `deploy_skill` |
| S4 verify | Rollout check, then each pre-merge scenario by its method; merge the results | every pre-merge scenario has a result, none FAIL | `cluster-verify`, `recipes_skill`, Playwright MCP |
| S5 render | Render the MR section and the tracker comment | both reports newer than the evidence | `verification-report` |
| S6 MRs | Show the MR drafts, ask the reviewer (G2), open the MRs in merge order, the user as assignee, auto-merge on | every repository has its MR | `mr-delivery` |
| S7 review | Bot threads and failed jobs, at most `forge.max_fix_rounds` rounds, until merged | every MR merged | `mr-delivery` |
| S8 after merge | Wait for CD, verify the post-merge scenarios, add the post-merge section to each MR and comment it; draft the tracker update, wait for the publish word, post, transition | the drafts are published | `cluster-verify`, `verification-report`, `mr-delivery`, `tracker-delivery` |
| S9 close | The final acceptance report to the user and `next-session.md` | `final-report` step recorded | `next_session.py` |

A stage without work passes straight on: no pre-merge scenario means nothing to deploy or render
before the MRs; no post-merge scenario means the tracker drafts follow the merge directly.

## Actions of `stage_next.py`

| Stage | `action` | What the session does |
| --- | --- | --- |
| S1 | `intake` | Read the ticket (Atlassian MCP) and the note, write `plan.md` and `scenarios.yaml` |
| S1 | `fix-plan` | `scenarios.yaml` does not load or names unknown repositories: fix it |
| S1 | `approve-plan` | Gate G1: show the plan and the test plan table, stop |
| S2 | `implement` | The listed repositories still lack a worktree, branch or pushed head |
| S2 | `branch-mismatch` | The repositories use different branch names: rename them |
| S3 | `deploy` | Load the named deploy skill and deploy the listed `target: repo=sha` |
| S3 | `no-deploy-skill` | The profile names no deploy skill for the target: report it |
| S4 | `verify-pre-merge` | Run the listed rollout checks and scenarios |
| S4 | `fix-failures` | A criterion failed: `set-stage KEY S2`, fix, deploy and verify again |
| S5 | `render` | Render the listed reports |
| S6 | `choose-reviewer` | Gate G2: show every MR draft, ask the one question, stop |
| S6 | `open-mrs` | Open the listed MRs in the order given |
| S7 | `feedback-round` | One fix round over the listed open MRs |
| S7 | `enable-auto-merge` | Run `mr_open.py open` again for MRs whose predecessor merged |
| S7 | `fix-limit-reached` | Report the open findings, wait for the merge |
| S8 | `await-merge` | Wait until every MR is merged |
| S8 | `verify-post-merge` | CD wait, rollout and the listed scenarios on the post-merge target |
| S8 | `render-post-merge` | Render the reports and the post-merge section |
| S8 | `post-merge-to-mr` | Append the post-merge section to each MR and comment it |
| S8 | `tracker-draft` | Gate G3: draft, show, stop |
| S8 | `await-publish-word` | Gate G3: the drafts wait for the user's word, stop |
| S8 | `tracker-publish` | Post after the word, record `published` |
| S9 | `final-report` | Acceptance report, `next-session.md`, `state.py step KEY final-report` |
| any | `advance` | `state.py advance KEY --to <advance_to>`, then ask again |

## Rules for the whole run

- **Languages.** Chat, gate messages and the note's `## Next step` in the profile's
  `language.chat`; everything that leaves the machine (MR text, tracker text, commit messages)
  and every file in the repositories in `language.artefacts`. A draft shown in the chat goes in
  a fenced block or a block quote: the language hook then counts only the chat's own prose.
- **Scope.** Deliver what the ticket and the approved plan say. A change outside them, even a
  small one found on the way, goes into the final report as a proposal, not into a branch. The
  plan changes only through a new G1 (`set-stage KEY S1`).
- **Clusters.** Only a `read-write` target is deployed to, and only through its deploy skill. A
  post-merge target is read-only: its own CD deploys what merged. A cluster-changing command that
  does not name the local cluster explicitly is held for the user by the Bash gate.
- **Tracker.** Nothing is written to the ticket before G3; the publish-gate hook denies it.
  Reads are free.
- **Blocked is not failed.** A scenario that cannot run (no GPU free, CD not finished, a host out
  of reach) is recorded BLOCKED with the reason; the run goes on and the final report lists it
  for a retry. A FAIL stops the run before the MRs.
- **One stop, one message.** When a stage needs the user, finish every part that does not depend
  on the answer first, then stop with a single message.
