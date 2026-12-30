#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10"]
# ///
"""Render verification evidence into an MR section and a Jira comment.

  render EVIDENCE --out-dir DIR [--phase pre-merge|post-merge] [--strict]
         write report.mr.md and report.jira.md (with --phase: report.mr.<phase>.md and
         report.jira.<phase>.md, holding only that phase's environments)
  validate EVIDENCE   check an evidence file against the schema
  schema              print the evidence JSON Schema

The MR section follows the team's report style: an environment line naming what was deployed
where, a bold heading per scenario with one or two past-tense sentences of observed values, an
uploaded screenshot, secondary output folded into <details>, and the checks that did not run.
The Jira comment carries the same scenarios without raw output, numbered, with an overall result.

Exit status: 0 on success, 1 when --strict and a screenshot is not uploaded or attached, 2 on an
invalid evidence file.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import date  # noqa: TC003  # WHY: pydantic resolves the annotation at run time
from pathlib import Path
from typing import Annotated, Final, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

NonEmpty = Annotated[str, Field(min_length=1)]
Phase = Literal["pre-merge", "post-merge"]
CODE_SPAN: Final[re.Pattern[str]] = re.compile(r"`[^`]*`")
SENTENCE_END: Final[re.Pattern[str]] = re.compile(r"[.!?](?=\s+[A-Z(]|\s*$)")
PHASE_HEADING: Final[dict[str, str]] = {"pre-merge": "Before merge", "post-merge": "After merge"}


Status = Literal["PASS", "WARN", "FAIL", "BLOCKED"]


MR_MARK: Final[dict[Status, str]] = {
    "PASS": "",
    "WARN": " (warning)",
    "FAIL": " (failed)",
    "BLOCKED": " (blocked)",
}
JIRA_WORD: Final[dict[Status, str]] = {
    "PASS": "Pass",
    "WARN": "Pass with a warning",
    "FAIL": "Fail",
    "BLOCKED": "Blocked",
}


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Ticket(_Model):
    key: Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9]+-\d+$")]
    url: NonEmpty


class Deployment(_Model):
    repo: NonEmpty
    sha: Annotated[str, Field(pattern=r"^[0-9a-f]{7,40}$")]
    ref: str | None = None


class Environment(_Model):
    id: NonEmpty
    target: NonEmpty
    host: str | None = None
    phase: Phase
    date: date
    deployed: tuple[Deployment, ...] = Field(min_length=1)
    note: str | None = None


class Artefact(_Model):
    kind: Literal["screenshot", "log", "output"]
    path: NonEmpty
    caption: NonEmpty
    mr_url: str | None = None
    jira_attachment: str | None = None


class Detail(_Model):
    title: NonEmpty
    body: NonEmpty
    lang: str = ""


def sentence_count(text: str) -> int:
    prose = CODE_SPAN.sub("code", text.strip())
    return max(1, len(SENTENCE_END.findall(prose)))


class Scenario(_Model):
    id: Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9-]*$")]
    title: NonEmpty
    criterion: NonEmpty
    environment: NonEmpty
    status: Status
    observed: str | None = None
    reason: str | None = None
    action: str | None = None
    expected: str | None = None
    artefacts: tuple[Artefact, ...] = ()
    details: tuple[Detail, ...] = ()

    @model_validator(mode="after")
    def _status_needs_text(self) -> Scenario:
        if self.status == "BLOCKED":
            if not self.reason:
                msg = f"scenario {self.id}: a BLOCKED scenario needs a reason"
                raise ValueError(msg)
        elif not self.observed:
            msg = f"scenario {self.id}: a {self.status} scenario needs observed"
            raise ValueError(msg)
        if self.observed and sentence_count(self.observed) > 2:
            msg = f"scenario {self.id}: observed must be one or two sentences"
            raise ValueError(msg)
        return self


class NotChecked(_Model):
    criterion: NonEmpty
    reason: NonEmpty


class Evidence(_Model):
    version: Literal[1]
    ticket: Ticket
    environments: tuple[Environment, ...] = Field(min_length=1)
    scenarios: tuple[Scenario, ...] = Field(min_length=1)
    not_checked: tuple[NotChecked, ...] = ()

    @model_validator(mode="after")
    def _references(self) -> Evidence:
        envs = [env.id for env in self.environments]
        if len(set(envs)) != len(envs):
            msg = "environment ids must be unique"
            raise ValueError(msg)
        seen: set[str] = set()
        for scenario in self.scenarios:
            if scenario.environment not in envs:
                msg = f"scenario {scenario.id} names unknown environment {scenario.environment}"
                raise ValueError(msg)
            if scenario.id in seen:
                msg = f"scenario id {scenario.id} is used twice"
                raise ValueError(msg)
            seen.add(scenario.id)
        return self

    def selected(self, phase: Phase | None) -> list[tuple[Environment, list[Scenario]]]:
        return [
            (env, [s for s in self.scenarios if s.environment == env.id])
            for env in self.environments
            if phase is None or env.phase == phase
        ]


@dataclass
class Report:
    text: str
    warnings: list[str] = field(default_factory=list)


def _lower_first(text: str) -> str:
    if len(text) > 1 and text[0].isupper() and text[1].islower():
        return text[0].lower() + text[1:]
    return text


def _sentence(text: str) -> str:
    text = text.strip()
    return text if text.endswith((".", "!", "?")) else f"{text}."


def environment_line(env: Environment) -> str:
    parts = []
    for item in env.deployed:
        ref = f" (`{item.ref}`)" if item.ref else ""
        parts.append(f"`{item.repo}` at `{item.sha[:8]}`{ref}")
    what = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + f" and {parts[-1]}"
    where = f"{env.target} (`{env.host}`)" if env.host else env.target
    line = f"Deployed {what} to {where} on {env.date.isoformat()}."
    if env.note:
        line += f" {_sentence(env.note)}"
    return line


def _result_text(scenario: Scenario) -> str:
    if scenario.status == "BLOCKED":
        return f"Not checked: {_sentence(_lower_first(scenario.reason or ''))}"
    return _sentence(scenario.observed or "")


def _mr_scenario(scenario: Scenario, warnings: list[str]) -> list[str]:
    lines = [f"**{scenario.title}**{MR_MARK[scenario.status]}  ", _result_text(scenario), ""]
    for artefact in scenario.artefacts:
        if artefact.kind != "screenshot":
            continue
        if artefact.mr_url:
            lines += [f"![{artefact.caption}]({artefact.mr_url})", ""]
        else:
            warnings.append(
                f"screenshot {artefact.path} of scenario {scenario.id} has no mr_url "
                "(not uploaded)",
            )
    for detail in scenario.details:
        lines += [
            f"<details><summary>{detail.title}</summary>",
            "",
            f"```{detail.lang}",
            detail.body.rstrip("\n"),
            "```",
            "",
            "</details>",
            "",
        ]
    return lines


def _not_checked(items: tuple[NotChecked, ...]) -> list[str]:
    if not items:
        return []
    lines = ["**Not checked**", ""]
    lines += [f"- {item.criterion}: {_sentence(_lower_first(item.reason))}" for item in items]
    return [*lines, ""]


def _finish(lines: list[str]) -> str:
    return "\n".join(lines).rstrip("\n") + "\n"


def render_mr(evidence: Evidence, phase: Phase | None = None) -> Report:
    warnings: list[str] = []
    heading = (
        "## Verification" if phase is None else f"## Verification {PHASE_HEADING[phase].lower()}"
    )
    lines = [heading, ""]
    sections = evidence.selected(phase)
    for env, scenarios in sections:
        if len(sections) > 1:
            lines += [f"### {PHASE_HEADING[env.phase]} on {env.target}", ""]
        lines += [environment_line(env), ""]
        for scenario in scenarios:
            lines += _mr_scenario(scenario, warnings)
    if phase is None:
        lines += _not_checked(evidence.not_checked)
    return Report(_finish(lines), warnings)


def overall(statuses: list[Status]) -> str:
    if "FAIL" in statuses:
        return "Fail"
    if "BLOCKED" in statuses:
        return "Incomplete"
    if "WARN" in statuses:
        return "Pass with warnings"
    return "Pass"


def render_jira(evidence: Evidence, phase: Phase | None = None) -> Report:
    warnings: list[str] = []
    ticket = evidence.ticket
    sections = evidence.selected(phase)
    statuses = [s.status for _, scenarios in sections for s in scenarios]
    lines = [
        f"**Verification of [{ticket.key}]({ticket.url})**",
        "",
        f"**Result:** {overall(statuses)}",
        "",
    ]
    number = 0
    for env, scenarios in sections:
        lines += [environment_line(env), ""]
        for scenario in scenarios:
            number += 1
            # One paragraph per scenario: Jira joins soft line breaks into a single line anyway.
            parts = [
                f"**{number}. {scenario.title}:** {JIRA_WORD[scenario.status]}.",
                _result_text(scenario),
            ]
            for artefact in scenario.artefacts:
                if artefact.kind != "screenshot":
                    continue
                if artefact.jira_attachment:
                    parts.append(f"Screenshot attached: `{artefact.jira_attachment}`.")
                else:
                    warnings.append(
                        f"screenshot {artefact.path} of scenario {scenario.id} has no "
                        "jira_attachment (not attached)",
                    )
            lines += [" ".join(parts), ""]
    if phase is None:
        lines += _not_checked(evidence.not_checked)
    return Report(_finish(lines), warnings)


def _format_error(source: Path, err: ValidationError) -> str:
    lines = [f"{source}: invalid evidence"]
    for item in err.errors():
        location = ".".join(str(part) for part in item["loc"]) or "(top level)"
        lines.append(f"  {location}: {item['msg']}")
    return "\n".join(lines)


def load_evidence(path: Path) -> Evidence:
    return Evidence.model_validate_json(path.read_bytes())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)
    render = sub.add_parser("render")
    render.add_argument("evidence", type=Path)
    render.add_argument("--out-dir", type=Path, required=True)
    render.add_argument("--phase", choices=sorted(PHASE_HEADING))
    render.add_argument("--strict", action="store_true", help="fail when a screenshot is missing")
    validate = sub.add_parser("validate")
    validate.add_argument("evidence", type=Path)
    sub.add_parser("schema")
    args = parser.parse_args(argv)

    if args.command == "schema":
        print(json.dumps(Evidence.model_json_schema(), indent=2))
        return 0
    try:
        evidence = load_evidence(args.evidence)
    except OSError as err:
        print(f"{args.evidence}: cannot read: {err}", file=sys.stderr)
        return 2
    except ValidationError as err:
        print(_format_error(args.evidence, err), file=sys.stderr)
        return 2
    if args.command == "validate":
        print(f"{args.evidence}: valid")
        return 0

    suffix = f".{args.phase}" if args.phase else ""
    args.out_dir.mkdir(parents=True, exist_ok=True)
    warnings: list[str] = []
    for kind, report in (
        ("mr", render_mr(evidence, args.phase)),
        ("jira", render_jira(evidence, args.phase)),
    ):
        target = args.out_dir / f"report.{kind}{suffix}.md"
        target.write_text(report.text, encoding="utf-8")
        print(target)
        warnings += report.warnings
    for warning in dict.fromkeys(warnings):
        print(f"warning: {warning}", file=sys.stderr)
    return 1 if args.strict and warnings else 0


if __name__ == "__main__":
    raise SystemExit(main())
