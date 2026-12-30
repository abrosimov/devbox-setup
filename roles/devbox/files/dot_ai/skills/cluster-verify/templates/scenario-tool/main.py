# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Verification scenarios of one ticket, reported as JSON lines for the evidence file.

Template for ai/tools/verify/<key>-<slug>/main.py in the repository the ticket changes.
Replace SCENARIOS with the ticket's own checks; keep the contract:

- stdout carries only result lines, one JSON object per scenario: id, title, criterion,
  status (PASS, WARN, FAIL, BLOCKED), observed (one or two past-tense sentences of what was
  seen, required unless BLOCKED) or reason (required when BLOCKED), and optionally action,
  expected, artefacts ([{kind, path, caption}], paths relative to the evidence file) and
  details ([{title, body, lang}]). Progress and errors go to stderr.
- A check that cannot run (no token, endpoint unreachable, no GPU free) is BLOCKED with the
  reason, never FAIL: FAIL means the acceptance criterion was checked and not met.
- Only the calls the ticket's test plan defines; never a write the plan does not name.
- --dry-run lists the scenarios on stderr and calls nothing.

Run:   uv run ai/tools/verify/<key>-<slug>/main.py --base-url URL [--token-env VAR] > results.jsonl
Merge: evidence_merge.py add <evidence.json> --lines results.jsonl --environment <target>
Test:  uv run --with pytest pytest ai/tools/verify/<key>-<slug>

Exit status: 0 when every scenario passed or warned, 1 when one failed, 4 when one was blocked
and none failed.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from collections.abc import Callable

Status = Literal["PASS", "WARN", "FAIL", "BLOCKED"]
FAILED_EXIT = 1
BLOCKED_EXIT = 4
TIMEOUT_SECONDS = 30.0


@dataclass(frozen=True)
class Reply:
    status: int
    body: str


@dataclass(frozen=True)
class Detail:
    title: str
    body: str
    lang: str = ""


@dataclass(frozen=True)
class Artefact:
    kind: Literal["screenshot", "log", "output"]
    path: str
    caption: str


@dataclass(frozen=True)
class Result:
    status: Status
    text: str
    details: tuple[Detail, ...] = ()
    artefacts: tuple[Artefact, ...] = ()


@dataclass(frozen=True)
class Line:
    """One result line, as the cluster-verify skill's evidence_merge.py reads it."""

    id: str
    title: str
    criterion: str
    status: Status
    action: str | None = None
    expected: str | None = None
    observed: str | None = None
    reason: str | None = None
    artefacts: tuple[Artefact, ...] = ()
    details: tuple[Detail, ...] = ()

    def to_json(self) -> str:
        data = {key: value for key, value in asdict(self).items() if value not in (None, ())}
        return json.dumps(data, ensure_ascii=False)


class BlockedError(Exception):
    """The scenario could not be checked; the message is the reason."""


