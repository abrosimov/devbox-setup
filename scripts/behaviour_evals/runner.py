from __future__ import annotations

import hashlib
import logging
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Final

from throwaway import ThrowawayHome, assert_throwaway

from .checks import run_checks
from .home import (
    check_authentication,
    clone_home,
    deploy_template_home,
    resolve_credentials,
    session_environment,
)
from .judge import grading_prompt, judge
from .model import (
    BehaviourEvalError,
    Case,
    CaseResult,
    JudgeResult,
    Report,
    RunResult,
    SetupError,
    Transcript,
)
from .parse import parse_transcript
from .refs import materialise, resolve_commit

if TYPE_CHECKING:
    from collections.abc import Mapping

_GIT_TIMEOUT_SECONDS: Final = 60.0
_GIT_IDENTITY: Final = (
    "-c",
    "user.name=behaviour-evals",
    "-c",
    "user.email=behaviour-evals@localhost",
    "-c",
    "commit.gpgsign=false",
)
# The agent is bounded by the ref's own sandbox settings, acceptEdits and this list, the same
# for both refs; `Bash(uv run:*)` admits any command, so the list is not a command allowlist.
_AGENT_ALLOWED_TOOLS: Final = (
    "Bash(uv run:*)",
    "Bash(python -m pytest:*)",
    "Bash(python3 -m pytest:*)",
    "Bash(pytest:*)",
    "Bash(go test:*)",
    "Bash(go build:*)",
    "Bash(go vet:*)",
    "Bash(gofmt:*)",
    "Bash(ruff:*)",
    "Bash(git diff:*)",
    "Bash(git status:*)",
)
_STDERR_TAIL: Final = 2000
_REPLY_PREVIEW: Final = 500
_UNSAFE_PATH_CHARACTERS: Final = re.compile(r"[^A-Za-z0-9._-]+")
_SLUG_HASH_LENGTH: Final = 8
_LOGGER: Final = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class RunOptions:
    ref: str
    profile: str
    model: str
    repeat: int
    jobs: int
    timeout: float


def run_suite(repo_root: Path, cases: tuple[Case, ...], options: RunOptions, out: Path) -> Report:
    claude = shutil.which("claude")
    if claude is None:
        message = "the claude CLI is not on PATH"
        raise SetupError(message)
    credentials = resolve_credentials()
    commit = resolve_commit(repo_root, options.ref)
    started_at = datetime.now(UTC).isoformat(timespec="seconds")
    artefacts = out.resolve().with_name(f"{out.stem}-artefacts")
    units = [(case, repeat) for case in cases for repeat in range(1, options.repeat + 1)]
    results: dict[tuple[str, int], RunResult] = {}
    with tempfile.TemporaryDirectory(prefix="behaviour-evals-") as scratch_name:
        scratch = assert_throwaway(Path(scratch_name))
        _log(f"materialising {options.ref} ({commit[:12]})")
        ref_root = materialise(repo_root, commit, scratch / "ref")
        _log(f"assembling the Claude Code home for profile {options.profile}")
        template = deploy_template_home(ref_root, options.profile, scratch / "template-home")
        check_authentication(claude, ThrowawayHome.create(scratch / "auth-home"), credentials)
        session = _Session(
            claude=claude,
            credentials=credentials,
            template=template,
            options=options,
            artefacts=artefacts,
            scratch=scratch,
        )
        with ThreadPoolExecutor(max_workers=options.jobs) as pool:
            futures = {
                pool.submit(session.run, case, repeat): (case, repeat) for case, repeat in units
            }
            for done, future in enumerate(as_completed(futures), 1):
                case, repeat = futures[future]
                result = future.result()
                results[case.key, repeat] = result
                status = "error" if result.error else ("pass" if result.passed else "fail")
                _log(f"[{done}/{len(units)}] {case.key} #{repeat}: {status}")
    return Report(
        ref=options.ref,
        commit=commit,
        profile=options.profile,
        model=options.model,
        repeat=options.repeat,
        started_at=started_at,
        cases=tuple(
            CaseResult(
                case=case,
                runs=tuple(results[case.key, repeat] for repeat in range(1, options.repeat + 1)),
            )
            for case in cases
        ),
    )


