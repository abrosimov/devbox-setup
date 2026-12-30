#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Decide the next action of a ticket delivery run from what is on disk; changes nothing.

  stage_next.py KEY [--delivery-dir DIR] [--profile NAME]

Reads ``<ticket-dir>/delivery/``: ``state.yaml``, the test plan ``scenarios.yaml`` (placed on
targets by cluster-verify's target_select), ``plan.md``, the evidence and reports, and the
publish gate. Prints one JSON object:

  kind        run (do the action, then ask again), gate (show what the gate needs and stop),
              wait (nothing to do until something outside the session happens), blocked (the
              run cannot go on: the detail says why), done
  action      what to do: intake, approve-plan, implement, deploy, verify-pre-merge, render,
              choose-reviewer, open-mrs, feedback-round, verify-post-merge, tracker-draft,
              await-publish-word, tracker-publish, final-report, advance, ...
  advance_to  for action advance: the stage to pass to ``state.py advance``; never a stage
              whose gate is still closed
  skill       the skill that does the action, when there is one
  items       what the action is about: missing files, repositories, scenario ids

``--delivery-dir`` reads that directory instead of finding the ticket note, for a dry run over
a copy. Exit status: 0 with a decision, 2 on a profile, ticket or state error.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Final, Literal

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "tracker-delivery", "cluster-verify"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import publish_gate  # noqa: E402  # WHY: the sibling skills' directories join the path first
import state as st  # noqa: E402  # WHY: as above
import target_select  # noqa: E402  # WHY: as above
from profile_load import DeliveryProfile, ProfileError, load_profile  # noqa: E402  # WHY: as above
from pydantic import BaseModel, ConfigDict, ValidationError  # noqa: E402  # WHY: as above
from ticket_dir import TicketDirError  # noqa: E402  # WHY: as above

if TYPE_CHECKING:
    from collections.abc import Callable

    from target_select import Placement, Plan

Kind = Literal["run", "gate", "wait", "blocked", "done"]
GateId = Literal["G1", "G2", "G3"]
Phase = Literal["pre-merge", "post-merge"]
PLAN_FILE: Final[str] = "plan.md"
SCENARIOS_FILE: Final[str] = "scenarios.yaml"
EVIDENCE: Final[str] = "evidence/evidence.json"
REPORTS: Final[tuple[str, ...]] = ("report.mr.md", "report.jira.md")
POST_MERGE_REPORT: Final[str] = "report.mr.post-merge.md"
NEXT_SESSION: Final[str] = "next-session.md"
CD_WAIT: Final[str] = "cd-wait"


class NextAction(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    ticket: str
    stage: st.StageId
    stage_title: str
    kind: Kind
    action: str
    detail: str
    gate: GateId | None = None
    advance_to: st.StageId | None = None
    skill: str | None = None
    items: tuple[str, ...] = ()


class _Run:
    """What one decision reads: the profile, the state, the plan and the delivery directory."""

    def __init__(self, profile: DeliveryProfile, run: st.RunState, delivery: Path) -> None:
        self.profile = profile
        self.run = run
        self.delivery = delivery
        self.plan: Plan | None = None
        self.plan_error: str | None = None
        self.placements: list[Placement] = []
        if (delivery / SCENARIOS_FILE).is_file():
            try:
                self.plan = target_select.load_plan(delivery / SCENARIOS_FILE)
                self.placements = target_select.select(profile, self.plan)
            except target_select.PlanError as err:
                self.plan_error = str(err)

    def action(
        self,
        kind: Kind,
        action: str,
        detail: str,
        *,
        gate: GateId | None = None,
        advance_to: st.StageId | None = None,
        skill: str | None = None,
        items: tuple[str, ...] = (),
    ) -> NextAction:
        return NextAction(
            ticket=self.run.ticket,
            stage=self.run.stage,
            stage_title=st.STAGES[self.run.stage],
            kind=kind,
            action=action,
            detail=detail,
            gate=gate,
            advance_to=advance_to,
            skill=skill,
            items=items,
        )

    def advance(self, detail: str) -> NextAction:
        """Pass to the next stage. Callers stop at a closed gate first; this re-checks it."""
        target = st.STAGE_IDS[st.STAGE_IDS.index(self.run.stage) + 1]
        blocking = st.gate_blocking(self.run, self.delivery, target)
        if blocking is not None:
            return self.action("blocked", "gate-closed", blocking)
        return self.action("run", "advance", detail, advance_to=target)

    @property
    def repos(self) -> tuple[str, ...]:
        return self.plan.repos if self.plan else ()

    def repo(self, name: str) -> st.RepoState:
        return self.run.repos.get(name, st.RepoState())

    def ids(self, phase: Phase) -> list[str]:
        return [p.id for p in self.placements if p.phase == phase and p.target is not None]

    def targets(self, phase: Phase) -> list[str]:
        return sorted(
            {p.target for p in self.placements if p.phase == phase and p.target is not None}
        )

    def missing_results(self, phase: Phase) -> list[str]:
        return [sid for sid in self.ids(phase) if sid not in self.run.scenarios]

    def missing_rollouts(self, phase: Phase) -> list[str]:
        names = [f"evidence/rollout-{target}.json" for target in self.targets(phase)]
        return [name for name in names if not (self.delivery / name).is_file()]

    def newer(self, name: str, than: str) -> bool:
        path, reference = self.delivery / name, self.delivery / than
        if not path.is_file():
            return False
        return not reference.is_file() or path.stat().st_mtime >= reference.stat().st_mtime

    def unmerged(self) -> tuple[str, ...]:
        return tuple(repo for repo in self.repos if not self.repo(repo).merged)


def _intake(r: _Run) -> NextAction:
    missing = [name for name in (PLAN_FILE, SCENARIOS_FILE) if not (r.delivery / name).is_file()]
    if missing:
        return r.action(
            "run",
            "intake",
            "Read the ticket and its acceptance criteria, write plan.md and the test plan "
            "scenarios.yaml from templates/scenarios.yaml, then show the plan for G1.",
            items=tuple(missing),
        )
    if r.plan is None:
        return r.action("blocked", "fix-plan", f"scenarios.yaml does not load: {r.plan_error}")
    unknown = tuple(repo for repo in r.plan.repos if repo not in r.profile.repos)
    if unknown:
        listed = ", ".join(unknown)
        return r.action(
            "blocked",
            "fix-plan",
            f"scenarios.yaml names repositories the profile lacks: {listed}",
            items=unknown,
        )
    if not r.plan.repos:
        return r.action(
            "blocked", "fix-plan", "scenarios.yaml must name the repositories the ticket changes"
        )
    if st.gate_blocking(r.run, r.delivery, "S2") is not None:
        return r.action(
            "gate",
            "approve-plan",
            "Show plan.md and the test plan table, then stop; record the user's go with "
            "`state.py gate KEY G1 --approve`.",
            gate="G1",
        )
    return r.advance("The plan is approved.")


def _implement(r: _Run) -> NextAction:
    missing = tuple(
        repo
        for repo in r.repos
        if not (r.repo(repo).worktree and r.repo(repo).branch and r.repo(repo).head_sha)
    )
    if missing:
        return r.action(
            "run",
            "implement",
            "For each repository: `proj wt add KEY_<slug>` (one branch name everywhere), tests "
            "first, review by subagents, local tests; the main session commits each agent run "
            "and pushes, then `state.py repo KEY REPO --worktree W --branch B --head-sha SHA`.",
            skill="superpowers:test-driven-development",
            items=missing,
        )
    branches = tuple(sorted({r.repo(repo).branch or "" for repo in r.repos}))
    if len(branches) > 1:
        return r.action(
            "blocked",
            "branch-mismatch",
            "The repositories of one ticket share one branch name; rename the odd ones.",
            items=branches,
        )
    return r.advance("Every repository is implemented and pushed.")


def _deploy(r: _Run) -> NextAction:
    targets = r.targets("pre-merge")
    for name in targets:
        target = r.profile.target(name)
        if target.access != "read-write":
            continue
        deployment = r.run.deployments.get(name)
        current = deployment.repos if deployment else {}
        stale = tuple(
            f"{name}: {repo}={r.repo(repo).head_sha}"
            for repo in r.repos
            if repo in target.workloads and current.get(repo) != r.repo(repo).head_sha
        )
        if not stale:
            continue
        if target.deploy_skill is None:
            return r.action(
                "blocked",
                "no-deploy-skill",
                f"targets.{name}.deploy_skill is not set in the profile: no skill deploys it",
                items=stale,
            )
        return r.action(
            "run",
            "deploy",
            f"Deploy the worktrees to {name} with the profile's deploy skill, then "
            f"`state.py deployed KEY {name} REPO=SHA...`.",
            skill=target.deploy_skill,
            items=stale,
        )
    if not targets:
        return r.advance("No scenario runs before merge: nothing to deploy.")
    return r.advance("The pre-merge targets run the branches' head commits.")


def _verify_pre_merge(r: _Run) -> NextAction:
    missing = (*r.missing_rollouts("pre-merge"), *r.missing_results("pre-merge"))
    if missing:
        recipes = (
            f", with the recipes of {r.profile.recipes_skill}" if r.profile.recipes_skill else ""
        )
        return r.action(
            "run",
            "verify-pre-merge",
            "Run rollout_check.py per pre-merge target, then each scenario by its method "
            f"(scenario tool, Playwright, integration tests){recipes}; merge every result with "
            "evidence_merge.py, which records it in the run.",
            skill="cluster-verify",
            items=missing,
        )
    failed = tuple(sid for sid in r.ids("pre-merge") if r.run.scenarios.get(sid) == "FAIL")
    if failed:
        return r.action(
            "blocked",
            "fix-failures",
            "A criterion was checked and not met: go back with `state.py set-stage KEY S2 "
            "--reason ...`, fix it, then deploy and verify again.",
            items=failed,
        )
    return r.advance("Every pre-merge scenario has a result.")


def _render(r: _Run) -> NextAction:
    if not (r.delivery / EVIDENCE).is_file():
        if not r.ids("pre-merge"):
            return r.advance("No pre-merge evidence: the MRs carry no verification section yet.")
        return r.action(
            "blocked",
            "no-evidence",
            "Scenario results are recorded but evidence/evidence.json is missing: merge them "
            "again with evidence_merge.py.",
        )
    stale = tuple(name for name in REPORTS if not r.newer(name, EVIDENCE))
    if stale:
        return r.action(
            "run",
            "render",
            "Render the reports from evidence/evidence.json into the delivery directory.",
            skill="verification-report",
            items=stale,
        )
    return r.advance("The reports match the evidence.")


def _open_mrs(r: _Run) -> NextAction:
    order = tuple(r.profile.merge_order(list(r.repos)))
    if st.gate_blocking(r.run, r.delivery, "S7") is not None:
        reviewer = r.profile.forge.reviewer
        suggestion = f"{reviewer.default_name or reviewer.default} ({reviewer.default})"
        return r.action(
            "gate",
            "choose-reviewer",
            "Show the MR drafts of every repository (`mr_open.py open ... --dry-run --offline`) "
            f"and ask one question, who reviews, with {suggestion} preselected; record the "
            "answer with `state.py gate KEY G2 --reviewer LOGIN`.",
            gate="G2",
            skill="mr-delivery",
            items=order,
        )
    unopened = tuple(repo for repo in order if r.repo(repo).mr_iid is None)
    if unopened:
        return r.action(
            "run",
            "open-mrs",
            "Open the MRs in merge order with the reviewer of G2, the user as assignee and "
            "auto-merge on.",
            skill="mr-delivery",
            items=unopened,
        )
    return r.advance("Every repository has its MR.")


def _feedback(r: _Run) -> NextAction:
    open_repos = r.unmerged()
    if not open_repos:
        return r.advance("Every MR is merged.")
    deferred = tuple(
        repo
        for repo in r.profile.merge_order(list(open_repos))
        if r.repo(repo).auto_merge == "deferred"
        and all(r.repo(dep).merged for dep in r.profile.repo(repo).merge_after if dep in r.repos)
    )
    if deferred:
        return r.action(
            "run",
            "enable-auto-merge",
            "A predecessor merged: run `mr_open.py open` again for these to turn auto-merge on.",
            skill="mr-delivery",
            items=deferred,
        )
    limit = r.profile.forge.max_fix_rounds
    if r.run.fix_rounds >= limit:
        return r.action(
            "wait",
            "fix-limit-reached",
            f"{r.run.fix_rounds} of {limit} fix rounds are used: report each open finding with "
            "its evidence and a recommendation, then wait for the merge.",
            items=open_repos,
        )
    return r.action(
        "run",
        "feedback-round",
        f"Fix round {r.run.fix_rounds + 1} of {limit}: `mr_feedback.py KEY REPO` per open MR, "
        "fix in scope with a test first, reply to and resolve the bot threads, push, then "
        "`state.py fix-round KEY`. With nothing to fix, record merged MRs "
        "(`state.py repo KEY REPO --merged`) and stop until the review ends.",
        skill="mr-delivery",
        items=open_repos,
    )


def _post_merge(r: _Run) -> NextAction | None:
    if not r.ids("post-merge"):
        return None
    missing = (
        *([CD_WAIT] if CD_WAIT not in r.run.scenarios else []),
        *r.missing_rollouts("post-merge"),
        *r.missing_results("post-merge"),
    )
    if missing:
        return r.action(
            "run",
            "verify-post-merge",
            "wait_for_deploy.py for the merge commits, rollout_check.py, gpu_probe.py before a "
            "GPU scenario (BLOCKED when none is free), then the scenarios; merge each result "
            "with evidence_merge.py.",
            skill="cluster-verify",
            items=missing,
        )
    if not r.newer(POST_MERGE_REPORT, EVIDENCE):
        return r.action(
            "run",
            "render-post-merge",
            "Render the reports again, and with `--phase post-merge` the post-merge section.",
            skill="verification-report",
            items=(POST_MERGE_REPORT, *REPORTS),
        )
    if "post-merge-posted" not in r.run.steps:
        return r.action(
            "run",
            "post-merge-to-mr",
            "Append the post-merge section to each MR description and post it as an MR "
            "comment, then `state.py step KEY post-merge-posted`.",
            skill="mr-delivery",
            items=r.repos,
        )
    return None


def _tracker(r: _Run) -> NextAction:
    unmerged = r.unmerged()
    if unmerged:
        return r.action(
            "wait",
            "await-merge",
            "The tracker stage starts once every MR is merged.",
            items=unmerged,
        )
    verification = _post_merge(r)
    if verification is not None:
        return verification
    status = publish_gate.gate_status(r.delivery)
    if status in ("not-drafted", "stale"):
        return r.action(
            "gate",
            "tracker-draft",
            "Draft the Test Steps and the comment (`tracker_payload.py draft`), show them and "
            "stop: they are posted only after the publish word, which is never asked for.",
            gate="G3",
            skill="tracker-delivery",
        )
    if status == "awaiting":
        return r.action(
            "gate",
            "await-publish-word",
            "The drafts are shown and wait for the publish word; the hook denies every write "
            "to the ticket until then.",
            gate="G3",
            skill="tracker-delivery",
        )
    if status == "approved":
        return r.action(
            "run",
            "tracker-publish",
            "Post the screenshots, Test Steps, comment and transition (`tracker_payload.py "
            "payloads KEY`), then `tracker_payload.py published KEY`.",
            skill="tracker-delivery",
        )
    return r.advance("The tracker drafts are published.")


def _close(r: _Run) -> NextAction:
    if "final-report" not in r.run.steps or not (r.delivery / NEXT_SESSION).is_file():
        blocked = tuple(
            sorted(sid for sid, status in r.run.scenarios.items() if status == "BLOCKED")
        )
        return r.action(
            "run",
            "final-report",
            "Write next-session.md (`next_session.py render KEY`), give the user the acceptance "
            "report (what was verified where, MR and tracker links, evidence, blocked items), "
            "then `state.py step KEY final-report`.",
            items=blocked,
        )
    return r.action("done", "accept", "The run is complete; acceptance is the user's.")


STAGE_DECISIONS: Final[dict[st.StageId, Callable[[_Run], NextAction]]] = {
    "S1": _intake,
    "S2": _implement,
    "S3": _deploy,
    "S4": _verify_pre_merge,
    "S5": _render,
    "S6": _open_mrs,
    "S7": _feedback,
    "S8": _tracker,
    "S9": _close,
}


def decide(profile: DeliveryProfile, run: st.RunState, delivery: Path) -> NextAction:
    return STAGE_DECISIONS[run.stage](_Run(profile, run, delivery))


def load_run(delivery: Path, key: str) -> st.RunState:
    run = st.load_state(delivery)
    if run.ticket != key:
        msg = f"{delivery} holds the run of {run.ticket}, not {key}"
        raise st.StateError(msg)
    return run


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("key")
    parser.add_argument("--delivery-dir", type=Path)
    parser.add_argument("--profile")
    args = parser.parse_args(argv)
    try:
        profile = load_profile(args.profile)
        delivery = args.delivery_dir or st.delivery_dir(profile, args.key)
        run = load_run(delivery, args.key)
        print(decide(profile, run, delivery).model_dump_json(indent=2, exclude_none=True))
    except (ProfileError, TicketDirError, st.StateError, ValidationError) as err:
        print(err, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
