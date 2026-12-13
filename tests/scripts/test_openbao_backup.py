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
from io import StringIO
from pathlib import Path
from typing import TYPE_CHECKING, TextIO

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


@dataclass
class Setup:
    config: Path
    log: Path
    checkout: Path


def _make_setup(root: Path) -> Setup:
    checkout = root / "server-repo"
    checkout.mkdir()
    (checkout / backup.TASKFILE).write_text("version: '3'\n", encoding="utf-8")
    config = root / "config.json"
    config.write_text(
        json.dumps({"checkout": str(checkout), "inventory_host": HOST}), encoding="utf-8"
    )
    return Setup(config=config, log=root / "Logs" / "openbao-backup.log", checkout=checkout)


@pytest.fixture
def setup(tmp_path: Path) -> Setup:
    return _make_setup(tmp_path)


def _run(setup: Setup, runner: FakeRunner, *extra: str) -> tuple[int, list[str]]:
    code = backup.main(
        ["--config", str(setup.config), "--log", str(setup.log), *extra],
        runner=runner,
        clock=lambda: TIMESTAMP,
    )
    lines = setup.log.read_text(encoding="utf-8").splitlines() if setup.log.exists() else []
    return code, lines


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

        assert config.command == ["task", "providers:openbao:backup", f"HOST={HOST}"]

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
    def test_missing_config_logs_one_line_and_exits_zero(self, tmp_path: Path) -> None:
        runner = FakeRunner()
        log = tmp_path / "Logs" / "openbao-backup.log"

        code = backup.main(
            ["--config", str(tmp_path / "absent.json"), "--log", str(log)],
            runner=runner,
            clock=lambda: TIMESTAMP,
        )

        assert code == 0
        assert runner.calls == []
        lines = log.read_text(encoding="utf-8").splitlines()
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
        self, tmp_path: Path, text: str, fragment: str
    ) -> None:
        config = tmp_path / "config.json"
        config.write_text(text, encoding="utf-8")
        log = tmp_path / "openbao-backup.log"
        runner = FakeRunner()

        code = backup.main(
            ["--config", str(config), "--log", str(log)], runner=runner, clock=lambda: TIMESTAMP
        )

        assert code == 2
        assert runner.calls == []
        lines = log.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 1
        assert lines[0].startswith(f"{TIMESTAMP} openbao-backup: ")
        assert fragment in lines[0]

    def test_config_problem_appends_to_an_existing_log(self, tmp_path: Path) -> None:
        log = tmp_path / "openbao-backup.log"
        log.write_text("earlier\n", encoding="utf-8")

        backup.main(
            ["--config", str(tmp_path / "absent.json"), "--log", str(log)],
            runner=FakeRunner(),
            clock=lambda: TIMESTAMP,
        )

        lines = log.read_text(encoding="utf-8").splitlines()
        assert lines[0] == "earlier"
        assert len(lines) == 2


class TestCheckConfig:
    def test_missing_config_reports_on_stderr_and_writes_no_log(self, tmp_path: Path) -> None:
        runner = FakeRunner()
        stderr = StringIO()
        stdout = StringIO()
        log = tmp_path / "Logs" / "openbao-backup.log"

        code = backup.main(
            ["--config", str(tmp_path / "absent.json"), "--log", str(log), "--check-config"],
            runner=runner,
            stdout=stdout,
            stderr=stderr,
        )

        assert code == 2
        assert "not configured" in stderr.getvalue()
        assert stdout.getvalue() == ""
        assert runner.calls == []
        assert not log.parent.exists()

    def test_checkout_without_taskfile_reports_on_stderr_and_writes_no_log(
        self, setup: Setup
    ) -> None:
        (setup.checkout / backup.TASKFILE).unlink()
        runner = FakeRunner()
        stderr = StringIO()
        stdout = StringIO()

        code = backup.main(
            ["--config", str(setup.config), "--log", str(setup.log), "--check-config"],
            runner=runner,
            stdout=stdout,
            stderr=stderr,
        )

        assert code == 2
        assert backup.TASKFILE in stderr.getvalue()
        assert str(setup.checkout) in stderr.getvalue()
        assert stdout.getvalue() == ""
        assert runner.calls == []
        assert not setup.log.parent.exists()

    def test_invalid_config_reports_on_stderr_and_writes_no_log(self, setup: Setup) -> None:
        setup.config.write_text("{", encoding="utf-8")
        stderr = StringIO()

        code = backup.main(
            ["--config", str(setup.config), "--log", str(setup.log), "--check-config"],
            runner=FakeRunner(),
            stderr=stderr,
        )

        assert code == 2
        assert "is not valid JSON" in stderr.getvalue()
        assert not setup.log.parent.exists()

    def test_valid_config_prints_ok_and_does_not_run_the_backup(self, setup: Setup) -> None:
        runner = FakeRunner()
        stdout = StringIO()
        stderr = StringIO()

        code = backup.main(
            ["--config", str(setup.config), "--log", str(setup.log), "--check-config"],
            runner=runner,
            stdout=stdout,
            stderr=stderr,
        )

        assert code == 0
        assert "config ok" in stdout.getvalue()
        assert HOST in stdout.getvalue()
        assert stderr.getvalue() == ""
        assert runner.calls == []
        assert not setup.log.parent.exists()


