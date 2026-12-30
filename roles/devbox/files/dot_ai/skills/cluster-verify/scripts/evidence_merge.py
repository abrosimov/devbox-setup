#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Merge cluster checks and scenario-tool results into a verification evidence file.

  add EVIDENCE --fragment FILE [--ticket KEY]
        a fragment written by rollout_check.py, wait_for_deploy.py or gpu_probe.py: an
        environment and scenarios (and checks not run)
  add EVIDENCE --lines FILE|- --environment ID [--ticket KEY]
        JSON lines printed by a scenario tool, one scenario per line; each joins environment ID
        unless the line names one itself

EVIDENCE is the verification-report evidence file. When it does not exist yet, --ticket names
the ticket and the tracker URL comes from the delivery profile. A scenario or environment with
an id already present replaces the old one, so a rerun overwrites its earlier result. The merged
file is validated against the verification-report schema before it is written; nothing is
written when any input is invalid. When EVIDENCE lies in a delivery run
(``<ticket-dir>/delivery/evidence/``, beside ``state.yaml``), the status of each merged scenario
is also recorded in the run state.

Exit status: 0 on success, 2 on an invalid input, evidence file or profile, or a run state that
cannot be read (the evidence is then already written).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Annotated, Final, Literal

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "verification-report", "ticket-delivery"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))

import render_report  # noqa: E402  # WHY: the sibling skills' directories join the path first
import state  # noqa: E402  # WHY: as above
from profile_load import ProfileError, load_profile  # noqa: E402  # WHY: as above
from pydantic import BaseModel, ConfigDict, Field, ValidationError  # noqa: E402  # WHY: as above
from render_report import (  # noqa: E402  # WHY: as above
    Artefact,
    Detail,
    Environment,
    Evidence,
    NotChecked,
    Scenario,
    Ticket,
)

NonEmpty = Annotated[str, Field(min_length=1)]


class MergeError(Exception):
    """An input or the merged evidence is invalid."""


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ScenarioLine(_Model):
    """One line of a scenario tool's output: a report scenario whose environment is optional."""

    id: NonEmpty
    title: NonEmpty
    criterion: NonEmpty
    status: Literal["PASS", "WARN", "FAIL", "BLOCKED"]
    environment: NonEmpty | None = None
    observed: str | None = None
    reason: str | None = None
    action: str | None = None
    expected: str | None = None
    artefacts: tuple[Artefact, ...] = ()
    details: tuple[Detail, ...] = ()

    def to_scenario(self, environment: str | None) -> Scenario:
        chosen = self.environment or environment
        if chosen is None:
            msg = f"scenario {self.id} names no environment: pass --environment"
            raise MergeError(msg)
        return Scenario.model_validate(self.model_dump() | {"environment": chosen})


class Fragment(_Model):
    """What the cluster-verify scripts write: part of an evidence file."""

    environment: Environment | None = None
    # A scenario without an environment joins the fragment's own.
    scenarios: tuple[ScenarioLine, ...] = ()
    not_checked: tuple[NotChecked, ...] = ()

    def resolved(self, environment: str | None) -> list[Scenario]:
        default = environment or (self.environment.id if self.environment else None)
        return [line.to_scenario(default) for line in self.scenarios]


def _errors(err: ValidationError) -> str:
    return "; ".join(
        f"{'.'.join(str(p) for p in item['loc']) or '(top level)'}: {item['msg']}"
        for item in err.errors()
    )


def read_lines(text: str) -> list[ScenarioLine]:
    lines: list[ScenarioLine] = []
    problems: list[str] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        if not raw.strip():
            continue
        try:
            lines.append(ScenarioLine.model_validate_json(raw))
        except ValidationError as err:
            problems.append(f"line {number}: {_errors(err)}")
    if problems:
        raise MergeError("\n".join(problems))
    return lines


