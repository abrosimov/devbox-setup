#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Run state of a ticket delivery: ``<ticket-dir>/delivery/state.yaml``.

  init KEY                          create the run (the note must be a ticket folder)
  show KEY                          print the state as JSON, with G3 read from the publish gate
  advance KEY --to SN               move to the next stage; a gate may block it
  set-stage KEY SN --reason TEXT    go back to an earlier stage
  gate KEY G1 --approve [--note T]  record the user's approval of the plan
  gate KEY G2 --reviewer LOGIN      record the reviewer the user chose
  repo KEY NAME [--branch ...]      record a repository of the run (worktree, branch, MR, pipeline)
  fix-round KEY                     count one review-fix round; refused past the profile's limit
  scenario KEY ID STATUS            record a verification scenario's result

Gates: entering S3 needs G1 (plan approved), entering S6 needs G2 (reviewer chosen), entering S9
needs G3 (tracker drafts approved with the publish word and published). G3 is never set here:
the publish-gate hook records the approval and ``tracker_payload.py published`` the publication.

Exit status: 0 on success, 2 on a profile, ticket or state error, 3 when a gate, the stage order
or the fix-round limit refuses the step.
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Final, Literal, get_args

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "tracker-delivery"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import publish_gate  # noqa: E402  # WHY: the sibling skills' directories join the path first
import yaml  # noqa: E402  # WHY: kept with the imports above
from profile_load import DeliveryProfile, ProfileError, load_profile  # noqa: E402  # WHY: as above
from pydantic import (  # noqa: E402  # WHY: kept with the imports above
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeInt,
    PositiveInt,
    TypeAdapter,
    ValidationError,
)
from ticket_dir import TicketDirError, find_ticket  # noqa: E402  # WHY: as above

StageId = Literal["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"]
STAGE_IDS: Final[tuple[StageId, ...]] = get_args(StageId)
STAGE: Final[TypeAdapter[StageId]] = TypeAdapter(StageId)
STAGES: Final[dict[str, str]] = {
    "S1": "intake: read the ticket, find the note, start the run",
    "S2": "plan: write plan.md and get the user's approval (G1)",
    "S3": "implement: worktrees, tests first, commits",
    "S4": "verify before merge on the local cluster: evidence",
    "S5": "open the MRs: reviewer chosen by the user (G2), one MR per repo in merge order",
    "S6": "review-fix loop: bot threads and failed jobs, bounded rounds",
    "S7": "merge and verify after merge on dev: post-merge evidence",
    "S8": "tracker: drafts, publish word (G3), comment, Test Steps, transition",
    "S9": "close: next-session.md and the ticket note",
}
STATE_FILE: Final[str] = "state.yaml"
REFUSED_EXIT: Final[int] = 3
ScenarioStatus = Literal["PASS", "WARN", "FAIL", "BLOCKED"]
NonEmpty = Annotated[str, Field(min_length=1)]


class StateError(Exception):
    """The run state is missing or cannot be parsed."""


class RefusedError(Exception):
    """A gate, the stage order or a limit refuses the requested step."""


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PlanGate(_Model):
    status: Literal["pending", "approved"] = "pending"
    at: AwareDatetime | None = None
    note: str | None = None


class ReviewerGate(_Model):
    reviewer: str | None = None
    at: AwareDatetime | None = None


class Gates(_Model):
    G1: PlanGate = PlanGate()
    G2: ReviewerGate = ReviewerGate()


class Pipeline(_Model):
    id: PositiveInt
    status: NonEmpty


class RepoState(_Model):
    worktree: str | None = None
    branch: str | None = None
    mr_iid: PositiveInt | None = None
    mr_id: PositiveInt | None = None
    mr_url: str | None = None
    head_sha: str | None = None
    pipeline: Pipeline | None = None
    auto_merge: Literal["enabled", "deferred", "off"] | None = None
    merged: bool = False


class HistoryEntry(_Model):
    stage: StageId
    at: AwareDatetime
    note: str | None = None


class RunState(_Model):
    version: Literal[1] = 1
    ticket: NonEmpty
    profile: NonEmpty
    stage: StageId = "S1"
    gates: Gates = Gates()
    repos: dict[NonEmpty, RepoState] = {}
    fix_rounds: NonNegativeInt = 0
    scenarios: dict[NonEmpty, ScenarioStatus] = {}
    history: list[HistoryEntry] = []