class TestBackUp:
    def test_runs_the_task_in_the_checkout(self, setup: Setup) -> None:
        runner = FakeRunner()

        code, _ = _run(setup, runner)

        assert code == 0
        (call,) = runner.calls
        assert call.argv == ["task", "providers:openbao:backup", f"HOST={HOST}"]
        assert call.cwd == setup.checkout
        assert call.timeout == 900

    def test_success_logs_start_then_result(self, setup: Setup) -> None:
        code, lines = _run(setup, FakeRunner())

        assert code == 0
        assert lines == [
            f"{PREFIX}: start task providers:openbao:backup HOST={HOST} in {setup.checkout}",
            f"{PREFIX}: backup ok (exit code 0)",
        ]

    @pytest.mark.parametrize("task_code", [1, 2, 127, 255, -9])
    def test_task_failure_is_logged_with_its_exit_code(self, setup: Setup, task_code: int) -> None:
        code, lines = _run(setup, FakeRunner(code=task_code))

        assert code == 1
        assert lines[-1] == f"{PREFIX}: backup failed (exit code {task_code})"
        assert len(lines) == 2

    def test_timeout_is_logged_and_fails(self, setup: Setup) -> None:
        runner = FakeRunner(raises=subprocess.TimeoutExpired(["task"], 900))

        code, lines = _run(setup, runner)

        assert code == 1
        assert lines[-1] == f"{PREFIX}: timed out after 900 s; task stopped"

    def test_missing_task_binary_is_logged_with_the_path(
        self, setup: Setup, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("PATH", "/nowhere/bin:/also/nowhere")
        runner = FakeRunner(raises=FileNotFoundError(2, "No such file or directory", "task"))

        code, lines = _run(setup, runner)

        assert code == 1
        assert lines[-1] == f"{PREFIX}: task not found on PATH (/nowhere/bin:/also/nowhere)"

    def test_other_os_error_is_logged_with_its_reason(self, setup: Setup) -> None:
        runner = FakeRunner(raises=PermissionError(13, "Permission denied", "task"))

        code, lines = _run(setup, runner)

        assert code == 1
        assert lines[-1] == f"{PREFIX}: cannot start task: Permission denied"

    def test_os_error_without_a_reason_falls_back_to_its_text(self, setup: Setup) -> None:
        code, lines = _run(setup, FakeRunner(raises=OSError("boom")))

        assert code == 1
        assert lines[-1] == f"{PREFIX}: cannot start task: boom"

    def test_checkout_without_taskfile_at_run_time_fails_without_running(
        self, setup: Setup
    ) -> None:
        (setup.checkout / backup.TASKFILE).unlink()
        runner = FakeRunner()

        code, lines = _run(setup, runner)

        assert code == 1
        assert runner.calls == []
        assert backup.TASKFILE in lines[-1]
        assert str(setup.checkout) in lines[-1]
        assert lines[-1].startswith(f"{PREFIX}: ")

    def test_runner_output_lands_between_the_start_and_result_lines(self, setup: Setup) -> None:
        runner = FakeRunner(code=2, writes="snapshot saved\nverify failed\n")

        _, lines = _run(setup, runner)

        assert lines[0].endswith(
            f"start task providers:openbao:backup HOST={HOST} in {setup.checkout}"
        )
        assert lines[1:3] == ["snapshot saved", "verify failed"]
        assert lines[3] == f"{PREFIX}: backup failed (exit code 2)"
        assert len(lines) == 4

    def test_output_survives_a_runner_that_then_raises(self, setup: Setup) -> None:
        runner = FakeRunner(
            raises=subprocess.TimeoutExpired(["task"], 900), writes="partial progress\n"
        )

        _, lines = _run(setup, runner)

        assert lines[1] == "partial progress"
        assert lines[2].endswith("timed out after 900 s; task stopped")

    def test_runs_append_to_the_same_log(self, setup: Setup) -> None:
        _run(setup, FakeRunner())
        _, lines = _run(setup, FakeRunner())

        assert len(lines) == 4


class TestRotateLog:
    def test_log_over_the_limit_is_rotated_before_the_run(self, setup: Setup) -> None:
        setup.log.parent.mkdir(parents=True)
        setup.log.write_text("x" * (backup.LOG_MAX_BYTES + 1), encoding="utf-8")

        _, lines = _run(setup, FakeRunner())

        rotated = setup.log.with_name("openbao-backup.log.1")
        assert rotated.stat().st_size == backup.LOG_MAX_BYTES + 1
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

    def test_config_problem_also_rotates_an_oversized_log(self, tmp_path: Path) -> None:
        log = tmp_path / "openbao-backup.log"
        log.write_text("x" * (backup.LOG_MAX_BYTES + 1), encoding="utf-8")

        backup.main(
            ["--config", str(tmp_path / "absent.json"), "--log", str(log)],
            runner=FakeRunner(),
            clock=lambda: TIMESTAMP,
        )

        assert (tmp_path / "openbao-backup.log.1").exists()
        assert len(log.read_text(encoding="utf-8").splitlines()) == 1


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

        code = backup.main(
            ["--config", str(setup.config), "--log", str(setup.log)], clock=lambda: TIMESTAMP
        )

        assert code == 0
        lines = setup.log.read_text(encoding="utf-8").splitlines()
        assert lines == [
            f"{PREFIX}: start task providers:openbao:backup HOST={HOST} in {setup.checkout}",
            f"args: providers:openbao:backup HOST={HOST}",
            f"cwd: {setup.checkout.resolve()}",
            "to stderr",
            "last",
            f"{PREFIX}: backup ok (exit code 0)",
        ]

    def test_nonzero_exit_of_the_task_fails_the_run(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _install_task(tmp_path / "bin", "echo broken; exit 2")
        monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}:/usr/bin:/bin")

        code = backup.main(
            ["--config", str(setup.config), "--log", str(setup.log)], clock=lambda: TIMESTAMP
        )

        assert code == 1
        lines = setup.log.read_text(encoding="utf-8").splitlines()
        assert lines[1] == "broken"
        assert lines[-1] == f"{PREFIX}: backup failed (exit code 2)"

    def test_missing_task_on_the_real_path_is_reported(
        self, setup: Setup, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        empty = tmp_path / "empty-bin"
        empty.mkdir()
        monkeypatch.setenv("PATH", str(empty))

        code = backup.main(
            ["--config", str(setup.config), "--log", str(setup.log)], clock=lambda: TIMESTAMP
        )

        assert code == 1
        lines = setup.log.read_text(encoding="utf-8").splitlines()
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


@dataclass
class SigtermRun:
    survivors: list[int]
    log_lines: list[str]
    exit_code: int | None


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
    process = subprocess.Popen(
        [
            sys.executable,
            str(SCRIPT),
            "--config",
            str(run_setup.config),
            "--log",
            str(run_setup.log),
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
        yield SigtermRun(survivors=survivors, log_lines=lines, exit_code=process.poll())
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
        assert lines[-1].endswith(f"openbao-backup {HOST}: stopped by signal SIGTERM; task stopped")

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
            code = backup.main(
                ["--config", str(setup.config), "--log", str(setup.log)], clock=lambda: TIMESTAMP
            )
        finally:
            _kill_recorded(pid_file)

        assert code == 1
        lines = setup.log.read_text(encoding="utf-8").splitlines()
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
    @pytest.mark.parametrize("option", ["--config", "--log"])
    @pytest.mark.parametrize("check_config", [True, False], ids=["check-config", "run"])
    def test_is_a_usage_error_not_a_traceback(
        self, tmp_path: Path, option: str, *, check_config: bool
    ) -> None:
        run_setup = _make_setup(tmp_path)
        empty_bin = tmp_path / "empty-bin"
        empty_bin.mkdir()
        bad = "~no-such-user-openbao-backup/c.json"
        arguments = {"--config": str(run_setup.config), "--log": str(run_setup.log)}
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


def test_parses_as_python_39_for_the_system_interpreter() -> None:
    ast.parse(SCRIPT.read_text(encoding="utf-8"), filename=str(SCRIPT), feature_version=(3, 9))
