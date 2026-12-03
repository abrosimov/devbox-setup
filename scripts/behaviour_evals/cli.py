from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final

from .compare import compare_reports, render_table
from .model import BehaviourEvalError, Case, CaseLoadError
from .parse import parse_case_file
from .report import summary_lines, write_report
from .runner import RunOptions, run_suite

if TYPE_CHECKING:
    from collections.abc import Sequence

REPO_ROOT: Final = Path(__file__).resolve().parents[2]
SKILL_CASES: Final = "roles/devbox/files/dot_ai/skills/*/evals/evals.json"
RULES_CASES: Final = Path("evals/rules/evals.json")
DEFAULT_MODEL: Final = "claude-opus-5-5"
DEFAULT_PROFILE: Final = "personal"
DEFAULT_REPEAT: Final = 3
DEFAULT_JOBS: Final = 1
DEFAULT_TIMEOUT_SECONDS: Final = 900.0


@dataclass(frozen=True, slots=True)
class RunCommand:
    repo_root: Path
    options: RunOptions
    filter: str | None
    out: Path


@dataclass(frozen=True, slots=True)
class ListCommand:
    repo_root: Path
    filter: str | None


@dataclass(frozen=True, slots=True)
class CompareCommand:
    baseline: Path
    candidate: Path


def main(argv: Sequence[str] | None = None) -> int:
    namespace = _parser().parse_args(argv)
    try:
        match _command(namespace):
            case RunCommand() as command:
                return _run(command)
            case ListCommand() as command:
                return _list(command)
            case CompareCommand() as command:
                return _compare(command)
    except BehaviourEvalError as error:
        print(f"behaviour-evals: {error}", file=sys.stderr)
        return 2


def discover_cases(cases_root: Path) -> tuple[Case, ...]:
    paths = sorted(cases_root.glob(SKILL_CASES))
    rules = cases_root / RULES_CASES
    if rules.is_file():
        paths.append(rules)
    cases: dict[str, Case] = {}
    for path in paths:
        for case in parse_case_file(path):
            if case.key in cases:
                message = f"{path}: case {case.key} is also defined in {cases[case.key].source}"
                raise CaseLoadError(message)
            cases[case.key] = case
    return tuple(cases.values())


def select_cases(cases: tuple[Case, ...], pattern: re.Pattern[str] | None) -> tuple[Case, ...]:
    if pattern is None:
        return cases
    return tuple(
        case
        for case in cases
        if pattern.search(case.key) or (case.target is not None and pattern.search(case.target))
    )


def _run(command: RunCommand) -> int:
    selected = _selected_cases(command.repo_root, command.filter)
    report = run_suite(command.repo_root, selected, command.options, command.out)
    write_report(report, command.out)
    for line in summary_lines(report):
        print(line)
    print(f"report: {command.out}")
    return 0


def _list(command: ListCommand) -> int:
    for case in _selected_cases(command.repo_root, command.filter):
        print(f"{case.key} {case.target or '-'}")
    return 0


def _selected_cases(repo_root: Path, filter_text: str | None) -> tuple[Case, ...]:
    try:
        pattern = re.compile(filter_text) if filter_text is not None else None
    except re.error as error:
        message = f"--filter is not a valid regular expression: {error}"
        raise CaseLoadError(message) from error
    selected = select_cases(discover_cases(repo_root), pattern)
    if not selected:
        message = "no case matches the filter"
        raise CaseLoadError(message)
    return selected


def _compare(command: CompareCommand) -> int:
    rows = compare_reports(command.baseline, command.candidate)
    print(render_table(rows))
    dropped = [row.key for row in rows if row.dropped]
    if dropped:
        print(f"{len(dropped)} case(s) dropped: {', '.join(dropped)}", file=sys.stderr)
        return 1
    return 0


def _command(namespace: argparse.Namespace) -> RunCommand | ListCommand | CompareCommand:
    match vars(namespace):
        case {
            "command": "run",
            "list_only": True,
            "repo_root": Path() as repo_root,
            "filter": (str() | None) as filter_text,
        }:
            return ListCommand(repo_root=repo_root, filter=filter_text)
        case {"command": "run", "out": None}:
            message = "run needs --out unless --list is given"
            raise BehaviourEvalError(message)
        case {
            "command": "run",
            "repo_root": Path() as repo_root,
            "ref": str(ref),
            "profile": str(profile),
            "model": str(model),
            "repeat": int(repeat),
            "jobs": int(jobs),
            "timeout": float(timeout),
            "filter": (str() | None) as filter_text,
            "out": Path() as out,
        }:
            return RunCommand(
                repo_root=repo_root,
                options=RunOptions(
                    ref=ref,
                    profile=profile,
                    model=model,
                    repeat=repeat,
                    jobs=jobs,
                    timeout=timeout,
                ),
                filter=filter_text,
                out=out,
            )
        case {
            "command": "compare",
            "baseline": Path() as baseline,
            "candidate": Path() as candidate,
        }:
            return CompareCommand(baseline=baseline, candidate=candidate)
        case _:
            message = "choose a command: run or compare"
            raise BehaviourEvalError(message)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="behaviour-evals",
        description="Run behaviour eval cases against the Claude Code rules of a git ref.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="run the cases against one ref and write a report")
    run.add_argument("--ref", default="HEAD", help="git ref whose rules are evaluated")
    run.add_argument("--profile", default=DEFAULT_PROFILE, help="playbook profile to deploy")
    run.add_argument("--model", default=DEFAULT_MODEL, help="model for the agent and the judge")
    run.add_argument("--repeat", type=_positive_int, default=DEFAULT_REPEAT)
    run.add_argument("--jobs", type=_positive_int, default=DEFAULT_JOBS, help="parallel runs")
    run.add_argument(
        "--timeout",
        type=_positive_float,
        default=DEFAULT_TIMEOUT_SECONDS,
        help="seconds allowed for one agent run and for each command check",
    )
    run.add_argument("--filter", help="regular expression matched against case id and target")
    run.add_argument("--out", type=Path, help="path of the JSON report; required unless --list")
    run.add_argument(
        "--list",
        dest="list_only",
        action="store_true",
        help="load and validate every case, print `suite/id target` per case and exit",
    )
    run.add_argument("--repo-root", type=Path, default=REPO_ROOT, help=argparse.SUPPRESS)
    compare = commands.add_parser("compare", help="compare two reports per case")
    compare.add_argument("--baseline", type=Path, required=True)
    compare.add_argument("--candidate", type=Path, required=True)
    return parser


def _positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError as error:
        message = f"{text!r} is not an integer"
        raise argparse.ArgumentTypeError(message) from error
    if value < 1:
        message = f"{value} is not positive"
        raise argparse.ArgumentTypeError(message)
    return value


def _positive_float(text: str) -> float:
    try:
        value = float(text)
    except ValueError as error:
        message = f"{text!r} is not a number"
        raise argparse.ArgumentTypeError(message) from error
    if value <= 0:
        message = f"{value} is not positive"
        raise argparse.ArgumentTypeError(message)
    return value
