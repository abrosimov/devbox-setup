---
name: cluster-verify
description: >
  Verifies a change on a Kubernetes cluster target from the delivery profile, read-only, and
  writes the evidence the verification-report skill renders into the MR and the tracker. Picks
  local (before merge) or dev (after merge) per scenario from what it needs (gpu, real-idp,
  multi-node, data); waits for continuous delivery to roll a merged commit out; checks helm
  status, image tag and digest, rollout, pod readiness, restarts and health probes; probes free
  GPUs and marks a GPU scenario BLOCKED when none is free; merges per-ticket scenario tools and
  browser screenshots into evidence.json. Use when a ticket must be verified on a cluster,
  after an auto-merged MR to check dev, or when the user asks whether something is deployed and
  healthy there. Also use for one quick check, as it pins the kube context and refuses writes.
problem: "Cluster checks ran against whatever kube context was current, wrote to shared clusters, guessed which image was deployed, and left GPU shortages recorded as failures."
related: [delivery-profile, verification-report, ticket-delivery, mr-delivery, mcp-playwright, response-templates]
---

# Cluster verification

`<dir>` is the directory of this `SKILL.md` (`${CLAUDE_SKILL_DIR}` in Claude Code). Every
script reads the target from the delivery profile (`targets.<name>` in `delivery-profile`) and
prints its usage with `--help`. In a delivery run the evidence lives in
`<ticket-dir>/delivery/evidence/evidence.json`, beside its screenshots and fragments.

## Rules that hold for every target

- **Read-only.** The scripts send only `kubectl get/describe/logs/port-forward`,
  `kubectl config view`, `helm status/list/history/get`, forge reads through glab and HTTP GETs;
  any other verb is refused before a process starts. A scenario tool sends only the calls its
  ticket's test plan defines. Deploying is another skill's job, and only to a `read-write`
  target (the local one); dev is deployed by its own CD after merge.
- **Pinned context.** Every call carries the target's `--kubeconfig` and `--context`; the context
  must exist and point at the profile's `api_server`, or the script stops (exit 2). The machine's
  current context is never used. A cluster not in the profile cannot be addressed, so prod and
  customer clusters stay out of reach.
- **BLOCKED is not FAIL.** No GPU free, CD not finished in time, a cluster or endpoint that cannot
  be reached: the scenario is BLOCKED with the reason and is retried later. FAIL means the
  criterion was checked and not met.

## Choose where each scenario runs

Write the ticket's scenarios to `<ticket-dir>/delivery/scenarios.yaml`:

```yaml
scenarios:
  - id: anonymous-refused        # kebab-case, becomes the evidence scenario id
  - id: gpu-deployment
    needs: [gpu]                 # gpu, real-idp, multi-node, data
    gpus: 1
  - id: cd-config
    phase: post-merge            # optional pin
```

In a delivery run the same file is the ticket's whole test plan (`repos`, and per scenario
`criterion`, `method`, `evidence`): see `ticket-delivery`'s `templates/scenarios.yaml`.

`uv run --script <dir>/scripts/target_select.py <scenarios.yaml>` prints, per scenario, the
target and phase: the first pre-merge target that offers every need, else a post-merge one.
A target with `gpu-maybe` takes GPU scenarios only after `gpu_probe.py`; a scenario no target can
serve exits 3 and goes under "Not checked" with the reason.

## Before merge (local target)

1. Deploy the worktree's build with the skill the profile names in `targets.<name>.deploy_skill`.
2. `rollout_check.py --target local --repo REPO=SHA --tag WORKLOAD=TAG... --out delivery/evidence/rollout-local.json`
   (local images carry no tag template, so pass the deployed tag per workload).
3. Run the scenario tools, merge, render (below).

## After merge (dev target)

1. Find the merge commit of each MR (`merge_commit_sha`, or `squash_commit_sha` when squashed).
2. `wait_for_deploy.py --target dev --repo REPO=SHA... --out delivery/evidence/cd-wait.json`:
   polls the forge for the commit's default-branch pipeline and the workloads until each runs
   the tag its `tag_template` gives (or a newer build of the branch) with the rollout finished.
   Timeout and interval come from `targets.dev.cd_wait` (default 40 minutes, 60 s). A timeout or
   a failed pipeline exits 4 with a BLOCKED `cd-wait` scenario.
