---
name: ticket-delivery
description: >
  Runs a ticket from intake to acceptance in stages S1 to S9 with three user gates: G1 plan
  approved, G2 reviewer chosen, G3 tracker drafts approved with the publish word. Keeps the run
  state in the ticket's vault folder (delivery/state.yaml, plan.md, evidence/, reports,
  next-session.md), finds the ticket note by key, and hands each stage to mr-delivery,
  verification-report and tracker-delivery. Use when the user asks to deliver, ship or take a
  ticket to acceptance, runs /techne-deliver KEY, or resumes a delivery run. Also use to report
  where a run stands, as the state file and its gates are the record.
problem: "Delivering one ticket across repositories, clusters, MRs and Jira was a long manual sequence whose state lived only in the conversation and whose approvals were easy to skip."
related: [delivery-profile, mr-delivery, verification-report, tracker-delivery, config]
---

# Ticket delivery

**Status of this skill.** The run state, the stage order, the gates and the ticket lookup are
implemented and tested. The stage procedures below are the contract; the parts marked
*(pending)* are not automated yet and are done by hand following the named skill, or stop the
run with a report.

`<dir>` is the directory of this `SKILL.md` (`${CLAUDE_SKILL_DIR}` in Claude Code), `<skills>`
its parent. Every script reads the delivery profile (`delivery-profile`).

## The run lives in the ticket folder

```bash
uv run --script <dir>/scripts/ticket_dir.py find KEY          # where the note is
uv run --script <dir>/scripts/state.py init KEY               # start or resume the run
uv run --script <dir>/scripts/state.py show KEY               # stage, gates, repos, rounds
```

- The note is found by searching the profile's `ticket_search_roots` for `<KEY>.md`; it is
  never computed. Two notes with the key stop the run: resolve the duplicate first.
- A single-file note has no room for the run. **Ask the user once** whether to turn it into a
  folder, then `ticket_dir.py convert KEY --yes` (moves the note and its `<KEY> ...` companions
  into `<KEY>/`; Obsidian links keep working because they resolve by file name).
- `<ticket-dir>/delivery/` holds `state.yaml` (stage, repos with worktree, branch, MR, head SHA,
  pipeline, gates, fix rounds, scenario results), `plan.md`, `evidence/`, `report.mr.md`,
  `report.jira.md`, `test-steps.jira.md`, `publish-gate.json`, `mr/` and `next-session.md`.

## Gates

| Gate | Meaning | Recorded by | Blocks |
| --- | --- | --- | --- |
| G1 | the user approved `plan.md` | `state.py gate KEY G1 --approve` after the user's go | entering S3 |
| G2 | the user chose the reviewer (suggest the profile's default) | `state.py gate KEY G2 --reviewer LOGIN` | `mr_open.py`, entering S6 |
| G3 | the user answered the tracker drafts with the publish word, and they were posted | the publish-gate hook, then `tracker_payload.py published` | every Atlassian write to the ticket, entering S9 |

`state.py advance KEY --to SN` moves one stage forward and refuses (exit 3) when the gate of the
next stage is open. `state.py set-stage KEY SN --reason TEXT` goes back, for a re-plan.

## Stages

| Stage | Work | Done with |
| --- | --- | --- |
| S1 intake | Read the ticket and its acceptance criteria, find the note, `state.py init` | Atlassian MCP reads, `ticket_dir.py` *(ticket summary into the note: pending)* |
| S2 plan | Write `plan.md`: repos, branches, merge order (the profile's, or the ticket's own with a reason), the scenarios that will prove each criterion. Show it; record G1 on the user's go | *(plan template: pending)* |
| S3 implement | Worktrees from the profile's layout, tests first, commits per step; `state.py repo KEY REPO --worktree ... --branch ...` | `superpowers:test-driven-development`, `commit-and-pr-text` |
| S4 verify before merge | Deploy to the local cluster target, run the scenarios, write `evidence.json`, render the reports | `verification-report` *(cluster deploy and scenario runner: pending)* |
| S5 open MRs | Ask the reviewer (G2), open one MR per repo in merge order with the report | `mr-delivery` |
| S6 review-fix loop | Bot threads and failed jobs, at most `forge.max_fix_rounds` rounds (`state.py fix-round`) | `mr-delivery` |
| S7 merge, verify on dev | Auto-merge lands the MRs; verify on the dev target, add the post-merge section to each MR and post it as a comment | `mr-delivery`, `verification-report` *(dev verification: pending)* |
| S8 tracker | Draft Test Steps and the comment, show them, wait for the publish word, post, transition | `tracker-delivery` |
| S9 close | Write `next-session.md` and update the ticket note | *(pending)* |

## Rules for the whole run

- Chat in the profile's chat language; every draft that leaves the machine (MR text, tracker
  text, commit messages) in its artefact language.
- The run state is the record: update it after every step, so a new session can resume from
  `state.py show` and `next-session.md` alone.
- A step blocked on something only the user can give stops the run with a report naming it; the
  other repositories and stages that do not depend on it go on.