def merge(
    evidence: Evidence | None,
    fragment: Fragment,
    ticket: Ticket | None,
    environment: str | None = None,
) -> Evidence:
    if evidence is None and ticket is None:
        msg = "the evidence file does not exist yet: pass --ticket KEY"
        raise MergeError(msg)
    environments = list(evidence.environments) if evidence else []
    if fragment.environment is not None:
        environments = [e for e in environments if e.id != fragment.environment.id]
        environments.append(fragment.environment)
    incoming = fragment.resolved(environment)
    new_ids = {s.id for s in incoming}
    scenarios = [s for s in (evidence.scenarios if evidence else ()) if s.id not in new_ids]
    scenarios += incoming
    new_criteria = {item.criterion for item in fragment.not_checked}
    not_checked = [
        item
        for item in (evidence.not_checked if evidence else ())
        if item.criterion not in new_criteria
    ]
    not_checked += fragment.not_checked
    chosen = ticket or (evidence.ticket if evidence else None)
    try:
        return Evidence.model_validate(
            {
                "version": 1,
                "ticket": chosen,
                "environments": environments,
                "scenarios": scenarios,
                "not_checked": not_checked,
            },
        )
    except ValidationError as err:
        msg = f"merged evidence is invalid: {_errors(err)}"
        raise MergeError(msg) from err


def _ticket(key: str | None) -> Ticket | None:
    if key is None:
        return None
    try:
        return Ticket(key=key, url=load_profile().tracker.browse_url(key))
    except ValidationError as err:
        msg = f"--ticket {key}: {_errors(err)}"
        raise MergeError(msg) from err


def _read_fragment(args: argparse.Namespace) -> Fragment:
    if args.fragment is not None:
        try:
            return Fragment.model_validate_json(Path(args.fragment).read_bytes())
        except ValidationError as err:
            msg = f"{args.fragment}: {_errors(err)}"
            raise MergeError(msg) from err
    text = sys.stdin.read() if args.lines == "-" else Path(args.lines).read_text("utf-8")
    return Fragment(scenarios=tuple(read_lines(text)))


def write_evidence(path: Path, evidence: Evidence) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(evidence.model_dump_json(indent=2, exclude_none=True) + "\n", "utf-8")
    temporary.replace(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add")
    add.add_argument("evidence", type=Path)
    source = add.add_mutually_exclusive_group(required=True)
    source.add_argument("--fragment")
    source.add_argument("--lines")
    add.add_argument("--environment")
    add.add_argument("--ticket")
    args = parser.parse_args(argv)
    try:
        existing = render_report.load_evidence(args.evidence) if args.evidence.exists() else None
        fragment = _read_fragment(args)
        merged = merge(existing, fragment, _ticket(args.ticket), args.environment)
    except (MergeError, ProfileError, OSError) as err:
        print(err, file=sys.stderr)
        return 2
    except ValidationError as err:
        print(f"{args.evidence}: {_errors(err)}", file=sys.stderr)
        return 2
    write_evidence(args.evidence, merged)
    counts: dict[str, int] = {}
    for scenario in merged.scenarios:
        counts[scenario.status] = counts.get(scenario.status, 0) + 1
    summary = ", ".join(f"{status} {count}" for status, count in sorted(counts.items()))
    print(f"{args.evidence}: {len(merged.environments)} environments, {summary}")
    return _record_in_run(args.evidence, fragment)


def run_dir(evidence: Path) -> Path | None:
    """The delivery directory of a run whose evidence this is: ``<delivery>/evidence/*.json``."""
    if evidence.parent.name != "evidence":
        return None
    delivery = evidence.parent.parent
    return delivery if state.state_path(delivery).is_file() else None


def _record_in_run(evidence: Path, fragment: Fragment) -> int:
    """Mirror the merged results into the run state, so the next stage sees them."""
    delivery = run_dir(evidence.resolve())
    if delivery is None or not fragment.scenarios:
        return 0
    results = {line.id: line.status for line in fragment.scenarios}
    try:
        state.record_scenarios(delivery, results)
    except state.StateError as err:
        print(f"the evidence was merged, but the run state was not updated: {err}", file=sys.stderr)
        return 2
    print(f"{state.state_path(delivery)}: recorded {len(results)} scenario results")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