class GatesView(Gates):
    G3: publish_gate.GateStatus


class RunView(_Model):
    """What ``show`` prints: the state plus the derived G3 status and the stage's title."""

    version: Literal[1]
    ticket: str
    profile: str
    stage: StageId
    stage_title: str
    gates: GatesView
    repos: dict[str, RepoState]
    fix_rounds: int
    scenarios: dict[str, ScenarioStatus]
    history: list[HistoryEntry]
    delivery_dir: str


def _now() -> datetime:
    return datetime.now(UTC)


def delivery_dir(profile: DeliveryProfile, key: str) -> Path:
    return find_ticket(profile, key).delivery_dir()


def state_path(delivery: Path) -> Path:
    return delivery / STATE_FILE


def load_state(delivery: Path) -> RunState:
    path = state_path(delivery)
    if not path.is_file():
        msg = f"{path} does not exist: run `state.py init` first"
        raise StateError(msg)
    try:
        return RunState.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (yaml.YAMLError, ValidationError) as err:
        msg = f"{path}: invalid run state: {err}"
        raise StateError(msg) from err


def save_state(delivery: Path, run: RunState) -> None:
    path = state_path(delivery)
    temporary = path.with_suffix(".yaml.tmp")
    text = yaml.safe_dump(run.model_dump(mode="json"), allow_unicode=True, sort_keys=False)
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def init(profile: DeliveryProfile, key: str) -> RunState:
    delivery = delivery_dir(profile, key)
    if state_path(delivery).is_file():
        return load_state(delivery)
    (delivery / "evidence").mkdir(parents=True, exist_ok=True)
    run = RunState(
        ticket=key,
        profile=profile.name,
        history=[HistoryEntry(stage="S1", at=_now(), note="run started")],
    )
    save_state(delivery, run)
    return run


def _guard(run: RunState, delivery: Path, target: StageId) -> None:
    if target == "S3" and run.gates.G1.status != "approved":
        msg = "G1 (plan approved) is pending: show plan.md and record the user's approval"
        raise RefusedError(msg)
    if target == "S6" and not run.gates.G2.reviewer:
        msg = "G2 (reviewer chosen) is pending: ask the user for the reviewer first"
        raise RefusedError(msg)
    if target == "S9":
        status = publish_gate.gate_status(delivery)
        if status != "published":
            msg = f"G3 (tracker drafts published) is {status}: publish after the publish word"
            raise RefusedError(msg)


def advance(run: RunState, delivery: Path, target: StageId) -> RunState:
    current = STAGE_IDS.index(run.stage)
    if STAGE_IDS.index(target) != current + 1:
        following = STAGE_IDS[current + 1] if current + 1 < len(STAGE_IDS) else "none"
        msg = f"the run is at {run.stage}: the next stage is {following}, not {target}"
        raise RefusedError(msg)
    _guard(run, delivery, target)
    run.stage = target
    run.history.append(HistoryEntry(stage=target, at=_now()))
    return run


def set_stage(run: RunState, target: StageId, reason: str) -> RunState:
    if STAGE_IDS.index(target) >= STAGE_IDS.index(run.stage):
        msg = f"set-stage only goes back: the run is at {run.stage}; use advance to go forward"
        raise RefusedError(msg)
    run.stage = target
    run.history.append(HistoryEntry(stage=target, at=_now(), note=reason))
    return run


def fix_round(run: RunState, limit: int) -> RunState:
    if run.fix_rounds >= limit:
        msg = (
            f"{run.fix_rounds} of {limit} review-fix rounds are used: stop and report the open "
            "findings instead of starting another round"
        )
        raise RefusedError(msg)
    run.fix_rounds += 1
    return run


