from __future__ import annotations

import ast
import contextlib
import errno
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from io import StringIO
from pathlib import Path
from typing import TYPE_CHECKING, NoReturn, TextIO

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Sequence
    from types import FrameType, ModuleType

type JsonValue = bool | int | str | list[JsonValue] | dict[str, JsonValue] | None

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts/openbao-backup.py"
EXAMPLE = REPO_ROOT / "roles/devbox/files/.config/openbao-backup/config.json.example"
TIMESTAMP = "2026-11-26T10:00:00+01:00"
HOST = "example-server"
PREFIX = f"{TIMESTAMP} openbao-backup {HOST}"
STOP_DEADLINE_SECONDS = 15.0
NOW = datetime(2026, 11, 26, 9, 0, 0, tzinfo=UTC)
UTC_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
BACKUP_TASK = "sys:providers:openbao:backup"
STALE_MESSAGE = (
    f"Secret ID status of {HOST} is over 3 days old: look for the failed runs in the log."
)
RECONCILE = f"task sys:providers:openbao:reconcile-automation-policy HOST={HOST}"
ROTATE = f"task sys:providers:openbao:rotate-automation-secret-id HOST={HOST}"


def _load_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("openbao_backup", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


backup = _load_module()


@dataclass
class Call:
    argv: list[str]
    cwd: Path
    timeout: float


@dataclass
class FakeRunner:
    code: int = 0
    raises: Exception | None = None
    writes: str = ""
    calls: list[Call] = field(default_factory=list)

    def run(self, argv: Sequence[str], *, cwd: Path, output: TextIO, timeout: float) -> int:
        self.calls.append(Call(list(argv), cwd, timeout))
        output.write(self.writes)
        output.flush()
        if self.raises is not None:
            raise self.raises
        return self.code


@dataclass(frozen=True)
class Posted:
    key: str
    severity: str
    title: str
    body: str


@dataclass
class FakeInbox:
    raises: Exception | None = None
    posted: list[Posted] = field(default_factory=list)

    def post(self, report) -> None:
        self.posted.append(Posted(report.key, report.severity, report.title, report.body))
        if self.raises is not None:
            raise self.raises

    @property
    def messages(self) -> list[str]:
        return [entry.body for entry in self.posted]


@dataclass
class Setup:
    config: Path
    log: Path
    checkout: Path
    backups: Path

    @property
    def status(self) -> Path:
        return self.backups / HOST / backup.AUTOMATION_STATUS_FILE


def _make_setup(root: Path) -> Setup:
    checkout = root / "server-repo"
    checkout.mkdir()
    (checkout / backup.TASKFILE).write_text("version: '3'\n", encoding="utf-8")
    config = root / "config.json"
    config.write_text(
        json.dumps({"checkout": str(checkout), "inventory_host": HOST}), encoding="utf-8"
    )
    return Setup(
        config=config,
        log=root / "Logs" / "openbao-backup.log",
        checkout=checkout,
        backups=root / "backups",
    )


@pytest.fixture
def setup(tmp_path: Path) -> Setup:
    return _make_setup(tmp_path)


def _main(
    setup: Setup,
    *extra: str,
    runner: FakeRunner | None = None,
    inbox: FakeInbox | None = None,
    now: datetime = NOW,
    stdout: StringIO | None = None,
    stderr: StringIO | None = None,
) -> int:
    return backup.main(
        [
            "--config",
            str(setup.config),
            "--log",
            str(setup.log),
            "--backups",
            str(setup.backups),
            *extra,
        ],
        runner=runner,
        inbox=FakeInbox() if inbox is None else inbox,
        clock=lambda: TIMESTAMP,
        utc_now=lambda: now,
        stdout=StringIO() if stdout is None else stdout,
        stderr=StringIO() if stderr is None else stderr,
    )


def _read_log(setup: Setup) -> list[str]:
    return setup.log.read_text(encoding="utf-8").splitlines() if setup.log.exists() else []


def _run(
    setup: Setup, runner: FakeRunner, *extra: str, inbox: FakeInbox | None = None
) -> tuple[int, list[str]]:
    code = _main(setup, *extra, runner=runner, inbox=inbox)
    return code, _read_log(setup)


def _status_line(setup: Setup) -> str:
    return f"{PREFIX}: secret ID status not checked: no {setup.status}"


def _result_lines(setup: Setup, lines: list[str]) -> list[str]:
    assert lines
    assert lines[-1] == _status_line(setup)
    return lines[:-1]


def _iso(moment: datetime) -> str:
    return moment.strftime(UTC_FORMAT)


def _status_document(**overrides: JsonValue) -> dict[str, JsonValue]:
    document: dict[str, JsonValue] = {
        "checked_at": _iso(NOW),
        "lookup": "ok",
        "expires_at": _iso(NOW + timedelta(days=30)),
    }
    document.update(overrides)
    return document


def _write_status(setup: Setup, document: JsonValue) -> None:
    setup.status.parent.mkdir(parents=True, exist_ok=True)
    setup.status.write_text(json.dumps(document), encoding="utf-8")


def _valid_document(**overrides: JsonValue) -> dict[str, JsonValue]:
    document: dict[str, JsonValue] = {"checkout": "/srv/server-repo", "inventory_host": HOST}
    document.update(overrides)
    return document


def _without(document: dict[str, JsonValue], key: str) -> dict[str, JsonValue]:
    return {name: value for name, value in document.items() if name != key}


def _write(path: Path, document: JsonValue) -> Path:
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


class TestLoadConfig:
    def test_example_config_is_valid(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HOME", str(tmp_path))

        config = backup.load_config(EXAMPLE)

        assert config.inventory_host == "example-server"
        assert config.checkout == tmp_path / "Projects/remote_server_setup/base"
        assert "~" not in str(config.checkout)

    def test_command_is_the_task_with_the_host_argument(self) -> None:
        config = backup.Config(checkout=Path("/srv/repo"), inventory_host=HOST)

        assert config.command == ["task", BACKUP_TASK, f"HOST={HOST}"]

    @pytest.mark.parametrize(
        "host", ["example-server", "a", "Srv1", "host.example.com", "web_01", "9lives", "a-b.c_d"]
    )
    def test_accepts_plain_host_names(self, tmp_path: Path, host: str) -> None:
        path = _write(tmp_path / "c.json", _valid_document(inventory_host=host))

        assert backup.load_config(path).inventory_host == host

    def test_tilde_checkout_is_expanded(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HOME", str(tmp_path))
        path = _write(tmp_path / "c.json", _valid_document(checkout="~/repo"))

        assert backup.load_config(path).checkout == tmp_path / "repo"

    @pytest.mark.parametrize(
        ("document", "pattern"),
        [
            pytest.param([], "JSON object", id="array"),
            pytest.param([_valid_document()], "JSON object", id="array-of-config"),
            pytest.param("checkout", "JSON object", id="string"),
            pytest.param(7, "JSON object", id="number"),
            pytest.param(None, "JSON object", id="null"),
            pytest.param(_valid_document(extra=1), "unknown keys extra", id="unknown-key"),
            pytest.param(
                _valid_document(extra=1, other=2), "unknown keys extra, other", id="two-unknown"
            ),
            pytest.param(_without(_valid_document(), "checkout"), "checkout", id="no-checkout"),
            pytest.param(_valid_document(checkout=7), "checkout", id="checkout-number"),
            pytest.param(_valid_document(checkout=None), "checkout", id="checkout-null"),
            pytest.param(_valid_document(checkout=["/srv"]), "checkout", id="checkout-list"),
            pytest.param(_valid_document(checkout=""), "checkout", id="checkout-empty"),
            pytest.param(_valid_document(checkout="server-repo"), "checkout", id="relative"),
            pytest.param(_valid_document(checkout="./server-repo"), "checkout", id="dot-relative"),
            pytest.param(_valid_document(checkout="../server-repo"), "checkout", id="dotdot"),
            pytest.param(
                _without(_valid_document(), "inventory_host"), "inventory_host", id="no-host"
            ),
            pytest.param(_valid_document(inventory_host=""), "inventory_host", id="host-empty"),
            pytest.param(_valid_document(inventory_host="-x"), "inventory_host", id="host-dash"),
            pytest.param(
                _valid_document(inventory_host="-oProxyCommand=x"),
                "inventory_host",
                id="host-option",
            ),
            pytest.param(_valid_document(inventory_host="a b"), "inventory_host", id="host-space"),
            pytest.param(_valid_document(inventory_host=" a"), "inventory_host", id="host-lead"),
            pytest.param(_valid_document(inventory_host="a\n"), "inventory_host", id="host-nl"),
            pytest.param(_valid_document(inventory_host="a=b"), "inventory_host", id="host-eq"),
            pytest.param(_valid_document(inventory_host="a;b"), "inventory_host", id="host-semi"),
            pytest.param(_valid_document(inventory_host=".a"), "inventory_host", id="host-dot"),
            pytest.param(_valid_document(inventory_host=7), "inventory_host", id="host-number"),
            pytest.param(_valid_document(inventory_host=None), "inventory_host", id="host-null"),
        ],
    )
    def test_invalid_document_raises_config_error(
        self, tmp_path: Path, document: JsonValue, pattern: str
    ) -> None:
        path = _write(tmp_path / "c.json", document)

        with pytest.raises(backup.ConfigError, match=pattern) as raised:
            backup.load_config(path)

        assert not isinstance(raised.value, backup.ConfigMissingError)

    def test_missing_file_raises_the_not_configured_error(self, tmp_path: Path) -> None:
        with pytest.raises(backup.ConfigMissingError, match="not configured"):
            backup.load_config(tmp_path / "absent.json")

    @pytest.mark.parametrize("text", ["", "{", "{'checkout': 1}", "nope"])
    def test_malformed_json_raises_config_error(self, tmp_path: Path, text: str) -> None:
        path = tmp_path / "c.json"
        path.write_text(text, encoding="utf-8")

        with pytest.raises(backup.ConfigError, match="not valid JSON") as raised:
            backup.load_config(path)

        assert not isinstance(raised.value, backup.ConfigMissingError)

    def test_undecodable_bytes_raise_config_error(self, tmp_path: Path) -> None:
        path = tmp_path / "c.json"
        path.write_bytes(b'{"checkout": "\xff\xfe"}')

        with pytest.raises(backup.ConfigError) as raised:
            backup.load_config(path)

        assert not isinstance(raised.value, backup.ConfigMissingError)

    def test_unreadable_path_raises_config_error_not_missing(self, tmp_path: Path) -> None:
        with pytest.raises(backup.ConfigError, match="cannot read") as raised:
            backup.load_config(tmp_path)

        assert not isinstance(raised.value, backup.ConfigMissingError)

    def test_checkout_of_an_unknown_user_is_a_config_error(self, tmp_path: Path) -> None:
        path = _write(
            tmp_path / "c.json", _valid_document(checkout="~no-such-user-openbao-backup/repo")
        )

        with pytest.raises(backup.ConfigError, match="checkout"):
            backup.load_config(path)


class TestRequireCheckout:
    def test_accepts_a_directory_with_a_taskfile(self, setup: Setup) -> None:
        backup.require_checkout(
            backup.Config(checkout=setup.checkout, inventory_host=HOST),
        )

    def test_rejects_a_directory_without_a_taskfile(self, tmp_path: Path) -> None:
        with pytest.raises(backup.ConfigError, match=r"Taskfile\.yml"):
            backup.require_checkout(backup.Config(checkout=tmp_path, inventory_host=HOST))

    def test_rejects_a_taskfile_that_is_a_directory(self, tmp_path: Path) -> None:
        (tmp_path / backup.TASKFILE).mkdir()

        with pytest.raises(backup.ConfigError, match=r"Taskfile\.yml"):
            backup.require_checkout(backup.Config(checkout=tmp_path, inventory_host=HOST))

    def test_rejects_a_checkout_that_does_not_exist(self, tmp_path: Path) -> None:
        with pytest.raises(backup.ConfigError, match=r"Taskfile\.yml"):
            backup.require_checkout(backup.Config(checkout=tmp_path / "gone", inventory_host=HOST))


class TestNormalRunConfig:
    def test_missing_config_logs_one_line_and_exits_zero(self, setup: Setup) -> None:
        setup.config.unlink()
        runner = FakeRunner()
        inbox = FakeInbox()

        code = _main(setup, runner=runner, inbox=inbox)

        assert code == 0
        assert runner.calls == []
        assert inbox.messages == []
        lines = _read_log(setup)
        assert len(lines) == 1
        assert lines[0].startswith(f"{TIMESTAMP} openbao-backup: not configured")

    @pytest.mark.parametrize(
        ("text", "fragment"),
        [
            ("{", "is not valid JSON"),
            ("[]", "must hold a JSON object"),
            (json.dumps({"checkout": "/srv/repo"}), "inventory_host"),
            (json.dumps({"checkout": "rel", "inventory_host": HOST}), "checkout"),
        ],
    )
    def test_invalid_config_logs_one_line_and_exits_two(
        self, setup: Setup, text: str, fragment: str
    ) -> None:
        setup.config.write_text(text, encoding="utf-8")
        runner = FakeRunner()
        inbox = FakeInbox()

        code = _main(setup, runner=runner, inbox=inbox)

        assert code == 2
        assert runner.calls == []
        lines = _read_log(setup)
        assert len(lines) == 1
        assert lines[0].startswith(f"{TIMESTAMP} openbao-backup: ")
        assert fragment in lines[0]
        (entry,) = inbox.posted
        assert (entry.key, entry.severity) == ("config", "critical")
        assert entry.title == "OpenBao backup config is invalid"
        assert fragment in entry.body
        assert str(setup.log) in entry.body

    def test_invalid_config_with_a_failing_inbox_still_exits_two(self, setup: Setup) -> None:
        setup.config.write_text("{", encoding="utf-8")
        inbox = FakeInbox(raises=backup.InboxError("cannot write an entry"))

        code = _main(setup, runner=FakeRunner(), inbox=inbox)

        assert code == 2
        lines = _read_log(setup)
        assert len(lines) == 2
        assert lines[1] == f"{TIMESTAMP} openbao-backup: inbox entry failed: cannot write an entry"

    def test_config_problem_appends_to_an_existing_log(self, setup: Setup) -> None:
        setup.config.unlink()
        setup.log.parent.mkdir()
        setup.log.write_text("earlier\n", encoding="utf-8")

        _main(setup, runner=FakeRunner())

        lines = _read_log(setup)
        assert lines[0] == "earlier"
        assert len(lines) == 2


class TestCheckConfig:
    def test_missing_config_reports_on_stderr_and_writes_no_log(self, setup: Setup) -> None:
        setup.config.unlink()
        runner = FakeRunner()
        inbox = FakeInbox()
        stderr = StringIO()
        stdout = StringIO()

        code = _main(
            setup, "--check-config", runner=runner, inbox=inbox, stdout=stdout, stderr=stderr
        )

        assert code == 2
        assert "not configured" in stderr.getvalue()
        assert stdout.getvalue() == ""
        assert runner.calls == []
        assert inbox.messages == []
        assert not setup.log.parent.exists()

    def test_checkout_without_taskfile_reports_on_stderr_and_writes_no_log(
        self, setup: Setup
    ) -> None:
        (setup.checkout / backup.TASKFILE).unlink()
        runner = FakeRunner()
        inbox = FakeInbox()
        stderr = StringIO()
        stdout = StringIO()

        code = _main(
            setup, "--check-config", runner=runner, inbox=inbox, stdout=stdout, stderr=stderr
        )

        assert code == 2
        assert backup.TASKFILE in stderr.getvalue()
        assert str(setup.checkout) in stderr.getvalue()
        assert stdout.getvalue() == ""
        assert runner.calls == []
        assert inbox.messages == []
        assert not setup.log.parent.exists()

    def test_invalid_config_reports_on_stderr_and_writes_no_log(self, setup: Setup) -> None:
        setup.config.write_text("{", encoding="utf-8")
        inbox = FakeInbox()
        stderr = StringIO()

        code = _main(setup, "--check-config", runner=FakeRunner(), inbox=inbox, stderr=stderr)

        assert code == 2
        assert "is not valid JSON" in stderr.getvalue()
        assert inbox.messages == []
        assert not setup.log.parent.exists()

    def test_valid_config_prints_ok_and_does_not_run_the_backup(self, setup: Setup) -> None:
        runner = FakeRunner()
        inbox = FakeInbox()
        stdout = StringIO()
        stderr = StringIO()

        code = _main(
            setup, "--check-config", runner=runner, inbox=inbox, stdout=stdout, stderr=stderr
        )

        assert code == 0
        assert "config ok" in stdout.getvalue()
        assert HOST in stdout.getvalue()
        assert stderr.getvalue() == ""
        assert runner.calls == []
        assert inbox.messages == []
        assert not setup.log.parent.exists()


class TestBackUp:
    def test_runs_the_task_in_the_checkout(self, setup: Setup) -> None:
        runner = FakeRunner()

        code, _ = _run(setup, runner)

        assert code == 0
        (call,) = runner.calls
        assert call.argv == ["task", BACKUP_TASK, f"HOST={HOST}"]
        assert call.cwd == setup.checkout
        assert call.timeout == 900

    def test_success_logs_start_then_result(self, setup: Setup) -> None:
        code, lines = _run(setup, FakeRunner())

        assert code == 0
        assert lines == [
            f"{PREFIX}: start task {BACKUP_TASK} HOST={HOST} in {setup.checkout}",
            f"{PREFIX}: backup ok (exit code 0)",
            _status_line(setup),
        ]

    @pytest.mark.parametrize("task_code", [1, 2, 127, 255, -9])
    def test_task_failure_is_logged_with_its_exit_code(self, setup: Setup, task_code: int) -> None:
        code, lines = _run(setup, FakeRunner(code=task_code))
        lines = _result_lines(setup, lines)

        assert code == 1
        assert lines[-1] == f"{PREFIX}: backup failed (exit code {task_code})"
        assert len(lines) == 2

    def test_timeout_is_logged_and_fails(self, setup: Setup) -> None:
        runner = FakeRunner(raises=subprocess.TimeoutExpired(["task"], 900))

        code, lines = _run(setup, runner)
        lines = _result_lines(setup, lines)

        assert code == 1
        assert lines[-1] == f"{PREFIX}: timed out after 900 s; task stopped"

    def test_missing_task_binary_is_logged_with_the_path(
        self, setup: Setup, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("PATH", "/nowhere/bin:/also/nowhere")
        runner = FakeRunner(raises=FileNotFoundError(2, "No such file or directory", "task"))

        code, lines = _run(setup, runner)
        lines = _result_lines(setup, lines)

        assert code == 1
        assert lines[-1] == f"{PREFIX}: task not found on PATH (/nowhere/bin:/also/nowhere)"

    def test_other_os_error_is_logged_with_its_reason(self, setup: Setup) -> None:
        runner = FakeRunner(raises=PermissionError(13, "Permission denied", "task"))

        code, lines = _run(setup, runner)
        lines = _result_lines(setup, lines)

        assert code == 1
        assert lines[-1] == f"{PREFIX}: cannot start task: Permission denied"

    def test_os_error_without_a_reason_falls_back_to_its_text(self, setup: Setup) -> None:
        code, lines = _run(setup, FakeRunner(raises=OSError("boom")))
        lines = _result_lines(setup, lines)

        assert code == 1
        assert lines[-1] == f"{PREFIX}: cannot start task: boom"

    def test_checkout_without_taskfile_at_run_time_fails_without_running(
        self, setup: Setup
    ) -> None:
        (setup.checkout / backup.TASKFILE).unlink()
        runner = FakeRunner()

        code, lines = _run(setup, runner)
        lines = _result_lines(setup, lines)

        assert code == 1
        assert runner.calls == []
        assert backup.TASKFILE in lines[-1]
        assert str(setup.checkout) in lines[-1]
        assert lines[-1].startswith(f"{PREFIX}: ")

    def test_runner_output_lands_between_the_start_and_result_lines(self, setup: Setup) -> None:
        runner = FakeRunner(code=2, writes="snapshot saved\nverify failed\n")

        _, lines = _run(setup, runner)
        lines = _result_lines(setup, lines)

        assert lines[0].endswith(f"start task {BACKUP_TASK} HOST={HOST} in {setup.checkout}")
        assert lines[1:3] == ["snapshot saved", "verify failed"]
        assert lines[3] == f"{PREFIX}: backup failed (exit code 2)"
        assert len(lines) == 4

    def test_output_survives_a_runner_that_then_raises(self, setup: Setup) -> None:
        runner = FakeRunner(
            raises=subprocess.TimeoutExpired(["task"], 900), writes="partial progress\n"
        )

        _, lines = _run(setup, runner)
        lines = _result_lines(setup, lines)

        assert lines[1] == "partial progress"
        assert lines[2].endswith("timed out after 900 s; task stopped")

    def test_runs_append_to_the_same_log(self, setup: Setup) -> None:
        _run(setup, FakeRunner())
        _, lines = _run(setup, FakeRunner())

        assert len(lines) == 6
        assert lines.count(_status_line(setup)) == 2


class TestRotateLog:
    def test_log_over_the_limit_is_rotated_before_the_run(self, setup: Setup) -> None:
        setup.log.parent.mkdir(parents=True)
        setup.log.write_text("x" * (backup.LOG_MAX_BYTES + 1), encoding="utf-8")

        _, lines = _run(setup, FakeRunner())

        rotated = setup.log.with_name("openbao-backup.log.1")
        assert rotated.stat().st_size == backup.LOG_MAX_BYTES + 1
        lines = _result_lines(setup, lines)
        assert len(lines) == 2
        assert lines[0].startswith(PREFIX)

    def test_log_at_the_limit_is_kept(self, setup: Setup) -> None:
        setup.log.parent.mkdir(parents=True)
        setup.log.write_text("x" * backup.LOG_MAX_BYTES, encoding="utf-8")

        _run(setup, FakeRunner())

        assert not setup.log.with_name("openbao-backup.log.1").exists()
        assert setup.log.stat().st_size > backup.LOG_MAX_BYTES

    def test_rotation_replaces_an_earlier_rotated_log(self, setup: Setup) -> None:
        setup.log.parent.mkdir(parents=True)
        rotated = setup.log.with_name("openbao-backup.log.1")
        rotated.write_text("old", encoding="utf-8")
        setup.log.write_text("y" * (backup.LOG_MAX_BYTES + 1), encoding="utf-8")

        _run(setup, FakeRunner())

        assert rotated.read_text(encoding="utf-8") == "y" * (backup.LOG_MAX_BYTES + 1)

    def test_config_problem_also_rotates_an_oversized_log(self, setup: Setup) -> None:
        setup.config.unlink()
        setup.log.parent.mkdir()
        setup.log.write_text("x" * (backup.LOG_MAX_BYTES + 1), encoding="utf-8")

        _main(setup, runner=FakeRunner())

        assert setup.log.with_name("openbao-backup.log.1").exists()
        assert len(_read_log(setup)) == 1


def _install_task(bin_dir: Path, body: str) -> None:
    bin_dir.mkdir()
    executable = bin_dir / "task"
    executable.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
    executable.chmod(0o755)


class TestMainWithTheRealRunner:
    def test_task_output_is_ordered_between_start_and_result(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        bin_dir = tmp_path / "bin"
        _install_task(
            bin_dir,
            'echo "args: $*"; echo "cwd: $(pwd -P)"; echo "to stderr" >&2; echo "last"',
        )
        monkeypatch.setenv("PATH", f"{bin_dir}:/usr/bin:/bin")

        code = _main(setup)

        assert code == 0
        assert _read_log(setup) == [
            f"{PREFIX}: start task {BACKUP_TASK} HOST={HOST} in {setup.checkout}",
            f"args: {BACKUP_TASK} HOST={HOST}",
            f"cwd: {setup.checkout.resolve()}",
            "to stderr",
            "last",
            f"{PREFIX}: backup ok (exit code 0)",
            _status_line(setup),
        ]

    def test_nonzero_exit_of_the_task_fails_the_run(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _install_task(tmp_path / "bin", "echo broken; exit 2")
        monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}:/usr/bin:/bin")

        code = _main(setup)

        assert code == 1
        lines = _result_lines(setup, _read_log(setup))
        assert lines[1] == "broken"
        assert lines[-1] == f"{PREFIX}: backup failed (exit code 2)"

    def test_missing_task_on_the_real_path_is_reported(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        empty = tmp_path / "empty-bin"
        empty.mkdir()
        monkeypatch.setenv("PATH", str(empty))

        code = _main(setup)

        assert code == 1
        lines = _result_lines(setup, _read_log(setup))
        assert lines[-1] == f"{PREFIX}: task not found on PATH ({empty})"


def _wait_gone(pid: int) -> bool:
    deadline = time.monotonic() + STOP_DEADLINE_SECONDS
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.05)
    return False


def _read_pid(path: Path) -> int:
    deadline = time.monotonic() + STOP_DEADLINE_SECONDS
    while time.monotonic() < deadline:
        text = path.read_text(encoding="utf-8").strip() if path.exists() else ""
        if text:
            return int(text)
        time.sleep(0.05)
    message = f"{path} was not written"
    raise AssertionError(message)


def _kill_quietly(pid: int) -> None:
    with contextlib.suppress(ProcessLookupError):
        os.kill(pid, signal.SIGKILL)


class TestSubprocessRunner:
    def test_returns_the_exit_code_and_merges_both_streams_into_the_output(
        self, tmp_path: Path
    ) -> None:
        with (tmp_path / "out.log").open("w+", encoding="utf-8") as output:
            code = backup.SubprocessRunner().run(
                ["sh", "-c", "echo out; echo err >&2; pwd -P; exit 3"],
                cwd=tmp_path,
                output=output,
                timeout=30,
            )
            output.seek(0)
            text = output.read()

        assert code == 3
        assert text.splitlines() == ["out", "err", str(tmp_path.resolve())]

    def test_missing_executable_raises_file_not_found(self, tmp_path: Path) -> None:
        with (
            (tmp_path / "out.log").open("w", encoding="utf-8") as output,
            pytest.raises(FileNotFoundError),
        ):
            backup.SubprocessRunner().run(
                ["no-such-executable-openbao-backup"], cwd=tmp_path, output=output, timeout=30
            )

    @pytest.mark.parametrize("ignore_term", [False, True], ids=["term", "ignores-term"])
    def test_timeout_stops_the_whole_process_group(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, ignore_term: bool
    ) -> None:
        monkeypatch.setattr(backup, "TERMINATE_GRACE_SECONDS", 0.5)
        trap = "trap '' TERM\n" if ignore_term else ""
        inner = tmp_path / "inner.sh"
        inner.write_text(f'#!/bin/sh\n{trap}sleep 300 &\necho $! > "$1"\nwait\n', encoding="utf-8")
        grandchild_file = tmp_path / "grandchild.pid"
        child_file = tmp_path / "child.pid"
        outer = f'{trap}sh "$1" "$2" &\necho $! > "$3"\nwait'
        argv = ["sh", "-c", outer, "sh", str(inner), str(grandchild_file), str(child_file)]
        pids: list[int] = []
        try:
            with (
                (tmp_path / "out.log").open("w", encoding="utf-8") as output,
                pytest.raises(subprocess.TimeoutExpired),
            ):
                backup.SubprocessRunner().run(argv, cwd=tmp_path, output=output, timeout=3)
            pids = [_read_pid(child_file), _read_pid(grandchild_file)]

            assert [_wait_gone(pid) for pid in pids] == [True, True]
        finally:
            for pid in pids:
                _kill_quietly(pid)


def _exists(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def _alive_after(pids: Sequence[int], seconds: float) -> list[int]:
    deadline = time.monotonic() + seconds
    alive = [pid for pid in pids if _exists(pid)]
    while alive and time.monotonic() < deadline:
        time.sleep(0.05)
        alive = [pid for pid in alive if _exists(pid)]
    return alive


TASK_MARKER = "task-output-marker"
SIGTERM_MARGIN_SECONDS = 2.0


SILENT_DRIVER = """\
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("openbao_backup", sys.argv[1])
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)


class SilentInbox:
    def post(self, report):
        pass


raise SystemExit(module.main(sys.argv[2:], inbox=SilentInbox()))
"""


@dataclass
class SigtermRun:
    survivors: list[int]
    log_lines: list[str]
    exit_code: int | None
    status_note: str


@pytest.fixture(scope="class")
def sigterm_run(tmp_path_factory: pytest.TempPathFactory) -> Iterator[SigtermRun]:
    root = tmp_path_factory.mktemp("sigterm")
    run_setup = _make_setup(root)
    leader_file = root / "leader.pid"
    sleeper_file = root / "sleeper.pid"
    bin_dir = root / "bin"
    _install_task(
        bin_dir,
        f'echo $$ > "{leader_file}"\necho {TASK_MARKER}\nsleep 120 &\n'
        f'echo $! > "{sleeper_file}"\nwait',
    )
    env = {**os.environ, "PATH": f"{bin_dir}:/usr/bin:/bin"}
    driver = root / "driver.py"
    driver.write_text(SILENT_DRIVER, encoding="utf-8")
    process = subprocess.Popen(
        [
            sys.executable,
            str(driver),
            str(SCRIPT),
            "--config",
            str(run_setup.config),
            "--log",
            str(run_setup.log),
            "--backups",
            str(run_setup.backups),
        ],
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    pids: list[int] = []
    try:
        pids = [_read_pid(leader_file), _read_pid(sleeper_file)]
        process.send_signal(signal.SIGTERM)
        deadline = backup.TERMINATE_GRACE_SECONDS + SIGTERM_MARGIN_SECONDS
        with contextlib.suppress(subprocess.TimeoutExpired):
            process.wait(timeout=deadline)
        survivors = _alive_after(pids, deadline)
        lines = (
            run_setup.log.read_text(encoding="utf-8").splitlines() if run_setup.log.exists() else []
        )
        yield SigtermRun(
            survivors=survivors,
            log_lines=lines,
            exit_code=process.poll(),
            status_note=_status_line(run_setup).removeprefix(f"{TIMESTAMP} "),
        )
    finally:
        if pids:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(pids[0], signal.SIGKILL)
        for pid in pids:
            _kill_quietly(pid)
        if process.poll() is None:
            process.kill()
        process.wait()


class TestSigtermDuringRun:
    def test_no_process_of_the_task_session_outlives_the_script(
        self, sigterm_run: SigtermRun
    ) -> None:
        assert sigterm_run.survivors == []

    def test_the_stop_is_logged_after_the_task_output(self, sigterm_run: SigtermRun) -> None:
        lines = sigterm_run.log_lines

        assert TASK_MARKER in lines
        assert lines[-1].endswith(sigterm_run.status_note)
        assert lines[-2].endswith(f"openbao-backup {HOST}: stopped by signal SIGTERM; task stopped")

    def test_the_script_exits_with_the_failure_code(self, sigterm_run: SigtermRun) -> None:
        assert sigterm_run.exit_code == 1


class TestTimeoutWithSurvivingGroupMember:
    def test_member_that_ignores_term_is_killed_after_the_leader_exits(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(backup, "TERMINATE_GRACE_SECONDS", 0.5)
        inner = tmp_path / "inner.sh"
        inner.write_text(
            "#!/bin/sh\ntrap '' TERM\necho $$ > \"$1\"\nwhile :; do sleep 1; done\n",
            encoding="utf-8",
        )
        inner_file = tmp_path / "inner.pid"
        outer = 'sh "$1" "$2" &\nwait'
        argv = ["sh", "-c", outer, "sh", str(inner), str(inner_file)]
        pids: list[int] = []
        try:
            with (
                (tmp_path / "out.log").open("w", encoding="utf-8") as output,
                pytest.raises(subprocess.TimeoutExpired),
            ):
                backup.SubprocessRunner().run(argv, cwd=tmp_path, output=output, timeout=3)
            pids = [_read_pid(inner_file)]

            assert _alive_after(pids, 5.0) == []
        finally:
            for pid in pids:
                _kill_quietly(pid)


def _kill_recorded(pid_file: Path) -> None:
    text = pid_file.read_text(encoding="utf-8").strip() if pid_file.exists() else ""
    if text:
        _kill_quietly(int(text))


@pytest.fixture
def killpg_denied_after_sigterm(monkeypatch: pytest.MonkeyPatch) -> None:
    real_killpg = os.killpg
    terminated = False

    def killpg(pgid: int, signum: int) -> None:
        nonlocal terminated
        if terminated:
            raise PermissionError(errno.EPERM, "Operation not permitted")
        terminated = terminated or signum == signal.SIGTERM
        real_killpg(pgid, signum)

    monkeypatch.setattr(backup.os, "killpg", killpg)
    monkeypatch.setattr(backup, "TERMINATE_GRACE_SECONDS", 0.5)


@pytest.mark.usefixtures("killpg_denied_after_sigterm")
class TestStopWhenTheGroupHoldsOnlyZombies:
    def test_the_runner_still_raises_the_timeout(self, tmp_path: Path) -> None:
        pid_file = tmp_path / "task.pid"
        argv = ["sh", "-c", 'echo $$ > "$1"; exec sleep 300', "sh", str(pid_file)]
        try:
            with (
                (tmp_path / "out.log").open("w", encoding="utf-8") as output,
                pytest.raises(subprocess.TimeoutExpired),
            ):
                backup.SubprocessRunner().run(argv, cwd=tmp_path, output=output, timeout=1)
        finally:
            _kill_recorded(pid_file)

    def test_the_log_names_the_timeout_not_a_start_failure(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        pid_file = tmp_path / "task.pid"
        _install_task(tmp_path / "bin", f'echo $$ > "{pid_file}"\nexec sleep 300')
        monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}:/usr/bin:/bin")
        monkeypatch.setattr(backup, "RUN_TIMEOUT_SECONDS", 1)
        try:
            code = _main(setup)
        finally:
            _kill_recorded(pid_file)

        assert code == 1
        lines = _result_lines(setup, _read_log(setup))
        assert lines[-1] == f"{PREFIX}: timed out after 1 s; task stopped"


class TestSigtermHandlerIsRestored:
    @pytest.fixture
    def sentinel(self) -> Iterator[Callable[[int, FrameType | None], None]]:
        def handler(_signum: int, _frame: FrameType | None) -> None:
            return None

        original = signal.getsignal(signal.SIGTERM)
        signal.signal(signal.SIGTERM, handler)
        try:
            yield handler
        finally:
            signal.signal(signal.SIGTERM, original if original is not None else signal.SIG_DFL)

    @pytest.mark.parametrize(
        ("argv", "timeout", "expected"),
        [
            pytest.param(["sh", "-c", "exit 0"], 30, None, id="exit-zero"),
            pytest.param(["sleep", "300"], 0.5, subprocess.TimeoutExpired, id="timeout"),
            pytest.param(
                ["no-such-executable-openbao-backup"], 30, FileNotFoundError, id="missing-binary"
            ),
        ],
    )
    def test_the_previous_handler_is_back_after_the_run(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        sentinel: Callable[[int, FrameType | None], None],
        argv: list[str],
        timeout: float,
        expected: type[Exception] | None,
    ) -> None:
        monkeypatch.setattr(backup, "TERMINATE_GRACE_SECONDS", 0.5)
        with (tmp_path / "out.log").open("w", encoding="utf-8") as output:
            if expected is None:
                backup.SubprocessRunner().run(argv, cwd=tmp_path, output=output, timeout=timeout)
            else:
                with pytest.raises(expected):
                    backup.SubprocessRunner().run(
                        argv, cwd=tmp_path, output=output, timeout=timeout
                    )

        assert signal.getsignal(signal.SIGTERM) is sentinel


class TestTildeOfAnUnknownUserInArguments:
    @pytest.mark.parametrize("option", ["--config", "--log", "--backups"])
    @pytest.mark.parametrize("check_config", [True, False], ids=["check-config", "run"])
    def test_is_a_usage_error_not_a_traceback(
        self, tmp_path: Path, option: str, *, check_config: bool
    ) -> None:
        run_setup = _make_setup(tmp_path)
        empty_bin = tmp_path / "empty-bin"
        empty_bin.mkdir()
        bad = "~no-such-user-openbao-backup/c.json"
        arguments = {
            "--config": str(run_setup.config),
            "--log": str(run_setup.log),
            "--backups": str(run_setup.backups),
        }
        arguments[option] = bad
        argv = [sys.executable, str(SCRIPT)]
        for name, value in arguments.items():
            argv += [name, value]
        if check_config:
            argv.append("--check-config")

        result = subprocess.run(
            argv,
            env={**os.environ, "HOME": str(tmp_path), "PATH": str(empty_bin)},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

        assert "Traceback" not in result.stderr
        assert result.returncode == 2
        assert result.stderr.startswith("openbao-backup:")


def _failure_message(setup: Setup, outcome: str) -> str:
    return f"OpenBao backup of {HOST}: {outcome}. See {setup.log}."


def _subject() -> str:
    return f"Automation secret ID of {HOST}"


def _steps(setup: Setup, *tasks: str) -> str:
    return f"In {setup.checkout} run " + ", then ".join(f'"{task}"' for task in tasks) + "."


def _posted(setup: Setup, key: str, severity: str, message: str, detail: str = "") -> Posted:
    text = f"{message} {detail}" if detail else message
    return Posted(key, severity, message, f"{text} See {setup.log}.")


def _failure(setup: Setup, outcome: str) -> Posted:
    return Posted(
        f"backup:{HOST}",
        "critical",
        f"OpenBao backup of {HOST} failed",
        _failure_message(setup, outcome),
    )


def _logged(message: str, detail: str) -> str:
    return f"{PREFIX}: {message} {detail}"


def _with_status(
    setup: Setup,
    document: JsonValue,
    runner: FakeRunner | None = None,
    now: datetime = NOW,
) -> tuple[int, list[str], list[Posted]]:
    _write_status(setup, document)
    inbox = FakeInbox()
    code = _main(setup, runner=FakeRunner() if runner is None else runner, inbox=inbox, now=now)
    return code, _read_log(setup), inbox.posted


class TestFailureEntries:
    @pytest.mark.parametrize(
        ("runner", "outcome"),
        [
            pytest.param(FakeRunner(code=1), "backup failed (exit code 1)", id="exit-code"),
            pytest.param(FakeRunner(code=-9), "backup failed (exit code -9)", id="killed-task"),
            pytest.param(
                FakeRunner(raises=subprocess.TimeoutExpired(["task"], 900)),
                "timed out after 900 s; task stopped",
                id="timeout",
            ),
            pytest.param(
                FakeRunner(raises=backup.StoppedBySignalError("SIGTERM")),
                "stopped by signal SIGTERM; task stopped",
                id="signal",
            ),
            pytest.param(
                FakeRunner(raises=FileNotFoundError(2, "No such file or directory", "task")),
                "task not found on PATH",
                id="task-missing",
            ),
            pytest.param(
                FakeRunner(raises=PermissionError(13, "Permission denied", "task")),
                "cannot start task: Permission denied",
                id="task-unstartable",
            ),
        ],
    )
    def test_each_failure_leaves_one_critical_entry_naming_host_and_log(
        self, setup: Setup, runner: FakeRunner, outcome: str
    ) -> None:
        inbox = FakeInbox()

        code, lines = _run(setup, runner, inbox=inbox)

        assert code == 1
        (entry,) = inbox.posted
        assert (entry.key, entry.severity) == (f"backup:{HOST}", "critical")
        assert entry.title == f"OpenBao backup of {HOST} failed"
        assert entry.body.startswith(f"OpenBao backup of {HOST}: ")
        assert outcome in entry.body
        assert entry.body.endswith(f". See {setup.log}.")
        assert any(outcome in line for line in lines[1:])

    def test_checkout_without_taskfile_leaves_one_failure_entry(self, setup: Setup) -> None:
        (setup.checkout / backup.TASKFILE).unlink()
        runner = FakeRunner()
        inbox = FakeInbox()

        code, _ = _run(setup, runner, inbox=inbox)

        assert code == 1
        assert runner.calls == []
        (entry,) = inbox.posted
        assert (entry.key, entry.severity) == (f"backup:{HOST}", "critical")
        assert backup.TASKFILE in entry.body
        assert str(setup.checkout) in entry.body
        assert entry.body.endswith(f"See {setup.log}.")

    def test_a_successful_backup_leaves_no_entry(self, setup: Setup) -> None:
        inbox = FakeInbox()

        code, _ = _run(setup, FakeRunner(), inbox=inbox)

        assert code == 0
        assert inbox.posted == []

    def test_a_failing_inbox_never_changes_the_backup_exit_code(self, setup: Setup) -> None:
        inbox = FakeInbox(raises=backup.InboxError("cannot write an entry"))

        failed, lines = _run(setup, FakeRunner(code=2), inbox=inbox)
        ok, _ = _run(setup, FakeRunner(code=0), inbox=inbox)

        assert (failed, ok) == (1, 0)
        assert lines[-1] == f"{PREFIX}: inbox entry failed: cannot write an entry"

    def test_the_log_path_in_the_entry_is_the_expanded_log_option(
        self, setup: Setup, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        monkeypatch.setenv("HOME", str(tmp_path))
        inbox = FakeInbox()

        backup.main(
            [
                "--config",
                str(setup.config),
                "--log",
                "~/Logs/openbao-backup.log",
                "--backups",
                str(setup.backups),
            ],
            runner=FakeRunner(code=1),
            inbox=inbox,
            clock=lambda: TIMESTAMP,
            utc_now=lambda: NOW,
        )

        (entry,) = inbox.posted
        assert entry.body.endswith(f"See {tmp_path / 'Logs/openbao-backup.log'}.")


def _assert_names_the_missing_task(setup: Setup, outcome: str) -> None:
    assert outcome.startswith("backup failed (exit code 200)")
    assert BACKUP_TASK in outcome
    assert str(setup.checkout) in outcome
    assert "task --list-all" in outcome
    assert "make openbao-backup-push" in outcome


class TestTaskNotFound:
    def test_exit_200_names_the_missing_task_in_the_log_and_one_entry(self, setup: Setup) -> None:
        inbox = FakeInbox()

        code, lines = _run(setup, FakeRunner(code=200), inbox=inbox)

        lines = _result_lines(setup, lines)
        assert code == 1
        assert len(lines) == 2
        outcome = lines[-1].removeprefix(f"{PREFIX}: ")
        assert outcome != lines[-1]
        _assert_names_the_missing_task(setup, outcome)
        assert inbox.posted == [_failure(setup, outcome)]

    @pytest.mark.parametrize("task_code", [199, 201])
    def test_neighbouring_exit_codes_keep_the_plain_message(
        self, setup: Setup, task_code: int
    ) -> None:
        inbox = FakeInbox()

        code, lines = _run(setup, FakeRunner(code=task_code), inbox=inbox)

        outcome = f"backup failed (exit code {task_code})"
        assert code == 1
        assert _result_lines(setup, lines)[-1] == f"{PREFIX}: {outcome}"
        assert inbox.posted == [_failure(setup, outcome)]

    def test_exit_200_of_the_real_runner_names_the_missing_task(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _install_task(tmp_path / "bin", 'echo "task: Task does not exist"; exit 200')
        monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}:/usr/bin:/bin")
        inbox = FakeInbox()

        code = _main(setup, inbox=inbox)

        lines = _result_lines(setup, _read_log(setup))
        assert code == 1
        assert len(lines) == 3
        assert lines[1] == "task: Task does not exist"
        outcome = lines[2].removeprefix(f"{PREFIX}: ")
        assert outcome != lines[2]
        _assert_names_the_missing_task(setup, outcome)
        assert inbox.posted == [_failure(setup, outcome)]

    def test_exit_201_of_the_real_runner_keeps_the_plain_message(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _install_task(tmp_path / "bin", "exit 201")
        monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}:/usr/bin:/bin")
        inbox = FakeInbox()

        code = _main(setup, inbox=inbox)

        outcome = "backup failed (exit code 201)"
        assert code == 1
        assert _result_lines(setup, _read_log(setup))[-1] == f"{PREFIX}: {outcome}"
        assert inbox.posted == [_failure(setup, outcome)]


class TestExpiryFindings:
    @pytest.mark.parametrize(
        ("left", "phrase"),
        [
            pytest.param(timedelta(days=13), "in 13 days", id="13-days"),
            pytest.param(timedelta(days=14), "in 14 days", id="14-days"),
            pytest.param(timedelta(days=1), "in 1 day", id="one-day"),
            pytest.param(timedelta(days=1, seconds=-1), "in less than a day", id="under-a-day"),
            pytest.param(timedelta(seconds=1), "in less than a day", id="one-second"),
        ],
    )
    def test_expiry_within_fourteen_days_is_a_warning_entry_and_logged_after_the_result(
        self, setup: Setup, left: timedelta, phrase: str
    ) -> None:
        expires_at = _iso(NOW + left)

        code, lines, posted = _with_status(setup, _status_document(expires_at=expires_at))

        message = f"{_subject()} expires {phrase}: rotate it."
        detail = f"It expires at {expires_at}. {_steps(setup, ROTATE)}"
        assert code == 0
        assert posted == [_posted(setup, f"secret-id:{HOST}", "warning", message, detail)]
        assert lines[1] == f"{PREFIX}: backup ok (exit code 0)"
        assert lines[2:] == [_logged(message, detail)]

    @pytest.mark.parametrize(
        "left",
        [
            pytest.param(timedelta(days=14, seconds=1), id="14-days-and-a-second"),
            pytest.param(timedelta(days=15), id="15-days"),
            pytest.param(timedelta(days=90), id="90-days"),
        ],
    )
    def test_expiry_beyond_fourteen_days_leaves_no_entry(
        self, setup: Setup, left: timedelta
    ) -> None:
        code, lines, posted = _with_status(setup, _status_document(expires_at=_iso(NOW + left)))

        assert code == 0
        assert posted == []
        assert len(lines) == 2

    @pytest.mark.parametrize(
        "left",
        [
            pytest.param(timedelta(0), id="now"),
            pytest.param(timedelta(seconds=-1), id="one-second-ago"),
            pytest.param(timedelta(days=-40), id="long-ago"),
        ],
    )
    def test_past_expiry_is_reported_as_expired(self, setup: Setup, left: timedelta) -> None:
        expires_at = _iso(NOW + left)

        code, lines, posted = _with_status(setup, _status_document(expires_at=expires_at))

        message = f"{_subject()} has expired: rotate it."
        detail = f"It expires at {expires_at}. {_steps(setup, ROTATE)}"
        assert code == 0
        assert posted == [_posted(setup, f"secret-id:{HOST}", "critical", message, detail)]
        assert lines[2:] == [_logged(message, detail)]

    def test_a_secret_id_that_never_expires_is_reconciled_then_rotated(self, setup: Setup) -> None:
        code, lines, posted = _with_status(setup, _status_document(expires_at=None))

        message = f"{_subject()} never expires: reconcile the policy, then rotate it."
        detail = _steps(setup, RECONCILE, ROTATE)
        assert code == 0
        assert posted == [_posted(setup, f"secret-id:{HOST}", "warning", message, detail)]
        assert lines[2:] == [_logged(message, detail)]

    def test_expiring_and_expired_are_filed_under_one_key(self, setup: Setup) -> None:
        _, _, expiring = _with_status(
            setup, _status_document(expires_at=_iso(NOW + timedelta(days=2)))
        )
        _, _, expired = _with_status(
            setup, _status_document(expires_at=_iso(NOW - timedelta(days=1)))
        )

        assert [entry.key for entry in (*expiring, *expired)] == [f"secret-id:{HOST}"] * 2
        assert (expiring[0].severity, expired[0].severity) == ("warning", "critical")

    def test_a_failing_backup_with_an_expiring_secret_id_posts_both_failure_first(
        self, setup: Setup
    ) -> None:
        expires_at = _iso(NOW + timedelta(days=2))

        code, lines, posted = _with_status(
            setup, _status_document(expires_at=expires_at), runner=FakeRunner(code=2)
        )

        assert code == 1
        assert len(posted) == 2
        assert posted[0] == _failure(setup, "backup failed (exit code 2)")
        message = f"{_subject()} expires in 2 days: rotate it."
        assert (posted[1].key, posted[1].severity) == (f"secret-id:{HOST}", "warning")
        assert posted[1].title == message
        assert lines[1] == f"{PREFIX}: backup failed (exit code 2)"
        assert lines[2].startswith(f"{PREFIX}: {message} It expires at {expires_at}. ")
        assert len(lines) == 3


class TestForbiddenLookupFinding:
    @pytest.mark.parametrize(
        "expires_at",
        [
            pytest.param(None, id="no-expiry"),
            pytest.param(_iso(NOW - timedelta(days=1)), id="past-expiry"),
            pytest.param(_iso(NOW + timedelta(days=2)), id="soon-expiry"),
        ],
    )
    def test_reconciles_the_policy_alone_and_reports_no_expiry(
        self, setup: Setup, expires_at: str | None
    ) -> None:
        code, lines, posted = _with_status(
            setup, _status_document(lookup="forbidden", expires_at=expires_at)
        )

        message = f"Backup of {HOST} may not look up its secret ID: reconcile the policy."
        detail = _steps(setup, RECONCILE)
        assert code == 0
        assert posted == [_posted(setup, f"secret-id:{HOST}", "warning", message, detail)]
        assert lines[2:] == [_logged(message, detail)]

    def test_a_stale_forbidden_status_posts_the_stale_and_the_forbidden_finding(
        self, setup: Setup
    ) -> None:
        checked_at = NOW - timedelta(days=5)

        _, lines, posted = _with_status(
            setup, _status_document(lookup="forbidden", checked_at=_iso(checked_at))
        )

        forbidden = f"Backup of {HOST} may not look up its secret ID: reconcile the policy."
        stale_detail = (
            f"It was last checked at {_iso(checked_at)}: the backups have not been checking it."
        )
        assert posted == [
            _posted(setup, f"secret-id-status:{HOST}", "warning", STALE_MESSAGE, stale_detail),
            _posted(setup, f"secret-id:{HOST}", "warning", forbidden, _steps(setup, RECONCILE)),
        ]
        assert len(lines) == 4
        assert lines[2].startswith(f"{PREFIX}: {STALE_MESSAGE} ")
        assert f"It was last checked at {_iso(checked_at)}" in lines[2]
        assert lines[3].startswith(f"{PREFIX}: {forbidden} ")


class TestStaleStatus:
    @pytest.mark.parametrize(
        "age",
        [
            pytest.param(timedelta(days=3, seconds=1), id="3-days-and-a-second"),
            pytest.param(timedelta(days=30), id="30-days"),
        ],
    )
    def test_a_status_older_than_three_days_is_a_warning_entry(
        self, setup: Setup, age: timedelta
    ) -> None:
        checked_at = _iso(NOW - age)

        code, lines, posted = _with_status(setup, _status_document(checked_at=checked_at))

        detail = f"It was last checked at {checked_at}: the backups have not been checking it."
        assert code == 0
        assert posted == [
            _posted(setup, f"secret-id-status:{HOST}", "warning", STALE_MESSAGE, detail)
        ]
        assert lines[2:] == [_logged(STALE_MESSAGE, detail)]

    @pytest.mark.parametrize(
        "age",
        [
            pytest.param(timedelta(days=3), id="exactly-3-days"),
            pytest.param(timedelta(days=3, seconds=-1), id="3-days-less-a-second"),
            pytest.param(timedelta(0), id="just-now"),
            pytest.param(timedelta(days=-1), id="checked-in-the-future"),
        ],
    )
    def test_a_status_up_to_three_days_old_is_not_stale(self, setup: Setup, age: timedelta) -> None:
        code, lines, posted = _with_status(setup, _status_document(checked_at=_iso(NOW - age)))

        assert code == 0
        assert posted == []
        assert len(lines) == 2

    def test_stale_and_expiring_are_two_findings_stale_first(self, setup: Setup) -> None:
        document = _status_document(
            checked_at=_iso(NOW - timedelta(days=4)), expires_at=_iso(NOW + timedelta(days=1))
        )

        _, lines, posted = _with_status(setup, document)

        expiring = f"{_subject()} expires in 1 day: rotate it."
        assert [(entry.key, entry.title) for entry in posted] == [
            (f"secret-id-status:{HOST}", STALE_MESSAGE),
            (f"secret-id:{HOST}", expiring),
        ]
        assert len(lines) == 4
        assert lines[2].startswith(f"{PREFIX}: {STALE_MESSAGE} It was last checked at ")
        assert lines[3].startswith(f"{PREFIX}: {expiring} It expires at ")


UNUSABLE_STATUS = [
    pytest.param("", id="empty-file"),
    pytest.param("{", id="bad-json"),
    pytest.param("null", id="null"),
    pytest.param(json.dumps([_status_document()]), id="not-an-object"),
    pytest.param(json.dumps(_status_document(lookup="expired")), id="unknown-lookup"),
    pytest.param(json.dumps(_status_document(lookup="OK")), id="lookup-wrong-case"),
    pytest.param(json.dumps(_status_document(lookup=True)), id="boolean-lookup"),
    pytest.param(json.dumps(_status_document(lookup=None)), id="null-lookup"),
    pytest.param(json.dumps(_without(_status_document(), "lookup")), id="no-lookup"),
    pytest.param(json.dumps(_without(_status_document(), "expires_at")), id="no-expires-at"),
    pytest.param(json.dumps(_without(_status_document(), "checked_at")), id="no-checked-at"),
    pytest.param(json.dumps(_status_document(checked_at=1764147600)), id="checked-at-number"),
    pytest.param(json.dumps(_status_document(checked_at=None)), id="checked-at-null"),
    pytest.param(
        json.dumps(_status_document(checked_at="2026-11-26T09:00:00+00:00")),
        id="checked-at-offset",
    ),
    pytest.param(
        json.dumps(_status_document(checked_at="2026-11-26T09:00:00")), id="checked-at-no-zone"
    ),
    pytest.param(
        json.dumps(_status_document(expires_at="2026-12-01T09:00:00+00:00")),
        id="expires-at-offset",
    ),
    pytest.param(json.dumps(_status_document(expires_at=1764147600)), id="expires-at-number"),
    pytest.param(json.dumps(_status_document(expires_at="")), id="expires-at-empty"),
    pytest.param(
        json.dumps(_status_document(expires_at="2027-02-30T00:00:00Z")), id="expires-at-no-such-day"
    ),
]


UNUSABLE_MESSAGE = f"Secret ID status of {HOST} is unusable."


class TestUnusableStatus:
    @pytest.mark.parametrize("text", UNUSABLE_STATUS)
    def test_posts_one_warning_and_keeps_the_exit_code(self, setup: Setup, text: str) -> None:
        setup.status.parent.mkdir(parents=True)
        setup.status.write_text(text, encoding="utf-8")
        inbox = FakeInbox()

        code = _main(setup, runner=FakeRunner(), inbox=inbox)

        assert code == 0
        (entry,) = inbox.posted
        assert (entry.key, entry.severity) == (f"secret-id-status:{HOST}", "warning")
        assert entry.title == UNUSABLE_MESSAGE
        assert str(setup.status) in entry.body
        assert entry.body.endswith(f"See {setup.log}.")
        lines = _read_log(setup)
        assert len(lines) == 3
        assert lines[2].startswith(f"{PREFIX}: {UNUSABLE_MESSAGE} ")
        assert str(setup.status) in lines[2]

    @pytest.mark.parametrize(
        "lookup",
        [pytest.param(["ok"], id="list"), pytest.param({}, id="object")],
    )
    def test_a_lookup_that_is_not_a_string_is_unusable_not_a_crash(
        self, setup: Setup, lookup: JsonValue
    ) -> None:
        setup.status.parent.mkdir(parents=True)
        setup.status.write_text(json.dumps(_status_document(lookup=lookup)), encoding="utf-8")
        inbox = FakeInbox()

        code = _main(setup, runner=FakeRunner(), inbox=inbox)

        assert code == 0
        assert [entry.title for entry in inbox.posted] == [UNUSABLE_MESSAGE]

    def test_a_failing_backup_keeps_exit_one_and_adds_the_unusable_entry(
        self, setup: Setup
    ) -> None:
        setup.status.parent.mkdir(parents=True)
        setup.status.write_text("{", encoding="utf-8")
        inbox = FakeInbox()

        code = _main(setup, runner=FakeRunner(code=3), inbox=inbox)

        assert code == 1
        assert [entry.key for entry in inbox.posted] == [
            f"backup:{HOST}",
            f"secret-id-status:{HOST}",
        ]
        assert inbox.posted[0] == _failure(setup, "backup failed (exit code 3)")

    def test_a_status_path_that_cannot_be_read_is_unusable(self, setup: Setup) -> None:
        setup.status.mkdir(parents=True)
        inbox = FakeInbox()

        code = _main(setup, runner=FakeRunner(), inbox=inbox)

        assert code == 0
        assert [entry.title for entry in inbox.posted] == [UNUSABLE_MESSAGE]
        assert _read_log(setup)[2].startswith(f"{PREFIX}: {UNUSABLE_MESSAGE} cannot read ")


class TestMissingStatus:
    def test_logs_one_line_after_the_result_and_posts_nothing(self, setup: Setup) -> None:
        inbox = FakeInbox()

        code, lines = _run(setup, FakeRunner(), inbox=inbox)

        assert code == 0
        assert inbox.posted == []
        assert lines[1] == f"{PREFIX}: backup ok (exit code 0)"
        assert lines[2:] == [_status_line(setup)]

    def test_a_failing_backup_posts_only_the_failure_entry(self, setup: Setup) -> None:
        inbox = FakeInbox()

        code, lines = _run(setup, FakeRunner(code=1), inbox=inbox)

        assert code == 1
        assert inbox.posted == [_failure(setup, "backup failed (exit code 1)")]
        assert lines[-1] == _status_line(setup)

    def test_an_existing_host_directory_without_the_file_is_still_missing(
        self, setup: Setup
    ) -> None:
        setup.status.parent.mkdir(parents=True)
        inbox = FakeInbox()

        _, lines = _run(setup, FakeRunner(), inbox=inbox)

        assert inbox.posted == []
        assert lines[-1] == _status_line(setup)

    def test_a_status_of_another_host_is_not_read(self, setup: Setup) -> None:
        other = setup.backups / "other-server" / backup.AUTOMATION_STATUS_FILE
        other.parent.mkdir(parents=True)
        other.write_text(json.dumps(_status_document(lookup="forbidden")), encoding="utf-8")
        inbox = FakeInbox()

        _, lines = _run(setup, FakeRunner(), inbox=inbox)

        assert inbox.posted == []
        assert lines[-1] == _status_line(setup)


class TestDefaultBackupsDirectory:
    def test_the_status_is_read_from_backups_openbao_in_the_home_directory(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))
        status = home / "Backups/openbao" / HOST / backup.AUTOMATION_STATUS_FILE
        status.parent.mkdir(parents=True)
        status.write_text(
            json.dumps(_status_document(expires_at=_iso(NOW + timedelta(days=2)))),
            encoding="utf-8",
        )
        inbox = FakeInbox()

        code = backup.main(
            ["--config", str(setup.config), "--log", str(setup.log)],
            runner=FakeRunner(),
            inbox=inbox,
            clock=lambda: TIMESTAMP,
            utc_now=lambda: NOW,
        )

        assert code == 0
        assert [entry.title for entry in inbox.posted] == [
            f"{_subject()} expires in 2 days: rotate it."
        ]


class TestInboxFailure:
    def test_is_logged_after_the_findings_and_keeps_exit_zero(self, setup: Setup) -> None:
        _write_status(setup, _status_document(expires_at=_iso(NOW + timedelta(days=2))))
        inbox = FakeInbox(raises=backup.InboxError("cannot write an entry"))

        code, lines = _run(setup, FakeRunner(), inbox=inbox)

        assert code == 0
        message = f"{_subject()} expires in 2 days: rotate it."
        assert [entry.title for entry in inbox.posted] == [message]
        assert lines[2].startswith(f"{PREFIX}: {message} It expires at ")
        assert lines[3:] == [f"{PREFIX}: inbox entry failed: cannot write an entry"]

    def test_keeps_exit_one_for_a_failed_backup(self, setup: Setup) -> None:
        inbox = FakeInbox(raises=backup.InboxError("no space left"))

        code, lines = _run(setup, FakeRunner(code=2), inbox=inbox)

        assert code == 1
        assert lines[-1] == f"{PREFIX}: inbox entry failed: no space left"

    def test_one_failed_entry_does_not_suppress_the_others(self, setup: Setup) -> None:
        _write_status(setup, _status_document(expires_at=None))
        inbox = FakeInbox(raises=backup.InboxError("denied"))

        code, lines = _run(setup, FakeRunner(code=2), inbox=inbox)

        assert code == 1
        assert len(inbox.posted) == 2
        assert lines[-2:] == [f"{PREFIX}: inbox entry failed: denied"] * 2


def _home_inbox(home: Path) -> Path:
    return home / ".local/state/inbox"


def _main_with_the_home_inbox(setup: Setup, runner: FakeRunner) -> int:
    return backup.main(
        [
            "--config",
            str(setup.config),
            "--log",
            str(setup.log),
            "--backups",
            str(setup.backups),
        ],
        runner=runner,
        clock=lambda: TIMESTAMP,
        utc_now=lambda: NOW,
        stdout=StringIO(),
        stderr=StringIO(),
    )


class TestMainWithTheHomeInbox:
    def test_a_failed_backup_leaves_one_critical_entry_naming_the_log(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))
        before = int(time.time())

        code = _main_with_the_home_inbox(setup, FakeRunner(code=2))

        (path,) = _home_inbox(home).iterdir()
        document = json.loads(path.read_text(encoding="utf-8"))
        assert code == 1
        assert path.name.startswith("openbao-backup-")
        assert document["source"] == "openbao-backup"
        assert document["key"] == f"backup:{HOST}"
        assert document["severity"] == "critical"
        assert document["title"] == f"OpenBao backup of {HOST} failed"
        assert document["body"] == _failure_message(setup, "backup failed (exit code 2)")
        assert document["log"] == str(setup.log)
        assert before <= document["first_seen"] == document["last_seen"] <= int(time.time())
        assert document["count"] == 1

    def test_a_second_failure_replaces_the_entry_and_counts_it(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))

        _main_with_the_home_inbox(setup, FakeRunner(code=2))
        _main_with_the_home_inbox(setup, FakeRunner(code=3))

        (path,) = _home_inbox(home).iterdir()
        document = json.loads(path.read_text(encoding="utf-8"))
        assert document["count"] == 2
        assert document["body"].startswith(f"OpenBao backup of {HOST}: backup failed (exit code 3)")

    def test_a_successful_backup_creates_no_inbox(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))

        code = _main_with_the_home_inbox(setup, FakeRunner(code=0))

        assert code == 0
        assert not _home_inbox(home).exists()

    def test_an_inbox_that_cannot_be_written_is_logged_and_keeps_the_exit_code(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))
        _home_inbox(home).parent.mkdir(parents=True)
        _home_inbox(home).write_text("not a directory", encoding="utf-8")

        failed = _main_with_the_home_inbox(setup, FakeRunner(code=2))
        ok = _main_with_the_home_inbox(setup, FakeRunner(code=0))

        assert (failed, ok) == (1, 0)
        reasons = [line for line in _read_log(setup) if "inbox entry failed" in line]
        assert len(reasons) == 1
        assert f"cannot write an entry in {_home_inbox(home)}" in reasons[0]

    def test_a_crash_leaves_a_critical_entry_and_still_raises(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))

        with pytest.raises(RuntimeError, match="boom"):
            _main_with_the_home_inbox(setup, FakeRunner(raises=RuntimeError("boom")))

        (path,) = _home_inbox(home).iterdir()
        document = json.loads(path.read_text(encoding="utf-8"))
        assert (document["key"], document["severity"]) == ("crash", "critical")
        assert document["title"] == "OpenBao backup crashed"

    def test_an_invalid_config_leaves_a_config_entry(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))
        setup.config.write_text("{", encoding="utf-8")

        code = _main_with_the_home_inbox(setup, FakeRunner())

        (path,) = _home_inbox(home).iterdir()
        document = json.loads(path.read_text(encoding="utf-8"))
        assert code == 2
        assert (document["key"], document["severity"]) == ("config", "critical")

    def test_an_unwritable_log_leaves_the_backup_entry(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))
        setup.log.parent.mkdir()
        setup.log.parent.chmod(0o500)
        try:
            code = _main_with_the_home_inbox(setup, FakeRunner())
        finally:
            setup.log.parent.chmod(0o700)

        (path,) = _home_inbox(home).iterdir()
        document = json.loads(path.read_text(encoding="utf-8"))
        assert code == 1
        assert (document["key"], document["severity"]) == (f"backup:{HOST}", "critical")
        assert document["title"] == f"OpenBao backup of {HOST} did not run"


@pytest.fixture
def readonly_log_dir(setup: Setup) -> Iterator[Path]:
    setup.log.parent.mkdir()
    setup.log.parent.chmod(0o500)
    try:
        yield setup.log.parent
    finally:
        setup.log.parent.chmod(0o700)


@pytest.mark.usefixtures("readonly_log_dir")
class TestUnwritableLog:
    def test_valid_config_fails_with_one_critical_entry_and_never_runs_the_backup(
        self, setup: Setup
    ) -> None:
        runner = FakeRunner()
        inbox = FakeInbox()
        stderr = StringIO()

        code = _main(setup, runner=runner, inbox=inbox, stderr=stderr)

        assert code == 1
        assert runner.calls == []
        (entry,) = inbox.posted
        assert (entry.key, entry.severity) == (f"backup:{HOST}", "critical")
        assert entry.title == f"OpenBao backup of {HOST} did not run"
        assert entry.body.startswith(
            f"OpenBao backup of {HOST} did not run; cannot write the log {setup.log}: "
        )
        assert stderr.getvalue() == f"openbao-backup: {entry.body}\n"

    def test_invalid_config_fails_with_exit_one_and_one_entry_naming_the_log(
        self, setup: Setup
    ) -> None:
        setup.config.write_text("{", encoding="utf-8")
        inbox = FakeInbox()
        stderr = StringIO()

        code = _main(setup, runner=FakeRunner(), inbox=inbox, stderr=stderr)

        assert code == 1
        (entry,) = inbox.posted
        assert (entry.key, entry.severity) == ("config", "critical")
        assert entry.body.startswith("OpenBao backup config is invalid: ")
        assert "is not valid JSON" in entry.body
        assert f"; cannot write the log {setup.log}: " in entry.body
        assert stderr.getvalue() == f"openbao-backup: {entry.body}\n"

    def test_missing_config_is_silent_apart_from_stderr(self, setup: Setup) -> None:
        setup.config.unlink()
        inbox = FakeInbox()
        stderr = StringIO()

        code = _main(setup, runner=FakeRunner(), inbox=inbox, stderr=stderr)

        assert code == 1
        assert inbox.posted == []
        assert stderr.getvalue().startswith("openbao-backup: cannot write the log")

    def test_a_failing_inbox_is_reported_on_stderr_and_keeps_exit_one(self, setup: Setup) -> None:
        inbox = FakeInbox(raises=backup.InboxError("cannot write an entry"))
        stderr = StringIO()

        code = _main(setup, runner=FakeRunner(), inbox=inbox, stderr=stderr)

        assert code == 1
        assert "inbox entry failed: cannot write an entry" in stderr.getvalue()


def _crash_message(setup: Setup, error: str) -> str:
    return f"OpenBao backup crashed: {error}. See {setup.log}."


class TestCrashGuard:
    def test_an_unexpected_error_leaves_an_entry_reports_on_stderr_and_is_re_raised(
        self, setup: Setup
    ) -> None:
        crash = RuntimeError("boom")
        inbox = FakeInbox()
        stderr = StringIO()

        with pytest.raises(RuntimeError) as raised:
            _main(setup, runner=FakeRunner(raises=crash), inbox=inbox, stderr=stderr)

        message = _crash_message(setup, "RuntimeError: boom")
        assert raised.value is crash
        assert inbox.posted == [Posted("crash", "critical", "OpenBao backup crashed", message)]
        assert stderr.getvalue() == f"openbao-backup: {message}\n"

    def test_the_log_does_not_claim_a_result_for_a_crashed_run(self, setup: Setup) -> None:
        with pytest.raises(RuntimeError):
            _main(setup, runner=FakeRunner(raises=RuntimeError("boom")))

        assert _read_log(setup) == [
            f"{PREFIX}: start task {BACKUP_TASK} HOST={HOST} in {setup.checkout}"
        ]

    def test_an_error_after_the_task_ran_is_guarded_too(self, setup: Setup) -> None:
        inbox = FakeInbox()
        stderr = StringIO()

        def broken_clock() -> NoReturn:
            message = "clock broke"
            raise ValueError(message)

        with pytest.raises(ValueError, match="clock broke"):
            backup.main(
                [
                    "--config",
                    str(setup.config),
                    "--log",
                    str(setup.log),
                    "--backups",
                    str(setup.backups),
                ],
                runner=FakeRunner(),
                inbox=inbox,
                clock=lambda: TIMESTAMP,
                utc_now=broken_clock,
                stdout=StringIO(),
                stderr=stderr,
            )

        message = _crash_message(setup, "ValueError: clock broke")
        assert inbox.messages == [message]
        assert stderr.getvalue() == f"openbao-backup: {message}\n"

    def test_a_failing_inbox_does_not_hide_the_original_error(self, setup: Setup) -> None:
        crash = RuntimeError("boom")
        inbox = FakeInbox(raises=backup.InboxError("cannot write an entry"))
        stderr = StringIO()

        with pytest.raises(RuntimeError) as raised:
            _main(setup, runner=FakeRunner(raises=crash), inbox=inbox, stderr=stderr)

        message = _crash_message(setup, "RuntimeError: boom")
        assert raised.value is crash
        assert inbox.messages == [message]
        assert stderr.getvalue() == (
            f"openbao-backup: {message}\n"
            "openbao-backup: inbox entry failed: cannot write an entry\n"
        )

    def test_an_inbox_failing_with_any_error_does_not_replace_the_original(
        self, setup: Setup
    ) -> None:
        crash = RuntimeError("boom")
        inbox = FakeInbox(raises=ValueError("embedded null byte"))
        stderr = StringIO()

        with pytest.raises(RuntimeError) as raised:
            _main(setup, runner=FakeRunner(raises=crash), inbox=inbox, stderr=stderr)

        assert raised.value is crash
        assert stderr.getvalue() == (
            f"openbao-backup: {_crash_message(setup, 'RuntimeError: boom')}\n"
            "openbao-backup: inbox entry failed: embedded null byte\n"
        )

    def test_the_entry_shows_the_expanded_log_path(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HOME", str(tmp_path))
        inbox = FakeInbox()

        with pytest.raises(RuntimeError, match="boom"):
            backup.main(
                [
                    "--config",
                    str(setup.config),
                    "--log",
                    "~/x.log",
                    "--backups",
                    str(setup.backups),
                ],
                runner=FakeRunner(raises=RuntimeError("boom")),
                inbox=inbox,
                clock=lambda: TIMESTAMP,
                utc_now=lambda: NOW,
                stdout=StringIO(),
                stderr=StringIO(),
            )

        (message,) = inbox.messages
        assert message.endswith(f"See {tmp_path / 'x.log'}.")
        assert "~" not in message

    def test_a_failing_backup_is_not_treated_as_a_crash(self, setup: Setup) -> None:
        inbox = FakeInbox()
        stderr = StringIO()

        code = _main(setup, runner=FakeRunner(code=1), inbox=inbox, stderr=stderr)

        assert code == 1
        assert stderr.getvalue() == ""
        assert all(entry.key != "crash" for entry in inbox.posted)


CRASH_DRIVER = """\
import importlib.util
import os
import sys

spec = importlib.util.spec_from_file_location("openbao_backup", sys.argv[1])
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)


class CrashingRunner:
    def run(self, argv, *, cwd, output, timeout):
        raise RuntimeError("boom")


class RecordingInbox:
    def post(self, report):
        with open(os.environ["POSTED"], "a", encoding="utf-8") as sink:
            sink.write(report.body + "\\n")


raise SystemExit(
    module.main(sys.argv[2:], runner=CrashingRunner(), inbox=RecordingInbox())
)
"""


class TestCrashInAProcess:
    def test_exits_one_with_a_traceback_after_one_entry(self, setup: Setup, tmp_path: Path) -> None:
        driver = tmp_path / "crash_driver.py"
        driver.write_text(CRASH_DRIVER, encoding="utf-8")
        posted = tmp_path / "posted.txt"

        result = subprocess.run(
            [
                sys.executable,
                str(driver),
                str(SCRIPT),
                "--config",
                str(setup.config),
                "--log",
                str(setup.log),
                "--backups",
                str(setup.backups),
            ],
            env={**os.environ, "POSTED": str(posted)},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

        message = _crash_message(setup, "RuntimeError: boom")
        assert result.returncode == 1
        assert posted.read_text(encoding="utf-8").splitlines() == [message]
        notice = f"openbao-backup: {message}"
        assert notice in result.stderr
        assert "Traceback (most recent call last)" in result.stderr
        assert result.stderr.index(notice) < result.stderr.index("Traceback")
        assert result.stderr.rstrip().endswith("RuntimeError: boom")


def test_parses_as_python_39_for_the_system_interpreter() -> None:
    ast.parse(SCRIPT.read_text(encoding="utf-8"), filename=str(SCRIPT), feature_version=(3, 9))