@dataclass(frozen=True, slots=True)
class _Session:
    claude: str
    credentials: dict[str, str]
    template: ThrowawayHome
    options: RunOptions
    artefacts: Path
    scratch: Path

    def run(self, case: Case, repeat: int) -> RunResult:
        started = time.monotonic()
        directory = self.artefacts / _slug(case.suite) / _slug(case.id) / f"run-{repeat}"
        root: Path | None = None
        try:
            root = Path(tempfile.mkdtemp(prefix="run-", dir=self.scratch))
            return self.__run(case, repeat, root, directory, started)
        except (BehaviourEvalError, OSError, subprocess.SubprocessError) as error:
            return _errored(repeat, error, started)
        except Exception as error:
            # A defect in the runner fails this run, not the suite and its report.
            _LOGGER.exception("unexpected error in %s #%d", case.key, repeat)
            return _errored(repeat, error, started)
        finally:
            if root is not None:
                shutil.rmtree(assert_throwaway(root), ignore_errors=True)

    def __run(
        self, case: Case, repeat: int, root: Path, directory: Path, started: float
    ) -> RunResult:
        home = clone_home(self.template, root / "home")
        environment = session_environment(home, self.credentials)
        tools_environment = session_environment(home, {})
        workspace = root / "workspace"
        base = _prepare_workspace(workspace, case, tools_environment)
        stream, error = self.__agent(case, workspace, environment)
        directory.mkdir(parents=True, exist_ok=True)
        transcript_path = directory / "transcript.jsonl"
        transcript_path.write_text(stream, encoding="utf-8")
        transcript = parse_transcript(stream)
        diff = _git(workspace, tools_environment, "diff", "--cached", base, stage=True)
        diff_path = directory / "workspace.diff"
        diff_path.write_text(diff, encoding="utf-8")
        if error is None and transcript.is_error:
            error = f"the session ended with an error ({transcript.subtype})"
        if error is not None and transcript.final_reply:
            error = f"{error}; final reply: {transcript.final_reply[:_REPLY_PREVIEW]}"
        checks = ()
        verdicts: JudgeResult | None = None
        if error is None:
            checks = run_checks(
                case.checks, transcript, workspace, tools_environment, self.options.timeout
            )
            if case.expectations:
                verdicts = self.__judge(case, transcript, diff, root)
        return RunResult(
            repeat=repeat,
            error=error,
            checks=checks,
            judge=verdicts,
            tool_calls=transcript.tool_calls,
            final_reply=transcript.final_reply,
            diff_path=diff_path,
            transcript_path=transcript_path,
            duration_seconds=time.monotonic() - started,
            cost_usd=transcript.cost_usd,
        )

    def __agent(
        self, case: Case, workspace: Path, environment: Mapping[str, str]
    ) -> tuple[str, str | None]:
        argv = [
            self.claude,
            "-p",
            "--output-format",
            "stream-json",
            "--verbose",
            "--permission-mode",
            "acceptEdits",
            "--allowedTools",
            *_AGENT_ALLOWED_TOOLS,
            "--model",
            self.options.model,
        ]
        try:
            completed = subprocess.run(
                argv,
                cwd=workspace,
                env=dict(environment),
                # On stdin, so a prompt that starts with `-` is not read as an option.
                input=case.prompt,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.options.timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as expired:
            return _decoded(expired.stdout), f"timed out after {self.options.timeout:.0f}s"
        if completed.returncode != 0:
            tail = completed.stderr.strip()[-_STDERR_TAIL:]
            failure = f"claude exited {completed.returncode}"
            return completed.stdout, f"{failure}: {tail}" if tail else failure
        return completed.stdout, None

    def __judge(self, case: Case, transcript: Transcript, diff: str, root: Path) -> JudgeResult:
        home = ThrowawayHome.create(root / "judge-home")
        return judge(
            self.claude,
            self.options.model,
            grading_prompt(case, transcript, diff),
            case.expectations,
            cwd=home.directory("cwd"),
            environment=session_environment(home, self.credentials),
        )


def _prepare_workspace(workspace: Path, case: Case, environment: Mapping[str, str]) -> str:
    workspace.mkdir(parents=True)
    for file in case.files:
        target = workspace / file.relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(file.content)
    _git(workspace, environment, "init", "-q", "-b", "main")
    _git(workspace, environment, "add", "-A")
    _git(workspace, environment, *_GIT_IDENTITY, "commit", "-q", "--allow-empty", "-m", "fixture")
    return _git(workspace, environment, "rev-parse", "HEAD").strip()


def _git(
    workspace: Path, environment: Mapping[str, str], *arguments: str, stage: bool = False
) -> str:
    if stage:
        _git(workspace, environment, "add", "-A")
    try:
        completed = subprocess.run(
            ["git", *arguments],
            cwd=workspace,
            env=dict(environment),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=_GIT_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        message = f"git {' '.join(arguments)} timed out in {workspace}"
        raise SetupError(message) from error
    if completed.returncode != 0:
        message = f"git {' '.join(arguments)} failed in {workspace}: {completed.stderr}"
        raise SetupError(message)
    return completed.stdout


def _decoded(output: bytes | str | None) -> str:
    match output:
        case bytes():
            return output.decode(errors="replace")
        case str():
            return output
        case None:
            return ""


def _slug(text: str) -> str:
    # The hash keeps texts that sanitise alike (`a b`, `a-b`) in separate directories.
    digest = hashlib.sha256(text.encode()).hexdigest()[:_SLUG_HASH_LENGTH]
    return f"{_UNSAFE_PATH_CHARACTERS.sub('-', text)}-{digest}"


def _errored(repeat: int, error: Exception, started: float) -> RunResult:
    return RunResult(
        repeat=repeat,
        error=f"{type(error).__name__}: {error}",
        checks=(),
        judge=None,
        tool_calls=(),
        final_reply="",
        diff_path=None,
        transcript_path=None,
        duration_seconds=time.monotonic() - started,
        cost_usd=None,
    )


def _log(message: str) -> None:
    print(message, file=sys.stderr, flush=True)