def describe(run: RunState, delivery: Path) -> RunView:
    data = run.model_dump(mode="json")
    data["gates"]["G3"] = publish_gate.gate_status(delivery)
    data["stage_title"] = STAGES[run.stage]
    data["delivery_dir"] = str(delivery)
    return RunView.model_validate(data)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--profile", help="delivery profile name")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "show", "fix-round"):
        sub.add_parser(name).add_argument("key")
    adv = sub.add_parser("advance")
    adv.add_argument("key")
    adv.add_argument("--to", required=True, choices=STAGE_IDS)
    back = sub.add_parser("set-stage")
    back.add_argument("key")
    back.add_argument("stage", choices=STAGE_IDS)
    back.add_argument("--reason", required=True)
    gate = sub.add_parser("gate")
    gate.add_argument("key")
    gate.add_argument("gate", choices=("G1", "G2", "G3"))
    gate.add_argument("--approve", action="store_true")
    gate.add_argument("--note")
    gate.add_argument("--reviewer")
    repo = sub.add_parser("repo")
    repo.add_argument("key")
    repo.add_argument("name")
    for option in ("worktree", "branch", "mr-url", "head-sha"):
        repo.add_argument(f"--{option}")
    for option in ("mr-iid", "mr-id", "pipeline-id"):
        repo.add_argument(f"--{option}", type=int)
    repo.add_argument("--pipeline-status")
    repo.add_argument("--auto-merge", choices=("enabled", "deferred", "off"))
    repo.add_argument("--merged", action="store_true")
    scenario = sub.add_parser("scenario")
    scenario.add_argument("key")
    scenario.add_argument("id")
    scenario.add_argument("status", choices=get_args(ScenarioStatus))
    return parser


def _set_gate(run: RunState, args: argparse.Namespace) -> None:
    if args.gate == "G3":
        msg = (
            "G3 is recorded by the publish-gate hook when the user sends the publish word, "
            "not by this script"
        )
        raise StateError(msg)
    if args.gate == "G1":
        if not args.approve:
            msg = "gate G1 needs --approve"
            raise StateError(msg)
        run.gates.G1 = PlanGate(status="approved", at=_now(), note=args.note)
    else:
        if not args.reviewer:
            msg = "gate G2 needs --reviewer LOGIN"
            raise StateError(msg)
        run.gates.G2 = ReviewerGate(reviewer=args.reviewer, at=_now())


def update_repo(run: RunState, name: str, **changes: str | int | bool | Pipeline | None) -> None:
    """Merge the given non-None fields into the run's record of ``name``."""
    current = run.repos.get(name, RepoState())
    given = {key: value for key, value in changes.items() if value is not None}
    run.repos[name] = RepoState.model_validate(current.model_dump() | given)


def _set_repo(profile: DeliveryProfile, run: RunState, args: argparse.Namespace) -> None:
    profile.repo(args.name)
    pipeline = None
    if args.pipeline_id is not None:
        pipeline = Pipeline(id=args.pipeline_id, status=args.pipeline_status or "unknown")
    update_repo(
        run,
        args.name,
        worktree=args.worktree,
        branch=args.branch,
        mr_iid=args.mr_iid,
        mr_id=args.mr_id,
        mr_url=args.mr_url,
        head_sha=args.head_sha,
        auto_merge=args.auto_merge,
        pipeline=pipeline,
        merged=True if args.merged else None,
    )


def _run(args: argparse.Namespace) -> int:
    profile = load_profile(args.profile)
    if args.command == "init":
        run = init(profile, args.key)
        print(f"{args.key}: run at {run.stage} ({STAGES[run.stage]})")
        return 0
    delivery = delivery_dir(profile, args.key)
    run = load_state(delivery)
    if args.command == "show":
        print(describe(run, delivery).model_dump_json(indent=2))
        return 0
    if args.command == "advance":
        advance(run, delivery, STAGE.validate_python(args.to))
    elif args.command == "set-stage":
        set_stage(run, STAGE.validate_python(args.stage), args.reason)
    elif args.command == "gate":
        _set_gate(run, args)
    elif args.command == "repo":
        _set_repo(profile, run, args)
    elif args.command == "fix-round":
        fix_round(run, profile.forge.max_fix_rounds)
    else:
        run.scenarios[args.id] = args.status
    save_state(delivery, run)
    print(f"{args.key}: run at {run.stage} ({STAGES[run.stage]})")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        return _run(args)
    except TicketDirError as err:
        print(err, file=sys.stderr)
        return REFUSED_EXIT if "single file" in str(err) else 2
    except RefusedError as err:
        print(err, file=sys.stderr)
        return REFUSED_EXIT
    except (ProfileError, StateError, ValidationError) as err:
        print(err, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
