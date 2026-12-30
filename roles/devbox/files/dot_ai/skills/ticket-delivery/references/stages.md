# Stage procedures

`<dir>` is the `ticket-delivery` skill directory, `<skills>` its parent, `<delivery>` the run's
`<ticket-dir>/delivery/`. Each section ends with what the session records before it asks
`stage_next.py` again.

## S1 intake

1. Read the ticket with the Atlassian MCP (`getJiraIssue`; reads need no gate) and the vault
   note. List the acceptance criteria as the ticket states them; a criterion the ticket implies
   but does not state is a question for G1, not an assumption.
2. Write `<delivery>/plan.md`: the criteria, the repositories the ticket changes, the merge
   order (`profile_load.py merge-order REPO...`, or the ticket's own order with the reason), and
   what stays out of scope.
3. Copy `<dir>/templates/scenarios.yaml` to `<delivery>/scenarios.yaml` and replace the examples:
   one scenario per check that proves a criterion, with `criterion`, `method` (api-tool,
   browser, integration-tests, cluster-check), `evidence`, and `needs` (gpu, real-idp,
   multi-node, data) or a `phase` pin. `repos` lists the repositories.
4. Place the scenarios: `uv run --script <skills>/cluster-verify/scripts/target_select.py
   <delivery>/scenarios.yaml`. A scenario no target serves goes under "Not checked" with the
   reason and is said so at G1.
5. **G1.** Show the plan and the test plan as one table (scenario, criterion, needs, target,
   phase, method, evidence file) and the repositories touched. Stop. On the user's go:
   `state.py gate KEY G1 --approve`.

## S2 implement

1. Per repository, the same branch name everywhere, `<KEY>_<slug>` (flat, no `/`):
   `fish -c 'proj wt add <KEY>_<slug>'` in the repository's base checkout. It writes under
   `.git/worktrees`, which the sandbox keeps read-only: run it with the sandbox bypass.
2. Where `/techne-implement` and `/techne-review` are deployed, run them in each worktree with
   `plan.md` as the implementation plan: they own the agent routing, the test writer, the
   review-fix loop and the commit per agent run. Skip steps 3 to 5 for that repository; their
   "open the PR/MR" step waits for S6.
3. Otherwise implement with `superpowers:test-driven-development` through subagents: one
   engineer run per repository, then a review run. Brief each with the ticket, the criteria it
   serves, the worktree, branch and commit, and the scope from `plan.md`; nothing else goes in
   the brief.
4. Run each repository's own local checks (its `CLAUDE.md` names them).
5. The main session commits each agent run's files as its own commit with the `Agent-Run`
   trailer (`commit-and-pr-text`) and pushes the branch.
6. Record: `state.py repo KEY REPO --worktree DIR --branch BRANCH --head-sha SHA`.

## S3 deploy

1. `stage_next.py` names the target, the repositories with their head commits, and the deploy
   skill from the profile (`targets.<name>.deploy_skill`). Load that skill and follow it; it owns
   the preflight, the order of the steps and the guards of its cluster.
2. Deploy only what `stage_next.py` lists: a repository without a workload on the target is not
   deployed there.
3. Record: `state.py deployed KEY TARGET REPO=SHA...` with the commits the deploy built. A new
   push to a repository afterwards makes the deploy stale, and `stage_next.py` asks for it again.

## S4 verify before merge

1. Rollout: `rollout_check.py --target TARGET --repo REPO=SHA --tag WORKLOAD=TAG ...
   --out <delivery>/evidence/rollout-TARGET.json`, then merge it with `evidence_merge.py add
   ... --fragment ... --ticket KEY`.
2. Each listed scenario by its method, through one validation subagent per method when the
   checks are not trivial (briefed with the exact code state, the target and its hosts, the
   read-only actions it may take, and the expected result per criterion):
   - **api-tool**: the ticket's scenario tool in the changed repository at
     `ai/tools/verify/<key>-<slug>/` (`cluster-verify` template), tokens from the profile's
     `recipes_skill`.
   - **browser**: the Playwright MCP; screenshots without a `filename`, copied into
     `<delivery>/evidence/` with `cluster-verify`'s `collect_screenshot.py`.
   - **integration-tests**: the subset the recipes skill maps to the changed files.
   - **cluster-check**: `kubectl get/describe/logs` through the pinned context only.
3. Merge every result: `evidence_merge.py add <delivery>/evidence/evidence.json --lines FILE
   --environment TARGET`. It records each status in the run state; nothing else to record.
4. A FAIL stops the run before the MRs: `state.py set-stage KEY S2 --reason "<scenario> failed:
   <observed>"`, fix, deploy and verify again. BLOCKED goes on.

## S5 render

`render_report.py render <delivery>/evidence/evidence.json --out-dir <delivery>`, then the
`jira-text` checker on both reports. Upload screenshots before the final render
(`mr_open.py upload`), so the MR body carries them; until the MRs exist the screenshots stay out
with a warning, and S6 renders again after uploading.

## S6 MRs (gate G2)

1. Write each repository's description into `<delivery>/mr/<REPO>.description.md`
   (`commit-and-pr-text`; `jira-text` when it links Jira).
2. Show the drafts: `mr_open.py open KEY REPO --title ... --description-file ... --report
   <delivery>/report.mr.md --dry-run --offline` for every repository in merge order.
3. **G2.** Ask one question, who reviews, with the profile's `forge.reviewer.default` preselected
   by name and login. The assignee (the user) and auto-merge are not asked. Stop. On the answer:
   `state.py gate KEY G2 --reviewer LOGIN`.
4. Open in merge order without `--dry-run`; `mr_open.py` records iid, URL, head and auto-merge
   state. Upload the screenshots, render, and run `open` again so the body carries them.

## S7 review until merge

One round per `feedback-round` (the `mr-delivery` fix loop): `mr_feedback.py KEY REPO` for each
listed MR, fix what is inside the ticket's scope with a test first, reply to and resolve each bot
thread naming the commit, report human threads to the user, commit and push, then `state.py
fix-round KEY`. A round with nothing to fix records nothing; check each MR's state
(`glab mr view IID -R PATH --output json`), record merged ones with `state.py repo KEY REPO
--merged`, and stop with a wait. After `max_fix_rounds`, report each open finding with its
evidence and a recommendation.

## S8 after merge (gate G3)

1. **Post-merge verification**, when the plan has post-merge scenarios, on the post-merge target
   (read-only; its own CD deploys):
   1. The merge commit of each MR (`merge_commit_sha`, or `squash_commit_sha`).
   2. `wait_for_deploy.py --target T --repo REPO=SHA... --out <delivery>/evidence/cd-wait.json`,
      merged as a fragment; a timeout is a BLOCKED `cd-wait`, retried by a later session.
   3. `rollout_check.py --target T ... --out <delivery>/evidence/rollout-T.json`, merged.
   4. GPU scenarios: `gpu_probe.py` first; exit 4 writes the BLOCKED line, which is merged.
   5. The scenarios as in S4, merged.
   6. Render all reports again, and `--phase post-merge` for `report.mr.post-merge.md`.
   7. Append it to each MR (`mr_open.py open ... --report report.mr.md --report
      report.mr.post-merge.md`) and post it as an MR comment (`mr-delivery` section 5), then
      `state.py step KEY post-merge-posted`.
2. **G3.** `tracker_payload.py draft KEY --session-id ${CLAUDE_SESSION_ID}`, show both drafts in
   the artefact language with the chat around them in the chat language, say that they are
   posted only after the publish word, and stop. Do not ask for the word.
3. After the hook reports "Publish approval recorded": `tracker_payload.py payloads KEY`, make
   the calls in order, then `tracker_payload.py published KEY`.

## S9 close

1. `next_session.py render KEY` and `state.py step KEY final-report`.
2. The final message to the user, in the chat language: what was verified and where (by
   environment and commit), the MR links, the ticket link and its new status, where the
   evidence is (`<delivery>/evidence/`), each BLOCKED scenario with its reason and how to retry
   it, each proposal outside the scope, and that acceptance is theirs.
3. The note's `## Next step`: what the user accepts, or what a retry needs.
