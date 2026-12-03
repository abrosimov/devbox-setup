from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Unpack

import pytest
from behaviour_eval_fixtures import (
    RunKwargs,
    assistant_line,
    minimal_item,
    result_line,
    text_block,
    tool_use,
    write_case_file,
)
from behaviour_evals import runner as runner_module
from behaviour_evals.model import AuthenticationError, Case, Report, SetupError
from behaviour_evals.parse import parse_case_file
from behaviour_evals.report import write_report
from behaviour_evals.runner import RunOptions, run_suite
from throwaway import REAL_HOME, ThrowawayHome

if TYPE_CHECKING:
    from collections.abc import Callable

REAL_RUN = subprocess.run
REAL_WHICH = shutil.which
FAKE_CLAUDE = "/fake/bin/claude"
CREDENTIAL = "eval-token-value"
API_KEY = "eval-api-key-value"
OAUTH_VARIABLE = "CLAUDE_CODE_OAUTH_TOKEN"
API_KEY_VARIABLE = "ANTHROPIC_API_KEY"
HOLDS = "holds"
BREAKS = "breaks"
HASH_LENGTH = 8

# The agent's whole permission surface besides edits; a change here is a change to what
# an eval session may execute, so it is spelled out rather than imported.
ALLOWED_TOOLS = [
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
]

type Completed = subprocess.CompletedProcess[str] | subprocess.CompletedProcess[bytes]


@dataclass
class Invocation:
    argv: list[str]
    cwd: Path
    env: dict[str, str]
    stdin: int | None
    input: str | None
    encoding: str | None
    errors: str | None
    config_rules: str


@dataclass
class Process:
    argv: list[str]
    cwd: Path | None
    env: dict[str, str] | None
    encoding: str | None
    errors: str | None


type Handler = Callable[[Invocation], subprocess.CompletedProcess[str]]