def http_get(url: str, headers: dict[str, str]) -> Reply:
    if not url.startswith(("http://", "https://")):
        msg = f"not an http or https URL: {url}"
        raise BlockedError(msg)
    request = urllib.request.Request(url, headers=headers, method="GET")  # noqa: S310  # WHY: the scheme is checked above
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310  # WHY: as above
            return Reply(int(response.status), response.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as err:
        return Reply(int(err.code), err.read().decode("utf-8", "replace"))
    except (urllib.error.URLError, TimeoutError, ConnectionError) as err:
        msg = f"GET {url} could not be sent: {err}"
        raise BlockedError(msg) from err


@dataclass
class Context:
    base_url: str
    token: str | None
    evidence_dir: Path
    # The tests replace it; the default sends a real GET.
    get: Callable[[str, dict[str, str]], Reply] = field(default=http_get)

    def call(self, path: str, *, authorised: bool = True) -> Reply:
        headers = {"Authorization": f"Bearer {self.token}"} if authorised and self.token else {}
        return self.get(f"{self.base_url.rstrip('/')}{path}", headers)


@dataclass(frozen=True)
class Scenario:
    id: str
    title: str
    criterion: str
    action: str
    expected: str
    run: Callable[[Context], Result]


# --- The ticket's scenarios: replace these examples. -----------------------------------------


def anonymous_is_refused(ctx: Context) -> Result:
    reply = ctx.call("/api/internal/v1/clusters", authorised=False)
    status: Status = "PASS" if reply.status in {401, 404} else "FAIL"
    return Result(status, f"The anonymous call returned HTTP `{reply.status}`.")


def caller_with_token_gets_data(ctx: Context) -> Result:
    if not ctx.token:
        msg = "No token was given (--token-env), so the call with a token was not made."
        raise BlockedError(msg)
    reply = ctx.call("/api/v3/workspaces")
    if reply.status != 200:
        return Result("FAIL", f"The call returned HTTP `{reply.status}`.")
    try:
        items = json.loads(reply.body)["items"]
    except (ValueError, KeyError, TypeError):
        return Result("WARN", "The call returned HTTP `200` with a body that was not the list.")
    return Result("PASS", f"The call returned HTTP `200` with `{len(items)}` workspaces.")


SCENARIOS: tuple[Scenario, ...] = (
    Scenario(
        id="anonymous-refused",
        title="Anonymous call is refused",
        criterion="An anonymous call to the internal clusters endpoint is refused.",
        action="Call `GET /api/internal/v1/clusters` without credentials.",
        expected="HTTP `401` or `404`.",
        run=anonymous_is_refused,
    ),
    Scenario(
        id="workspaces-with-token",
        title="Workspaces with a token",
        criterion="A caller with a valid token gets the workspace list.",
        action="Call `GET /api/v3/workspaces` with a tenant user's token.",
        expected="HTTP `200` with the tenant's workspaces.",
        run=caller_with_token_gets_data,
    ),
)

# --- The contract: keep. ----------------------------------------------------------------------


def run_scenario(ctx: Context, scenario: Scenario) -> Line:
    base = Line(
        id=scenario.id,
        title=scenario.title,
        criterion=scenario.criterion,
        status="BLOCKED",
        action=scenario.action,
        expected=scenario.expected,
    )
    try:
        result = scenario.run(ctx)
    except BlockedError as err:
        return replace(base, reason=str(err))
    blocked = result.status == "BLOCKED"
    return replace(
        base,
        status=result.status,
        observed=None if blocked else result.text,
        reason=result.text if blocked else None,
        artefacts=result.artefacts,
        details=result.details,
    )


def exit_status(statuses: list[Status]) -> int:
    if "FAIL" in statuses:
        return FAILED_EXIT
    if "BLOCKED" in statuses:
        return BLOCKED_EXIT
    return 0


def main(argv: list[str] | None = None, ctx: Context | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--base-url", required=True, help="the platform's public URL")
    parser.add_argument("--token-env", help="environment variable holding a bearer token")
    parser.add_argument("--evidence-dir", type=Path, default=Path(), help="where screenshots go")
    parser.add_argument("--only", action="append", help="run only these scenario ids")
    parser.add_argument("--dry-run", action="store_true", help="list the scenarios, call nothing")
    args = parser.parse_args(argv)
    chosen = [s for s in SCENARIOS if not args.only or s.id in args.only]
    if args.dry_run:
        for scenario in chosen:
            print(f"would run {scenario.id}: {scenario.action}", file=sys.stderr)
        return 0
    token = os.environ.get(args.token_env) if args.token_env else None
    context = ctx or Context(args.base_url, token, args.evidence_dir)
    statuses: list[Status] = []
    for scenario in chosen:
        print(f"running {scenario.id}", file=sys.stderr)
        line = run_scenario(context, scenario)
        statuses.append(line.status)
        print(line.to_json(), flush=True)
    code = exit_status(statuses)
    print("VERIFY OK" if code == 0 else f"VERIFY FAILED: {', '.join(statuses)}", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