3. `rollout_check.py --target dev --repo REPO=SHA... --out delivery/evidence/rollout-dev.json`.
4. GPU scenarios: `gpu_probe.py --target dev --need N --scenario-id ID --title T --criterion C
   --line-out delivery/evidence/gpu.jsonl` first. Exit 0: run the scenario. Exit 4: the BLOCKED
   line is written; merge it and record it with `state.py scenario KEY ID BLOCKED` for a retry.
5. Run the scenario tools, merge, render with `--phase post-merge`.

`build_tags.py tag --target T --repo REPO=SHA` prints the expected tag of each workload;
`build_tags.py sha --target T --repo REPO --tag TAG` answers which commit a running tag is.

## What rollout_check.py writes

| Scenario | PASS when | WARN | FAIL |
| --- | --- | --- | --- |
| `helm-<release>-<env>` | the release status is `deployed` | | any other status |
| `rollout-<workload>-<env>` | the container runs the expected tag (and digest, with `--digest`), the rollout finished, every pod is ready, no new restarts | a newer build than expected, restarts since `--restarts-baseline`, no build found | another tag, rollout unfinished, a pod not ready, wrong digest |
| `probes-<workload>-<env>` | every httpGet probe of the container and the profile's `probe_paths` answer 2xx on a ready pod | | a non-2xx answer |

`<env>` is the evidence environment id (`--environment-id`, else the target name), so a rollout
checked on local before merge and on dev after it stay two scenarios of the same evidence file.

Probes go through `kubectl port-forward` by default, `--probes ingress` uses the target's public
host, `--probes none` lists them under "Not checked". Unreadable parts are BLOCKED. Exit 1 on a
FAIL, 4 on a BLOCKED, 0 otherwise. `--save-restarts FILE` keeps the counts for the next run's
`--restarts-baseline`.

## Scenario tools of a ticket

Each ticket's own checks are a tool in the changed repository at
`ai/tools/verify/<key>-<slug>/` (`main.py`, `test_main.py`, `tool.json`; the `ai/tools`
conventions of `response-templates` apply). Start from `<dir>/templates/scenario-tool/`: copy
`main.py`, `tool.json` and `test_main.py.template` as `test_main.py`, then replace `SCENARIOS`.

The contract: stdout carries one JSON line per scenario (`id`, `title`, `criterion`, `status`,
`observed` or, for BLOCKED, `reason`, optional `action`, `expected`, `artefacts`, `details`),
everything else goes to stderr. `observed` is one or two past-tense sentences of seen values in
backticks. Merge the lines:

```bash
uv run main.py --base-url URL --token-env TOKEN > delivery/evidence/<key>-<target>.jsonl
uv run --script <dir>/scripts/evidence_merge.py add delivery/evidence/evidence.json \
  --lines delivery/evidence/<key>-<target>.jsonl --environment <target>
```

Fragments from the scripts merge with `--fragment FILE` (the first one also takes `--ticket KEY`).
A scenario or environment with an id already present is replaced, so a rerun overwrites its
earlier result. When the evidence file sits in a delivery run (`delivery/evidence/` beside
`state.yaml`), each merged status is also recorded in the run state, which is how
`ticket-delivery` knows what is still to verify. Then render with the `verification-report`
skill.

## Browser checks

Use the Playwright MCP (`mcp-playwright`). It runs in Docker with `--ignore-https-errors`, for
the local cluster's names `--add-host` entries that point at the host's ingress, and
`--output-dir` on a volume mounted from `~/.cache/playwright-mcp-output` on the host.

1. Navigate, act, and prefer `browser_snapshot` for what the page holds.
2. Take a screenshot only where it shows the result better than a sentence, **without a
   `filename`**: the server then names it `page-<timestamp>.png` in its output directory, which
   is the host directory above. An explicit name is resolved against the server's workspace
   root inside the container, not the output directory, and the file is lost with it.
3. Copy it into the evidence at once, under the name the evidence will use:
   `uv run --script <dir>/scripts/collect_screenshot.py 03-workspace-list.png --into <ticket-dir>/delivery/evidence`
   (the newest image, refused when it is older than ten minutes).
4. Reference it from the scenario line: `"artefacts": [{"kind": "screenshot", "path": "03-workspace-list.png", "caption": "Workspace list after the change"}]`.
   `mr-delivery` uploads it and records `mr_url`; the tracker attachment is recorded as
   `jira_attachment`.

## Workplace recipes

How to get tokens, map them to a repository's integration tests and reach a workplace's
clusters belongs in a private overlay skill next to the workplace's profile, not here.
