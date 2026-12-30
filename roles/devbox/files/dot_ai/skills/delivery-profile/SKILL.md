---
name: delivery-profile
description: >
  The per-workplace delivery profile (~/.config/delivery/profiles/<name>.yaml) and its loader:
  chat and artefact languages, the publish word, vault and checkout paths, forge settings
  (assignee, reviewer suggestion, auto-merge, review bot, fix-round limit), tracker fields and
  transitions, repositories with their merge order, and cluster targets. Use when a delivery
  skill needs one of these values, when adding a repository or changing a value in a profile,
  or when a profile fails to load. Also use instead of hard-coding a vault path, a Jira field id
  or a reviewer login, as the profile is the single source for them.
problem: "Workplace facts (vault path, Jira field ids, reviewer, merge order of repositories) were hard-coded in several skills and drifted apart."
related: [ticket-delivery, mr-delivery, tracker-delivery, verification-report, cluster-verify, schema-first-pydantic]
---

# Delivery profile

One YAML file per workplace holds every value the delivery skills must not guess. The schema
and the only parser are `scripts/profile_load.py` (pydantic models); a complete example is
`scripts/testdata/acme.yaml`.

## Where profiles live

- `~/.config/delivery/profiles/<name>.yaml`; `$DELIVERY_PROFILE_DIR` overrides the directory.
- The profile used is the one named by `--profile`, else `$DELIVERY_PROFILE`, else the only
  file in the directory. Two files and no name is an error, not a guess.
- A workplace profile is private: keep it out of shared repositories (the devbox keeps it in its
  gitignored local overlay). The skills themselves stay free of workplace names.

## Reading values

`<dir>` is the directory of this `SKILL.md` (`${CLAUDE_SKILL_DIR}` in Claude Code).

```bash
uv run --script <dir>/scripts/profile_load.py get paths.vault          # expanded path
uv run --script <dir>/scripts/profile_load.py get tracker.fields.test_steps
uv run --script <dir>/scripts/profile_load.py get targets.dev.kubeconfig   # expanded path
uv run --script <dir>/scripts/profile_load.py merge-order REPO...      # one per line
uv run --script <dir>/scripts/profile_load.py show                     # whole profile, JSON
uv run --script <dir>/scripts/profile_load.py validate FILE            # before installing one
```

Scripts of the other delivery skills import `profile_load` from this directory, so they read
the same model. Exit status 2 means a missing, ambiguous or invalid profile, or an unknown key;
the message names the field.

## What the profile holds

| Section | Holds | Notes |
| --- | --- | --- |
| `language` | `chat`, `artefacts` | Chat replies in one, tracker and MR drafts in the other |
| `publish_word` | the exact word that releases tracker drafts | The publish-gate hook compares the whole message to it |
| `recipes_skill` | the workplace's own skill of cluster recipes (tokens, integration tests) | Optional; `ticket-delivery` loads it in the verify stages |
| `paths` | `projects_root`, `vault`, `ticket_search_roots`, `base_checkout`, `worktree` | `$VARS` expand from the environment, `{projects_root}`, `{repo}`, `{branch}` are filled in; an unset variable is an error |
| `forge` | host, CLI, assignee, reviewer suggestion, `auto_merge`, `merge_dependencies`, `review_bot`, `max_fix_rounds` | The reviewer is always asked; `default` is only the suggestion |
| `tracker` | site, cloud id, projects, field ids, transitions by target status, `publish_transition` | Transition names are recorded, but the call targets the status |
| `repos` | `forge_path`, `default_branch`, `merge_after` | `merge_after` edges must name known repos and form no cycle |
| `targets` | per cluster: `phase`, `access`, `kubeconfig`, `context`, `api_server`, `namespace`, `release`, `registry`, `hosts`, `capabilities`, `workloads` by repo (name, container, `tag_template`, probe paths), `cd_wait`, `gpu_probe`, `deploy_skill`, `deploy` | Where verification runs before and after merge (`cluster-verify`); `deploy_skill` and `deploy` are only for a `read-write` target: the skill that deploys it, and the commands that skill runs |

Ticket notes are found by searching `ticket_search_roots` for `<KEY>.md`, never by computing a
path: see the `ticket-delivery` skill.

## Changing a profile

1. Edit the source copy (the overlay), not the deployed one, which the next deploy overwrites.
2. Run `validate` on it and fix every reported field.
3. Record where a discovered value came from in a comment beside it (a ticket, an API read),
   so the next reader can check it again.
