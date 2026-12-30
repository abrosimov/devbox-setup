---
name: mr-delivery
description: >
  Opens and maintains the GitLab merge requests of a delivery run through glab: one MR per
  repository in the profile's merge order, assignee from the profile, the reviewer the user
  chose, auto-merge with MR dependencies, a body that names the neighbouring MRs and carries the
  verification section, screenshot uploads, and a bounded fix loop over unresolved review-bot
  threads and failed CI jobs. Use when a run reaches the MR stage, when an MR of the run must be
  created, updated or re-described, or when review-bot comments or a red pipeline need a fix
  round. Also use for a single-repository change in a run, as the scripts keep the MR idempotent
  and the run state in step.
problem: "MRs of one ticket across several repositories were opened by hand, out of merge order, without links to each other, and fix rounds against the review bot had no limit."
related: [ticket-delivery, verification-report, delivery-profile, commit-and-pr-text, ci-pipeline]
---

# MR delivery

Every GitLab call goes through `glab` (no tokens in commands). Creating, updating and
auto-merging the run's MRs is covered by the user's standing go for delivery; the reviewer is
the one decision asked every time. Merging by hand is not part of this skill.

`<dir>` is the directory of this `SKILL.md` (`${CLAUDE_SKILL_DIR}` in Claude Code); `<skills>`
is its parent. Scripts read the delivery profile and the run state of `ticket-delivery`.

## 1. Before the first MR

1. Every repository of the run is recorded with its branch:
   `uv run --script <skills>/ticket-delivery/scripts/state.py repo KEY REPO --branch BRANCH`.
2. Each branch is committed and pushed (the main session does that; the scripts never push).
3. **Ask the reviewer once for the run** (gate G2), suggesting the profile's `forge.reviewer`
   default by name and login, and record the answer:
   `state.py gate KEY G2 --reviewer LOGIN`. `mr_open.py` refuses (exit 3) until it is set.
4. Write the description with `commit-and-pr-text` (and `jira-text` when it links Jira), into a
   file outside the repository, for example `<ticket-dir>/delivery/mr/<REPO>.description.md`.

## 2. Open or update, in merge order

```bash
uv run --script <skills>/delivery-profile/scripts/profile_load.py merge-order REPO...
uv run --script <dir>/scripts/mr_open.py open KEY REPO --title "TITLE" \
    --description-file DESCRIPTION.md --report <ticket-dir>/delivery/report.mr.md
```

Run it for each repository in the printed order. What it does:

- reuses the open MR of the branch (updating title, body, assignee, reviewer) or creates one;
- writes the body to `<ticket-dir>/delivery/mr/<REPO>.md`: description, a merge-order block
  ("Merges after ... Merges before ..."), then each `--report`;
- auto-merge: on at once for the first MR in order or after a merged predecessor; when the
  profile has `merge_dependencies`, it records the predecessor as blocking (GitLab MR
  dependencies) and turns auto-merge on; otherwise it reports `deferred`, and the command is run
  again once the predecessor merged;
- rewrites the predecessor's merge-order block to link this MR;
- records iid, id, URL, head SHA and auto-merge state in the run.

`--dry-run` prints every write on stderr and changes no state; `--dry-run --offline` reads
nothing either (existing MRs are then taken from the run state). Use it to show the plan.

## 3. Screenshots

```bash
uv run --script <dir>/scripts/mr_open.py upload KEY REPO <ticket-dir>/delivery/evidence/SHOT.png...
```

Uploads each file to the project (`glab api projects/:id/uploads`) and records its URL as the
`mr_url` of the evidence artefact with that path. Render the reports again afterwards
(`verification-report`) and re-run `open` so the body carries the images.

## 4. Fix loop

One round:

1. `uv run --script <dir>/scripts/mr_feedback.py KEY REPO` prints the unresolved threads the
   profile's review bot opened, the bot's latest summary, the count of open human threads, and
   each failed job of the head pipeline (allowed failures excluded) with its log tail.
2. Fix what is inside the ticket's scope, with a test first. A bot finding outside the scope,
   or one you judge wrong, gets a reply with the reason instead of a change.
3. Reply on each bot thread naming the commit that addresses it, and resolve it; human threads
   are reported to the user, never resolved by the session.
4. Commit and push (main session), then count the round:
   `state.py fix-round KEY`. It refuses past the profile's `max_fix_rounds`.

Stop after the limit, after a round that closed nothing, or when a fix undoes an earlier one,
and report each open finding with its evidence and a recommended decision.

## 5. After merge

When verification on dev runs after the MR merged, render the post-merge section
(`render_report.py render ... --phase post-merge`), append it with `open ... --report
report.mr.md --report report.mr.post-merge.md`, and post the same text as a comment:

```bash
glab mr note create IID -R GROUP/PROJECT --unique --resolvable=false -m "$(cat report.mr.post-merge.md)"
```

## Exit status

`mr_open.py`: 0 done, 2 profile, ticket, state, input or glab error, 3 reviewer not chosen.
`mr_feedback.py`: 0 done, 2 on any error. Both print JSON on success.