def slug_hash(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()[:HASH_LENGTH]


def success_stream(reply: str = "all done", *, tools: tuple[str, ...] = ("Edit",)) -> str:
    return "\n".join(
        [
            *(assistant_line(tool_use(name, path="x")) for name in tools),
            assistant_line(text_block(reply)),
            result_line(is_error=False, result=reply, subtype="success", total_cost_usd=0.25),
        ]
    )


def judge_answer(*outcomes: str) -> str:
    verdicts = [
        {"index": number, "passed": outcome == HOLDS, "evidence": "seen"}
        for number, outcome in enumerate(outcomes, 1)
    ]
    return json.dumps(
        {"type": "result", "result": json.dumps({"verdicts": verdicts}), "is_error": False}
    )


def completed(
    call: Invocation, stdout: str = "", *, returncode: int = 0, stderr: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(call.argv, returncode, stdout=stdout, stderr=stderr)


def default_agent(call: Invocation) -> subprocess.CompletedProcess[str]:
    (call.cwd / "result.txt").write_text("fixed\n", encoding="utf-8")
    return completed(call, success_stream())


def default_judge(call: Invocation) -> subprocess.CompletedProcess[str]:
    return completed(call, judge_answer(HOLDS))


def environment_of(kwargs: RunKwargs) -> dict[str, str] | None:
    env = kwargs.get("env")
    return dict(env) if env is not None else None


def real_command(argv: list[str], kwargs: RunKwargs) -> Completed:
    if kwargs.get("text") is True:
        return REAL_RUN(
            argv,
            cwd=kwargs.get("cwd"),
            env=kwargs.get("env"),
            input=kwargs.get("input"),
            capture_output=True,
            text=True,
            encoding=kwargs.get("encoding"),
            errors=kwargs.get("errors"),
            timeout=kwargs.get("timeout"),
            check=False,
        )
    return REAL_RUN(
        argv,
        cwd=kwargs.get("cwd"),
        env=kwargs.get("env"),
        capture_output=True,
        timeout=kwargs.get("timeout"),
        check=False,
    )


@dataclass
class FakeClaude:
    agent: Handler = default_agent
    judge: Handler = default_judge
    agents: list[Invocation] = field(default_factory=list)
    judges: list[Invocation] = field(default_factory=list)
    auth: list[Invocation] = field(default_factory=list)
    processes: list[Process] = field(default_factory=list)

    def __call__(self, argv: list[str], **kwargs: Unpack[RunKwargs]) -> Completed:
        env = environment_of(kwargs)
        cwd = kwargs.get("cwd")
        if argv[0] != FAKE_CLAUDE:
            self.processes.append(
                Process(
                    argv=list(argv),
                    cwd=Path(cwd) if cwd is not None else None,
                    env=env,
                    encoding=kwargs.get("encoding"),
                    errors=kwargs.get("errors"),
                )
            )
            return real_command(argv, kwargs)
        session = env if env is not None else {}
        config = Path(session["CLAUDE_CONFIG_DIR"]) / "CLAUDE.md"
        invocation = Invocation(
            argv=list(argv),
            cwd=Path(cwd if cwd is not None else ""),
            env=session,
            stdin=kwargs.get("stdin"),
            input=kwargs.get("input"),
            encoding=kwargs.get("encoding"),
            errors=kwargs.get("errors"),
            config_rules=config.read_text(encoding="utf-8") if config.is_file() else "",
        )
        if argv[1:3] == ["auth", "status"]:
            self.auth.append(invocation)
            return subprocess.CompletedProcess(argv, 0, stdout="logged in", stderr="")
        if "--tools" in argv:
            self.judges.append(invocation)
            return self.judge(invocation)
        self.agents.append(invocation)
        return self.agent(invocation)

    def workspace_git(self) -> list[Process]:
        return [p for p in self.processes if p.argv[0] == "git" and p.cwd is not None]


@dataclass
class Setup:
    repo: Path
    claude: FakeClaude
    deployments: list[tuple[str, str]]


def git(repo: Path, *arguments: str) -> str:
    finished = REAL_RUN(
        [
            "git",
            "-C",
            str(repo),
            "-c",
            "user.name=test",
            "-c",
            "user.email=test@localhost",
            "-c",
            "commit.gpgsign=false",
            *arguments,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return finished.stdout.strip()


@pytest.fixture
def setup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Setup:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    (repo / "tracked.txt").write_text("committed content\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "initial")

    claude = FakeClaude()
    deployments: list[tuple[str, str]] = []

    def fake_deploy(ref_root: Path, profile: str, destination: Path) -> ThrowawayHome:
        deployments.append(((ref_root / "tracked.txt").read_text(encoding="utf-8"), profile))
        home = ThrowawayHome.create(destination)
        home.write(".claude/CLAUDE.md", f"rules for {profile}\n")
        return home

    def which(name: str) -> str | None:
        return FAKE_CLAUDE if name == "claude" else REAL_WHICH(name)

    monkeypatch.setattr(runner_module, "deploy_template_home", fake_deploy)
    monkeypatch.setattr(subprocess, "run", claude)
    monkeypatch.setattr(shutil, "which", which)
    monkeypatch.delenv(API_KEY_VARIABLE, raising=False)
    monkeypatch.setenv(OAUTH_VARIABLE, CREDENTIAL)
    return Setup(repo=repo, claude=claude, deployments=deployments)


def load(tmp_path: Path, *items: dict[str, object]) -> tuple[Case, ...]:
    return parse_case_file(write_case_file(tmp_path / "cases", list(items), suite="suite"))


def run(
    setup_: Setup,
    cases: tuple[Case, ...],
    tmp_path: Path,
    *,
    ref: str = "HEAD",
    profile: str = "personal",
    repeat: int = 1,
    jobs: int = 1,
    timeout: float = 7.0,
) -> Report:
    options = RunOptions(
        ref=ref, profile=profile, model="model-z", repeat=repeat, jobs=jobs, timeout=timeout
    )
    return run_suite(setup_.repo, cases, options, tmp_path / "out" / "r.json")


class TestAgentSession:
    def test_the_agent_runs_with_accept_edits_and_exactly_the_allowed_tool_patterns(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(tmp_path, minimal_item(prompt="fix the thing", expectations=[]))

        run(setup, cases, tmp_path)

        (invocation,) = setup.claude.agents
        argv = invocation.argv
        assert argv == [
            FAKE_CLAUDE,
            "-p",
            "--output-format",
            "stream-json",
            "--verbose",
            "--permission-mode",
            "acceptEdits",
            "--allowedTools",
            *ALLOWED_TOOLS,
            "--model",
            "model-z",
        ]
        assert invocation.input == "fix the thing"
        patterns = argv[argv.index("--allowedTools") + 1 : argv.index("--model")]
        assert patterns == ALLOWED_TOOLS
        flat = " ".join(argv)
        assert "bypassPermissions" not in flat
        assert "--dangerously-skip-permissions" not in flat
        assert not any(pattern in {"Bash", "Bash(*)", "*"} for pattern in patterns)

    def test_a_prompt_that_looks_like_a_flag_reaches_the_agent_only_as_input(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        prompt = "--dangerously-skip-permissions do x"
        cases = load(tmp_path, minimal_item(prompt=prompt, expectations=[]))

        run(setup, cases, tmp_path)

        (invocation,) = setup.claude.agents
        assert invocation.input == prompt
        assert not any("do x" in argument for argument in invocation.argv)
        assert "--dangerously-skip-permissions" not in invocation.argv

    def test_no_session_of_a_run_ever_asks_for_a_permission_bypass(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(tmp_path, minimal_item())

        run(setup, cases, tmp_path)

        every = [*setup.claude.auth, *setup.claude.agents, *setup.claude.judges]
        assert len(every) == 3
        for invocation in every:
            flat = " ".join(invocation.argv)
            assert "bypassPermissions" not in flat
            assert "--dangerously-skip-permissions" not in flat

    def test_the_session_is_isolated_from_the_operator_and_carries_the_credential(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
        monkeypatch.setenv("LANGFUSE_HOST", "https://langfuse.example")
        monkeypatch.setenv("CLAUDECODE", "1")
        cases = load(tmp_path, minimal_item())

        run(setup, cases, tmp_path)

        for invocation in [*setup.claude.agents, *setup.claude.judges, *setup.claude.auth]:
            assert invocation.env[OAUTH_VARIABLE] == CREDENTIAL
            assert Path(invocation.env["HOME"]).resolve() != REAL_HOME
            assert invocation.env["CLAUDE_CONFIG_DIR"].startswith(invocation.env["HOME"])
            assert "OTEL_EXPORTER_OTLP_ENDPOINT" not in invocation.env
            assert "LANGFUSE_HOST" not in invocation.env
            assert "CLAUDECODE" not in invocation.env

    def test_the_agent_gets_a_copy_of_the_deployed_rules_and_its_prompt_as_input(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(tmp_path, minimal_item(prompt="fix it"))

        run(setup, cases, tmp_path, profile="work")

        (invocation,) = setup.claude.agents
        assert invocation.config_rules == "rules for work\n"
        assert invocation.input == "fix it"
        assert invocation.stdin is None

    def test_the_ref_is_taken_from_the_commit_not_from_the_working_tree(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        (setup.repo / "tracked.txt").write_text("uncommitted edit\n", encoding="utf-8")
        cases = load(tmp_path, minimal_item())

        report = run(setup, cases, tmp_path)

        assert setup.deployments == [("committed content\n", "personal")]
        assert report.commit == git(setup.repo, "rev-parse", "HEAD")
        assert (report.ref, report.profile, report.model) == ("HEAD", "personal", "model-z")

    def test_the_workspace_holds_the_fixture_files_and_is_removed_afterwards(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        seen: list[str] = []

        def agent(call: Invocation) -> subprocess.CompletedProcess[str]:
            seen.append((call.cwd / "src" / "a.py").read_text(encoding="utf-8"))
            seen.append(str(call.cwd))
            return completed(call, success_stream())

        setup.claude.agent = agent
        cases = load(
            tmp_path,
            minimal_item(fixture={"files": {"src/a.py": "VALUE = 1\n"}}, expectations=[]),
        )

        run(setup, cases, tmp_path)

        assert seen[0] == "VALUE = 1\n"
        assert not Path(seen[1]).exists()


class TestCredentials:
    def tool_environments(self, setup: Setup) -> list[dict[str, str]]:
        git_calls = setup.claude.workspace_git()
        environments: list[dict[str, str]] = []
        for process in setup.claude.processes:
            if process in git_calls or process.argv[0] == "sh":
                assert process.env is not None, process.argv
                environments.append(process.env)
        return environments

    def with_check(self, tmp_path: Path) -> tuple[Case, ...]:
        check = {"kind": "command_succeeds", "argv": ["sh", "-c", "exit 0"]}
        return load(tmp_path, minimal_item(checks=[check]))

    def test_git_and_check_commands_never_see_the_credential_while_sessions_do(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = self.with_check(tmp_path)

        run(setup, cases, tmp_path)

        assert setup.claude.workspace_git()
        assert [p for p in setup.claude.processes if p.argv[0] == "sh"]
        for environment in self.tool_environments(setup):
            assert OAUTH_VARIABLE not in environment
            assert API_KEY_VARIABLE not in environment
        for invocation in [*setup.claude.agents, *setup.claude.judges, *setup.claude.auth]:
            assert invocation.env[OAUTH_VARIABLE] == CREDENTIAL

    def test_only_the_resolved_credential_reaches_a_session_when_the_parent_holds_both(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(API_KEY_VARIABLE, API_KEY)
        cases = self.with_check(tmp_path)

        run(setup, cases, tmp_path)

        sessions = [*setup.claude.agents, *setup.claude.judges, *setup.claude.auth]
        assert len(sessions) == 3
        for invocation in sessions:
            assert invocation.env[API_KEY_VARIABLE] == API_KEY
            assert OAUTH_VARIABLE not in invocation.env
        for environment in self.tool_environments(setup):
            assert OAUTH_VARIABLE not in environment
            assert API_KEY_VARIABLE not in environment


class TestNonUtf8Output:
    def test_every_session_and_workspace_git_call_decodes_utf_8_with_replacement(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(tmp_path, minimal_item())

        run(setup, cases, tmp_path)

        git_calls = setup.claude.workspace_git()
        decoding = [
            *((call.argv, call.encoding, call.errors) for call in setup.claude.agents),
            *((call.argv, call.encoding, call.errors) for call in setup.claude.judges),
            *((call.argv, call.encoding, call.errors) for call in setup.claude.auth),
            *((p.argv, p.encoding, p.errors) for p in git_calls),
        ]
        assert len(setup.claude.agents) == 1
        assert len(setup.claude.judges) == 1
        assert len(git_calls) >= 3
        for argv, encoding, errors in decoding:
            assert (encoding, errors) == ("utf-8", "replace"), argv

    def test_a_workspace_diff_with_undecodable_bytes_is_recorded_with_replacement_characters(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        def agent(call: Invocation) -> subprocess.CompletedProcess[str]:
            (call.cwd / "result.txt").write_bytes(b"caf\xe9\n")
            return completed(call, success_stream())

        setup.claude.agent = agent
        cases = load(tmp_path, minimal_item(expectations=[]))

        report = run(setup, cases, tmp_path)

        (run_result,) = report.cases[0].runs
        assert run_result.error is None
        assert run_result.diff_path is not None
        assert "+caf\N{REPLACEMENT CHARACTER}" in run_result.diff_path.read_text(encoding="utf-8")

    def test_undecodable_agent_output_still_gives_a_run_and_a_written_report(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        script = tmp_path / "bin" / "claude"
        script.parent.mkdir()
        script.write_text(
            "#!/bin/sh\n"
            'if [ "$1" = auth ]; then exit 0; fi\n'
            "cat > /dev/null\n"
            'printf \'{"type":"result","is_error":false,"subtype":"success",'
            '"result":"caf\\377"}\\n\'\n',
            encoding="utf-8",
        )
        script.chmod(0o755)
        monkeypatch.setattr(subprocess, "run", REAL_RUN)
        monkeypatch.setattr(
            shutil, "which", lambda name: str(script) if name == "claude" else REAL_WHICH(name)
        )
        cases = load(tmp_path, minimal_item(expectations=[]))

        report = run(setup, cases, tmp_path)

        replaced = "caf\N{REPLACEMENT CHARACTER}"
        (run_result,) = report.cases[0].runs
        assert run_result.error is None
        assert run_result.final_reply == replaced
        assert run_result.transcript_path is not None
        assert replaced in run_result.transcript_path.read_text(encoding="utf-8")
        written = tmp_path / "written.json"
        write_report(report, written)
        document = json.loads(written.read_text(encoding="utf-8"))
        assert document["cases"][0]["runs"][0]["final_reply"] == replaced


class TestUnexpectedErrors:
    def test_a_defect_in_one_run_fails_that_run_and_the_other_still_completes(
        self, setup: Setup, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        failed_root: list[Path] = []
        scratch_state: list[tuple[bool, bool]] = []

        def agent(call: Invocation) -> subprocess.CompletedProcess[str]:
            root = call.cwd.parent
            if call.input == "explode":
                failed_root.append(root)
                message = "boom"
                raise ValueError(message)
            scratch_state.append((failed_root[0].exists(), root.parent.exists()))
            return completed(call, success_stream())

        setup.claude.agent = agent
        cases = load(
            tmp_path,
            minimal_item(id=1, prompt="explode", expectations=[]),
            minimal_item(id=2, prompt="fine", expectations=[]),
        )

        with caplog.at_level(logging.ERROR):
            report = run(setup, cases, tmp_path)

        failed, fine = (result.runs[0] for result in report.cases)
        assert [result.case.key for result in report.cases] == ["suite/1", "suite/2"]
        assert failed.error == "ValueError: boom"
        assert failed.passed is False
        assert failed.checks == ()
        assert failed.transcript_path is None
        assert (fine.error, fine.passed) == (None, True)
        assert scratch_state == [(False, True)]
        assert "unexpected error in suite/1 #1" in caplog.text


class TestJudgedRun:
    def test_a_passing_run_records_checks_judge_diff_and_transcript(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(
            tmp_path,
            minimal_item(
                id="fix",
                expectations=["the file is written"],
                checks=[
                    {"kind": "file_regex_present", "glob": "result.txt", "pattern": "^fixed$"},
                    {"kind": "no_tool_use", "tools": ["Task"]},
                    {"kind": "final_reply_regex_present", "pattern": "all done"},
                ],
            ),
        )

        report = run(setup, cases, tmp_path)

        (result,) = report.cases
        (run_result,) = result.runs
        assert (result.passed, run_result.error) == (1, None)
        assert [check.passed for check in run_result.checks] == [True, True, True]
        assert run_result.judge is not None
        assert run_result.judge.passed is True
        assert run_result.cost_usd == pytest.approx(0.25)
        assert run_result.diff_path is not None
        assert "+++ b/result.txt" in run_result.diff_path.read_text(encoding="utf-8")
        assert run_result.transcript_path is not None
        assert run_result.transcript_path.read_text(encoding="utf-8") == success_stream()
        assert run_result.transcript_path.parts[-4:-1] == (
            f"suite-{slug_hash('suite')}",
            f"fix-{slug_hash('fix')}",
            "run-1",
        )

    def test_the_judge_sees_the_task_the_reply_the_diff_and_runs_without_tools(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(tmp_path, minimal_item(prompt="make result.txt", expectations=["it exists"]))

        run(setup, cases, tmp_path)

        (judge,) = setup.claude.judges
        assert judge.argv[judge.argv.index("--tools") + 1] == ""
        assert judge.input is not None
        assert "make result.txt" in judge.input
        assert "all done" in judge.input
        assert "+++ b/result.txt" in judge.input
        assert "1. it exists" in judge.input
        assert judge.cwd != setup.claude.agents[0].cwd

    def test_a_case_without_expectations_is_not_judged(self, setup: Setup, tmp_path: Path) -> None:
        cases = load(tmp_path, minimal_item(expectations=[]))

        report = run(setup, cases, tmp_path)

        assert setup.claude.judges == []
        assert report.cases[0].runs[0].judge is None
        assert report.cases[0].passed == 1

    def test_a_failing_check_fails_the_run_without_an_error(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(
            tmp_path,
            minimal_item(
                expectations=[],
                checks=[{"kind": "file_regex_absent", "glob": "result.txt", "pattern": "fixed"}],
            ),
        )

        report = run(setup, cases, tmp_path)

        (run_result,) = report.cases[0].runs
        assert run_result.error is None
        assert run_result.passed is False
        assert report.cases[0].passed == 0

    def test_a_failed_expectation_fails_the_run(self, setup: Setup, tmp_path: Path) -> None:
        setup.claude.judge = lambda call: completed(call, judge_answer(BREAKS))
        cases = load(tmp_path, minimal_item(expectations=["it is perfect"]))

        report = run(setup, cases, tmp_path)

        assert report.cases[0].runs[0].passed is False
        assert report.cases[0].runs[0].error is None

    def test_a_malformed_judge_answer_fails_the_run_and_keeps_the_raw_answer(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        envelope = json.dumps({"type": "result", "result": "both pass", "is_error": False})
        setup.claude.judge = lambda call: completed(call, envelope)
        cases = load(tmp_path, minimal_item(expectations=["a", "b"]))

        report = run(setup, cases, tmp_path)

        judged = report.cases[0].runs[0].judge
        assert judged is not None
        assert judged.error is not None
        assert judged.raw == "both pass"
        assert report.cases[0].runs[0].passed is False


class TestFailedSessions:
    def failing(self, setup: Setup, tmp_path: Path, *, timeout: float = 7.0) -> tuple[str, Report]:
        cases = load(
            tmp_path,
            minimal_item(
                expectations=["never judged"],
                checks=[{"kind": "no_tool_use", "tools": ["Task"]}],
            ),
        )
        report = run(setup, cases, tmp_path, timeout=timeout)
        error = report.cases[0].runs[0].error
        assert error is not None
        return error, report

    def test_a_non_zero_exit_is_an_error_with_the_stderr_and_nothing_is_graded(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        setup.claude.agent = lambda call: completed(
            call, returncode=1, stderr="boom: out of credit"
        )

        error, report = self.failing(setup, tmp_path)

        run_result = report.cases[0].runs[0]
        assert error.startswith("claude exited 1: boom: out of credit")
        assert run_result.checks == ()
        assert run_result.judge is None
        assert setup.claude.judges == []
        assert run_result.passed is False
        assert report.cases[0].errors == 1

    def test_a_timeout_is_an_error_naming_the_limit_and_keeps_the_partial_transcript(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        partial = assistant_line(tool_use("Edit", path="a")) + "\n"

        def expire(call: Invocation) -> subprocess.CompletedProcess[str]:
            raise subprocess.TimeoutExpired(call.argv, 7.0, output=partial.encode())

        setup.claude.agent = expire

        error, report = self.failing(setup, tmp_path, timeout=7.0)

        run_result = report.cases[0].runs[0]
        assert error.startswith("timed out after 7s")
        assert setup.claude.judges == []
        assert run_result.transcript_path is not None
        assert run_result.transcript_path.read_text(encoding="utf-8") == partial

    def test_an_error_result_event_is_an_error_even_with_exit_zero(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        stream = "\n".join(
            [
                assistant_line(text_block("gave up")),
                result_line(is_error=True, subtype="error_max_turns", result="Turn limit"),
            ]
        )
        setup.claude.agent = lambda call: completed(call, stream)

        error, _ = self.failing(setup, tmp_path)

        assert "the session ended with an error (error_max_turns)" in error
        assert "Turn limit" in error
        assert setup.claude.judges == []

    def test_output_without_a_result_event_is_an_error(self, setup: Setup, tmp_path: Path) -> None:
        setup.claude.agent = lambda call: completed(call, "killed by the OOM reaper\n")

        error, _ = self.failing(setup, tmp_path)

        assert "no-result-event" in error

    def test_one_errored_run_does_not_stop_the_others(self, setup: Setup, tmp_path: Path) -> None:
        outcomes = iter([1, 0])

        def flaky(call: Invocation) -> subprocess.CompletedProcess[str]:
            code = next(outcomes)
            return completed(
                call, success_stream() if code == 0 else "", returncode=code, stderr="x"
            )

        setup.claude.agent = flaky
        cases = load(tmp_path, minimal_item(expectations=[]))

        report = run(setup, cases, tmp_path, repeat=2)

        runs = report.cases[0].runs
        assert [(r.repeat, r.error is not None) for r in runs] == [(1, True), (2, False)]
        assert report.cases[0].passed == 1


class TestRepeatsAndParallelism:
    @pytest.mark.parametrize("jobs", [1, 3])
    def test_every_case_runs_repeat_times_in_its_own_workspace_and_reports_in_order(
        self, setup: Setup, tmp_path: Path, jobs: int
    ) -> None:
        cases = load(
            tmp_path,
            minimal_item(id=1, expectations=[]),
            minimal_item(id=2, expectations=[]),
        )

        report = run(setup, cases, tmp_path, repeat=3, jobs=jobs)

        workspaces = [invocation.cwd for invocation in setup.claude.agents]
        assert len(workspaces) == 6
        assert len(set(workspaces)) == 6
        assert [result.case.key for result in report.cases] == ["suite/1", "suite/2"]
        assert [[r.repeat for r in result.runs] for result in report.cases] == [[1, 2, 3]] * 2
        assert all(result.passed == 3 for result in report.cases)

    def test_artefacts_of_each_run_are_kept_apart(self, setup: Setup, tmp_path: Path) -> None:
        cases = load(tmp_path, minimal_item(id="a/b c", expectations=[]))

        run(setup, cases, tmp_path, repeat=2)

        artefacts = tmp_path / "out" / "r-artefacts"
        transcripts = sorted(
            path.relative_to(artefacts) for path in artefacts.rglob("transcript.jsonl")
        )
        suite = f"suite-{slug_hash('suite')}"
        case = f"a-b-c-{slug_hash('a/b c')}"
        assert transcripts == [
            Path(suite) / case / "run-1" / "transcript.jsonl",
            Path(suite) / case / "run-2" / "transcript.jsonl",
        ]

    def test_ids_that_sanitise_alike_keep_their_own_transcripts(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        setup.claude.agent = lambda call: completed(call, success_stream(call.input or ""))
        cases = load(
            tmp_path,
            minimal_item(id="a b", prompt="first prompt", expectations=[]),
            minimal_item(id="a-b", prompt="second prompt", expectations=[]),
        )

        report = run(setup, cases, tmp_path)

        first, second = (result.runs[0].transcript_path for result in report.cases)
        assert first is not None
        assert second is not None
        assert first.parent.parent != second.parent.parent
        for path in (first, second):
            assert re.fullmatch(r"a-b-[0-9a-f]{8}", path.parent.parent.name)
        assert "first prompt" in first.read_text(encoding="utf-8")
        assert "second prompt" in second.read_text(encoding="utf-8")
        assert "second prompt" not in first.read_text(encoding="utf-8")

    def test_an_id_of_dots_stays_inside_the_artefacts_directory(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(tmp_path, minimal_item(id="..", expectations=[]))

        report = run(setup, cases, tmp_path)

        transcript = report.cases[0].runs[0].transcript_path
        assert transcript is not None
        assert (tmp_path / "out" / "r-artefacts").resolve() in transcript.resolve().parents


class TestSetupFailures:
    def test_a_missing_claude_binary_is_a_setup_error_before_anything_runs(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(shutil, "which", lambda *_args, **_kwargs: None)
        cases = load(tmp_path, minimal_item())

        with pytest.raises(SetupError, match="claude CLI is not on PATH"):
            run(setup, cases, tmp_path)
        assert setup.deployments == []

    def test_no_credential_is_an_authentication_error_that_does_not_name_a_token(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv(OAUTH_VARIABLE)
        monkeypatch.setattr(
            shutil, "which", lambda name, *_args: FAKE_CLAUDE if name == "claude" else None
        )
        cases = load(tmp_path, minimal_item())

        with pytest.raises(AuthenticationError) as raised:
            run(setup, cases, tmp_path)

        assert CREDENTIAL not in str(raised.value)
        assert setup.claude.agents == []

    def test_a_ref_that_names_no_commit_is_a_setup_error(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(tmp_path, minimal_item())

        with pytest.raises(SetupError, match="does not name a commit"):
            run(setup, cases, tmp_path, ref="no-such-branch")
        assert setup.claude.agents == []

    def test_a_commit_lookup_that_times_out_is_a_setup_error_before_any_session(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def expire(argv: list[str], **kwargs: Unpack[RunKwargs]) -> Completed:
            if "rev-parse" in argv:
                raise subprocess.TimeoutExpired(argv, 120)
            return setup.claude(argv, **kwargs)

        monkeypatch.setattr(subprocess, "run", expire)
        cases = load(tmp_path, minimal_item())

        with pytest.raises(SetupError, match=r"did not finish within 120s"):
            run(setup, cases, tmp_path)

        assert setup.claude.agents == []
        assert setup.claude.judges == []
        assert setup.claude.auth == []
        assert setup.deployments == []

    def test_a_refused_login_stops_the_run_before_any_case(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def refuse(argv: list[str], **kwargs: Unpack[RunKwargs]) -> Completed:
            if argv[0] == FAKE_CLAUDE and argv[1:3] == ["auth", "status"]:
                return subprocess.CompletedProcess(argv, 1, stdout="not logged in", stderr="")
            return setup.claude(argv, **kwargs)

        monkeypatch.setattr(subprocess, "run", refuse)
        cases = load(tmp_path, minimal_item())

        with pytest.raises(AuthenticationError, match="no usable login"):
            run(setup, cases, tmp_path)
        assert setup.claude.agents == []

    def test_the_operators_home_is_never_the_home_of_a_session(
        self, setup: Setup, tmp_path: Path
    ) -> None:
        cases = load(tmp_path, minimal_item())

        run(setup, cases, tmp_path)

        homes = {
            invocation.env["HOME"]
            for invocation in [*setup.claude.agents, *setup.claude.judges, *setup.claude.auth]
        }
        assert homes
        assert os.path.realpath(str(REAL_HOME)) not in {os.path.realpath(home) for home in homes}
