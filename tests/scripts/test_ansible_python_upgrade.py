from __future__ import annotations

import ast
import importlib.util
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from io import StringIO
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts/ansible-python-upgrade.py"
UV_PATH = "/opt/homebrew/bin/uv"
INSTALLATION = "cpython-3.13.1-macos-aarch64-none"
MINOR = "3.13"
REINSTALL = f"uv python install --reinstall {MINOR}"


def _load_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("ansible_python_upgrade", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


upgrade = _load_module()

OWNER = os.getuid()
STRANGER = OWNER + 1


@dataclass
class FakeRunner:
    python_dir: Path | None = None
    dir_result: subprocess.CompletedProcess[str] | None = None
    dir_error: BaseException | None = None
    interpreter_returncode: int = 0
    interpreter_error: BaseException | None = None
    stream_returncode: int = 0
    tool_dir: Path | None = None
    stream_returncodes: dict[tuple[str, ...], int] = field(default_factory=dict)
    captured: list[list[str]] = field(default_factory=list)
    streamed: list[list[str]] = field(default_factory=list)
    streamed_env: list[Mapping[str, str] | None] = field(default_factory=list)

    def capture(self, argv: Sequence[str], *, timeout: float) -> subprocess.CompletedProcess[str]:
        assert timeout > 0
        self.captured.append(list(argv))
        if list(argv[1:]) == ["python", "dir"]:
            if self.dir_error is not None:
                raise self.dir_error
            if self.dir_result is not None:
                return self.dir_result
            assert self.python_dir is not None
            return _done(0, f"{self.python_dir}\n")
        if list(argv[1:]) == ["tool", "dir"]:
            assert self.tool_dir is not None
            return _done(0, f"{self.tool_dir}\n")
        if self.interpreter_error is not None:
            raise self.interpreter_error
        return _done(self.interpreter_returncode)

    def stream(self, argv: Sequence[str], *, extra_env: Mapping[str, str] | None = None) -> int:
        self.streamed.append(list(argv))
        self.streamed_env.append(extra_env)
        return self.stream_returncodes.get(tuple(argv), self.stream_returncode)


def _done(returncode: int, stdout: str = "", stderr: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess([], returncode, stdout, stderr)


@dataclass
class World:
    root: Path
    python_dir: Path
    installation: Path
    interpreter: Path
    playbook: Path
    tools: dict[str, str | None]

    def which(self, name: str) -> str | None:
        return self.tools.get(name)


def _write_executable(path: Path, text: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(0o755)


@pytest.fixture
def world(tmp_path: Path) -> World:
    python_dir = tmp_path / "uv" / "python"
    installation = python_dir / INSTALLATION
    interpreter = installation / "bin" / f"python{MINOR}"
    _write_executable(interpreter)
    _write_executable(installation / "lib" / f"python{MINOR}" / "os.py")
    playbook = tmp_path / "bin" / "ansible-playbook"
    _write_executable(playbook, f"#!{interpreter}\nimport ansible\n")
    return World(
        root=tmp_path,
        python_dir=python_dir,
        installation=installation,
        interpreter=interpreter,
        playbook=playbook,
        tools={"ansible-playbook": str(playbook), "uv": UV_PATH},
    )


def _main(world: World, runner: FakeRunner, *argv: str, uid: int = OWNER) -> tuple[int, str, str]:
    out, err = StringIO(), StringIO()
    code = upgrade.main(
        list(argv), runner=runner, which=world.which, uid=uid, stdout=out, stderr=err
    )
    return code, out.getvalue(), err.getvalue()


class TestParseShebang:
    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            ("#!/usr/bin/python3", "/usr/bin/python3"),
            (
                "#! /opt/uv/python/cpython-3.13/bin/python3.13",
                "/opt/uv/python/cpython-3.13/bin/python3.13",
            ),
            ("#!/usr/bin/env python3.13", "python3.13"),
            ("#!/usr/bin/env -S python3 -u", "python3"),
            ("#!/usr/bin/env PYTHONUNBUFFERED=1 python3", "python3"),
            ("#!/usr/local/bin/python", "/usr/local/bin/python"),
        ],
    )
    def test_names_the_python_program(self, line: str, expected: str) -> None:
        assert upgrade.parse_shebang(line) == expected

    @pytest.mark.parametrize(
        "line",
        [
            "",
            "import ansible",
            "# !/usr/bin/python3",
            "#!",
            "#!   ",
            "#!/usr/bin/env",
            "#!/usr/bin/env -S",
            "#!/bin/bash",
            "#!/usr/bin/env bash",
            "#!/usr/bin/python3-config",
            "#!/usr/bin/pythonista",
            "#!/usr/bin/ python3",
        ],
    )
    def test_refuses_what_is_not_a_python_shebang(self, line: str) -> None:
        with pytest.raises(upgrade.PreflightError):
            upgrade.parse_shebang(line)


class TestResolveInterpreter:
    def test_absolute_path_is_used_without_consulting_path(self) -> None:
        def which(_: str) -> str | None:
            raise AssertionError

        assert upgrade.resolve_interpreter("/usr/bin/python3", which) == "/usr/bin/python3"

    def test_bare_name_is_resolved_through_which(self) -> None:
        found = upgrade.resolve_interpreter("python3.13", {"python3.13": "/x/python3.13"}.get)
        assert found == "/x/python3.13"

    def test_bare_name_missing_from_path_is_refused(self) -> None:
        with pytest.raises(upgrade.PreflightError, match=r"python3\.13"):
            upgrade.resolve_interpreter("python3.13", {}.get)


class TestLocateInstallation:
    def test_interpreter_outside_the_uv_dir_is_not_managed(self, tmp_path: Path) -> None:
        found = upgrade.locate_installation(Path("/usr/bin/python3"), tmp_path / "uv" / "python")
        assert found is None

    def test_the_uv_dir_itself_is_not_an_installation(self, tmp_path: Path) -> None:
        assert upgrade.locate_installation(tmp_path, tmp_path) is None

    def test_sibling_directory_sharing_the_name_prefix_is_not_inside(self, tmp_path: Path) -> None:
        sibling = tmp_path / "python-other" / INSTALLATION / "bin" / f"python{MINOR}"
        assert upgrade.locate_installation(sibling, tmp_path / "python") is None

    def test_minor_comes_from_the_interpreter_basename(self, tmp_path: Path) -> None:
        found = upgrade.locate_installation(
            tmp_path / INSTALLATION / "bin" / "python3.12", tmp_path
        )
        assert found == upgrade.Installation(tmp_path / INSTALLATION, "3.12")

    def test_root_is_the_first_directory_under_the_uv_dir(self, tmp_path: Path) -> None:
        found = upgrade.locate_installation(
            tmp_path / INSTALLATION / "lib" / "deep" / "python3.13", tmp_path
        )
        assert found is not None
        assert found.root == tmp_path / INSTALLATION

    def test_minor_falls_back_to_the_installation_name(self, tmp_path: Path) -> None:
        found = upgrade.locate_installation(tmp_path / INSTALLATION / "bin" / "python3", tmp_path)
        assert found == upgrade.Installation(tmp_path / INSTALLATION, MINOR)

    def test_free_threaded_basename_falls_back_to_the_installation_name(
        self, tmp_path: Path
    ) -> None:
        found = upgrade.locate_installation(
            tmp_path / "cpython-3.14.0+freethreaded-macos-aarch64-none" / "bin" / "python3.14t",
            tmp_path,
        )
        assert found is not None
        assert found.minor == "3.14"

    def test_unknowable_minor_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(upgrade.PreflightError, match="minor version"):
            upgrade.locate_installation(tmp_path / "mystery" / "bin" / "python", tmp_path)


class TestFindForeignPaths:
    def _tree(self, tmp_path: Path) -> Path:
        root = tmp_path / INSTALLATION
        (root / "bin").mkdir(parents=True)
        (root / "bin" / "python3.13").write_text("", encoding="utf-8")
        (root / "lib").mkdir()
        (root / "lib" / "os.py").write_text("", encoding="utf-8")
        return root

    def test_tree_owned_by_the_user_has_no_foreign_paths(self, tmp_path: Path) -> None:
        assert upgrade.find_foreign_paths(self._tree(tmp_path), OWNER) == []

    def test_every_path_under_another_owner_is_listed_with_the_root_first_by_sorting(
        self, tmp_path: Path
    ) -> None:
        root = self._tree(tmp_path)
        assert upgrade.find_foreign_paths(root, STRANGER) == sorted(
            [
                root,
                root / "bin",
                root / "bin" / "python3.13",
                root / "lib",
                root / "lib" / "os.py",
            ]
        )

    def test_empty_directories_and_the_root_itself_are_checked(self, tmp_path: Path) -> None:
        root = tmp_path / INSTALLATION
        root.mkdir()
        assert upgrade.find_foreign_paths(root, STRANGER) == [root]

    def test_symlinks_are_judged_by_their_own_owner_and_never_followed(
        self, tmp_path: Path
    ) -> None:
        root = self._tree(tmp_path)
        outside = tmp_path / "elsewhere"
        outside.mkdir()
        (outside / "a.txt").write_text("", encoding="utf-8")
        (root / "link").symlink_to(outside)
        (root / "dangling").symlink_to(tmp_path / "missing")

        foreign = upgrade.find_foreign_paths(root, STRANGER)

        assert root / "link" in foreign
        assert root / "dangling" in foreign
        assert outside / "a.txt" not in foreign
        assert not any(outside in path.parents for path in foreign)

    def test_missing_root_raises_os_error(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            upgrade.find_foreign_paths(tmp_path / "absent", OWNER)


class TestReadShebang:
    def test_returns_only_the_first_line_without_its_terminator(self, tmp_path: Path) -> None:
        script = tmp_path / "s"
        script.write_text("#!/usr/bin/python3\nprint(1)\n", encoding="utf-8")
        assert upgrade.read_shebang(script) == "#!/usr/bin/python3"

    def test_crlf_terminator_is_stripped(self, tmp_path: Path) -> None:
        script = tmp_path / "s"
        script.write_bytes(b"#!/usr/bin/python3\r\nprint(1)\r\n")
        assert upgrade.read_shebang(script) == "#!/usr/bin/python3"

    def test_empty_file_gives_an_empty_line(self, tmp_path: Path) -> None:
        script = tmp_path / "s"
        script.write_bytes(b"")
        assert upgrade.read_shebang(script) == ""

    def test_binary_file_does_not_crash_and_is_not_a_shebang(self, tmp_path: Path) -> None:
        script = tmp_path / "s"
        script.write_bytes(b"\xcf\xfa\xed\xfe\x00\x01\xff")
        assert not upgrade.read_shebang(script).startswith("#!")

    def test_overlong_first_line_is_cut_at_the_limit(self, tmp_path: Path) -> None:
        script = tmp_path / "s"
        script.write_bytes(b"#!" + b"x" * 5000 + b"\n")
        assert len(upgrade.read_shebang(script)) == upgrade.SHEBANG_MAX_BYTES

    def test_unreadable_script_is_a_preflight_error(self, tmp_path: Path) -> None:
        with pytest.raises(upgrade.PreflightError, match="cannot read"):
            upgrade.read_shebang(tmp_path)

    def test_missing_script_is_a_preflight_error(self, tmp_path: Path) -> None:
        with pytest.raises(upgrade.PreflightError, match="cannot read"):
            upgrade.read_shebang(tmp_path / "absent")


class TestUvPythonDir:
    def test_returns_the_printed_directory(self) -> None:
        runner = FakeRunner(dir_result=_done(0, "  /Users/u/.local/share/uv/python \n"))
        assert upgrade.uv_python_dir(runner, UV_PATH) == Path("/Users/u/.local/share/uv/python")
        assert runner.captured == [[UV_PATH, "python", "dir"]]

    @pytest.mark.parametrize(
        "result",
        [_done(2, "", "boom"), _done(0, ""), _done(0, "  \n"), _done(1, "/x", "")],
        ids=["failing", "empty", "blank", "failing-with-output"],
    )
    def test_failure_or_empty_output_is_refused(
        self, result: subprocess.CompletedProcess[str]
    ) -> None:
        with pytest.raises(upgrade.PreflightError, match="uv python dir"):
            upgrade.uv_python_dir(FakeRunner(dir_result=result), UV_PATH)

    def test_stderr_of_a_failing_uv_is_reported(self) -> None:
        with pytest.raises(upgrade.PreflightError, match="network is down"):
            upgrade.uv_python_dir(FakeRunner(dir_result=_done(2, "", "network is down")), UV_PATH)

    @pytest.mark.parametrize(
        "error",
        [OSError("no exec"), subprocess.TimeoutExpired(["uv"], 30)],
        ids=["os-error", "timeout"],
    )
    def test_a_uv_that_cannot_run_is_refused(self, error: BaseException) -> None:
        with pytest.raises(upgrade.PreflightError, match="did not run"):
            upgrade.uv_python_dir(FakeRunner(dir_error=error), UV_PATH)


class TestInterpreterRuns:
    def test_runs_when_pass_exits_zero(self) -> None:
        runner = FakeRunner()
        assert upgrade.interpreter_runs(runner, "/p/python3.13") is True
        assert runner.captured == [["/p/python3.13", "-c", "pass"]]

    def test_nonzero_exit_means_broken(self) -> None:
        assert upgrade.interpreter_runs(FakeRunner(interpreter_returncode=1), "/p") is False

    @pytest.mark.parametrize(
        "error",
        [FileNotFoundError("gone"), PermissionError("no"), subprocess.TimeoutExpired(["p"], 30)],
        ids=["missing", "not-executable", "hangs"],
    )
    def test_an_interpreter_that_cannot_start_or_hangs_is_broken(
        self, error: BaseException
    ) -> None:
        assert upgrade.interpreter_runs(FakeRunner(interpreter_error=error), "/p") is False


class TestForeignPathsMessage:
    def test_shows_at_most_five_paths_the_total_and_the_fix(self, tmp_path: Path) -> None:
        root = tmp_path / INSTALLATION
        paths = [root / f"f{index}.pyc" for index in range(8)]

        message = upgrade.foreign_paths_message(root, paths)

        assert message.startswith(f"8 path(s) in {root}")
        assert [str(path) in message for path in paths] == [True] * 5 + [False] * 3
        assert f'sudo chown -R "$(id -un)" "{root}"' in message

    def test_fewer_than_the_limit_are_all_shown(self, tmp_path: Path) -> None:
        paths = [tmp_path / "a", tmp_path / "b"]
        message = upgrade.foreign_paths_message(tmp_path, paths)
        assert message.startswith(f"2 path(s) in {tmp_path}")
        assert all(str(path) in message for path in paths)


class TestSubprocessRunner:
    def test_capture_returns_output_and_never_reads_the_terminal(self) -> None:
        completed = upgrade.SubprocessRunner().capture(
            [sys.executable, "-c", "import sys; print(repr(sys.stdin.read()))"], timeout=30
        )
        assert completed.returncode == 0
        assert completed.stdout.strip() == "''"

    def test_capture_enforces_the_timeout(self) -> None:
        with pytest.raises(subprocess.TimeoutExpired):
            upgrade.SubprocessRunner().capture(
                [sys.executable, "-c", "import time; time.sleep(30)"], timeout=0.2
            )

    def test_capture_reports_a_missing_program_as_os_error(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            upgrade.SubprocessRunner().capture([str(tmp_path / "absent")], timeout=5)

    def test_stream_returns_the_exit_code(self) -> None:
        assert upgrade.SubprocessRunner().stream([sys.executable, "-c", "raise SystemExit(3)"]) == 3

    def test_stream_passes_extra_env_to_the_child_on_top_of_the_inherited_environment(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("DEVBOX_TEST_INHERITED", "kept")
        monkeypatch.setenv("DEVBOX_TEST_OVERRIDDEN", "old")
        child = (
            "import os, sys; "
            "sys.exit(0 if (os.environ.get('DEVBOX_TEST_ADDED'), "
            "os.environ.get('DEVBOX_TEST_OVERRIDDEN'), "
            "os.environ.get('DEVBOX_TEST_INHERITED')) == ('added', 'new', 'kept') else 3)"
        )

        returncode = upgrade.SubprocessRunner().stream(
            [sys.executable, "-c", child],
            extra_env={"DEVBOX_TEST_ADDED": "added", "DEVBOX_TEST_OVERRIDDEN": "new"},
        )

        assert returncode == 0

    def test_stream_without_extra_env_leaves_the_environment_untouched(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("DEVBOX_TEST_INHERITED", "kept")
        monkeypatch.delenv("DEVBOX_TEST_ADDED", raising=False)
        child = (
            "import os, sys; "
            "sys.exit(0 if (os.environ.get('DEVBOX_TEST_ADDED'), "
            "os.environ.get('DEVBOX_TEST_INHERITED')) == (None, 'kept') else 3)"
        )

        assert upgrade.SubprocessRunner().stream([sys.executable, "-c", child]) == 0


class TestMainEnvironment:
    def test_missing_ansible_playbook_asks_for_make_init(self, world: World) -> None:
        world.tools["ansible-playbook"] = None
        runner = FakeRunner(python_dir=world.python_dir)

        code, out, err = _main(world, runner)

        assert code == 1
        assert "make init" in err
        assert err.startswith("ansible-python-upgrade: ")
        assert out == ""
        assert runner.captured == []
        assert runner.streamed == []

    def test_missing_uv_is_refused_without_running_anything(self, world: World) -> None:
        world.tools["uv"] = None
        runner = FakeRunner(python_dir=world.python_dir)

        code, _, err = _main(world, runner)

        assert code == 1
        assert "uv is not on PATH" in err
        assert runner.captured == []
        assert runner.streamed == []

    @pytest.mark.parametrize(
        "content",
        [b"", b"print(1)\n", b"#!/bin/bash\n", b"#!/usr/bin/env\n", b"\xcf\xfa\xed\xfe\x00"],
        ids=["empty", "no-shebang", "shell", "env-only", "binary"],
    )
    def test_playbook_script_that_does_not_name_python_is_refused(
        self, world: World, content: bytes
    ) -> None:
        world.playbook.write_bytes(content)
        runner = FakeRunner(python_dir=world.python_dir)

        code, _, err = _main(world, runner)

        assert code == 1
        assert err.strip() != "ansible-python-upgrade:"
        assert runner.streamed == []

    def test_unreadable_playbook_path_is_refused(self, world: World) -> None:
        world.tools["ansible-playbook"] = str(world.root)

        code, _, err = _main(world, FakeRunner(python_dir=world.python_dir))

        assert code == 1
        assert "cannot read" in err

    def test_env_shebang_is_resolved_through_which(self, world: World) -> None:
        world.playbook.write_text("#!/usr/bin/env python3.13\n", encoding="utf-8")
        world.tools["python3.13"] = str(world.interpreter)
        runner = FakeRunner(python_dir=world.python_dir)

        code, _, _ = _main(world, runner)

        assert code == 0
        assert runner.streamed == [[UV_PATH, "python", "upgrade", MINOR]]
        assert [str(world.interpreter), "-c", "pass"] in runner.captured

    def test_env_shebang_naming_a_python_missing_from_path_is_refused(self, world: World) -> None:
        world.playbook.write_text("#!/usr/bin/env python3.13\n", encoding="utf-8")
        runner = FakeRunner(python_dir=world.python_dir)

        code, _, err = _main(world, runner)

        assert code == 1
        assert "python3.13" in err
        assert runner.streamed == []

    def test_uv_that_cannot_report_its_python_dir_is_refused(self, world: World) -> None:
        runner = FakeRunner(dir_result=_done(2, "", "uv exploded"))

        code, _, err = _main(world, runner)

        assert code == 1
        assert "uv exploded" in err
        assert runner.streamed == []


class TestMainUnmanagedInterpreter:
    def test_interpreter_outside_the_uv_dir_exits_zero_and_upgrades_nothing(
        self, world: World
    ) -> None:
        system_python = world.root / "usr" / "bin" / "python3"
        _write_executable(system_python)
        world.playbook.write_text(f"#!{system_python}\n", encoding="utf-8")
        runner = FakeRunner(python_dir=world.python_dir)

        code, out, err = _main(world, runner)

        assert code == 0
        assert err == ""
        assert str(system_python) in out
        assert "does not manage" in out
        assert runner.streamed == []
        assert [str(system_python), "-c", "pass"] not in runner.captured

    def test_unmanaged_interpreter_is_left_alone_even_when_the_uv_tree_is_foreign(
        self, world: World
    ) -> None:
        system_python = world.root / "usr" / "bin" / "python3"
        _write_executable(system_python)
        world.playbook.write_text(f"#!{system_python}\n", encoding="utf-8")

        code, _, _ = _main(world, FakeRunner(python_dir=world.python_dir), uid=STRANGER)

        assert code == 0


class TestMainBrokenInterpreter:
    def test_interpreter_that_does_not_run_asks_for_a_reinstall(self, world: World) -> None:
        runner = FakeRunner(python_dir=world.python_dir, interpreter_returncode=1)

        code, _, err = _main(world, runner)

        assert code == 1
        assert REINSTALL in err
        assert runner.streamed == []

    def test_interpreter_that_does_not_run_is_reported_under_no_upgrade_too(
        self, world: World
    ) -> None:
        runner = FakeRunner(python_dir=world.python_dir, interpreter_returncode=1)

        code, _, err = _main(world, runner, "--no-upgrade")

        assert code == 1
        assert REINSTALL in err

    def test_missing_interpreter_file_still_names_the_minor_from_its_path(
        self, world: World
    ) -> None:
        world.interpreter.unlink()
        runner = FakeRunner(
            python_dir=world.python_dir, interpreter_error=FileNotFoundError("gone")
        )

        code, _, err = _main(world, runner)

        assert code == 1
        assert REINSTALL in err
        assert runner.streamed == []

    def test_hanging_interpreter_is_reported_as_broken(self, world: World) -> None:
        runner = FakeRunner(
            python_dir=world.python_dir,
            interpreter_error=subprocess.TimeoutExpired([str(world.interpreter)], 30),
        )

        code, _, err = _main(world, runner)

        assert code == 1
        assert REINSTALL in err

    def test_broken_interpreter_is_reported_before_the_ownership_check(self, world: World) -> None:
        runner = FakeRunner(python_dir=world.python_dir, interpreter_returncode=1)

        _, _, err = _main(world, runner, uid=STRANGER)

        assert REINSTALL in err
        assert "not owned by you" not in err

    def test_vanished_installation_that_still_runs_is_reported_not_raised(
        self, world: World
    ) -> None:
        shutil.rmtree(world.installation)

        code, _, err = _main(world, FakeRunner(python_dir=world.python_dir))

        assert code == 1
        assert "cannot inspect" in err


class TestMainForeignOwnership:
    @pytest.mark.parametrize("argv", [(), ("--no-upgrade",)], ids=["upgrade", "no-upgrade"])
    def test_foreign_files_refuse_before_anything_is_upgraded(
        self, world: World, argv: tuple[str, ...]
    ) -> None:
        runner = FakeRunner(python_dir=world.python_dir)

        code, out, err = _main(world, runner, *argv, uid=STRANGER)

        assert code == 1
        assert out == ""
        assert runner.streamed == []
        assert "path(s)" in err
        assert f'sudo chown -R "$(id -un)" "{world.installation.resolve()}"' in err

    def test_reports_the_total_and_at_most_five_paths(self, world: World) -> None:
        for index in range(9):
            (world.installation / "lib" / f"junk{index}.pyc").write_text("", encoding="utf-8")
        runner = FakeRunner(python_dir=world.python_dir)

        _, _, err = _main(world, runner, uid=STRANGER)

        total = 1 + len(list(world.installation.rglob("*")))
        assert f"{total} path(s)" in err
        listed = [line for line in err.splitlines() if line.startswith("  /")]
        assert len(listed) == 5

    def test_only_the_files_of_ansibles_installation_count(self, world: World) -> None:
        other = world.python_dir / "cpython-3.12.4-macos-aarch64-none"
        (other / "bin").mkdir(parents=True)
        runner = FakeRunner(python_dir=world.python_dir)

        _, _, err = _main(world, runner, uid=STRANGER)

        assert str(other) not in err
        assert f"{1 + len(list(world.installation.rglob('*')))} path(s)" in err

    def test_foreign_check_follows_the_interpreter_through_a_venv_symlink(
        self, world: World
    ) -> None:
        venv_python = world.root / "venv" / "bin" / "python"
        venv_python.parent.mkdir(parents=True)
        venv_python.symlink_to(world.interpreter)
        world.playbook.write_text(f"#!{venv_python}\n", encoding="utf-8")
        runner = FakeRunner(python_dir=world.python_dir)

        code, _, err = _main(world, runner, uid=STRANGER)

        assert code == 1
        assert str(world.installation.resolve()) in err
        assert runner.streamed == []

    def test_a_symlinked_uv_python_dir_is_resolved(self, world: World) -> None:
        alias = world.root / "alias"
        alias.symlink_to(world.python_dir)
        runner = FakeRunner(python_dir=alias)

        code, _, _ = _main(world, runner)

        assert code == 0
        assert runner.streamed == [[UV_PATH, "python", "upgrade", MINOR]]


class TestMainUpgrade:
    def test_no_upgrade_with_a_clean_installation_exits_zero_without_streaming(
        self, world: World
    ) -> None:
        runner = FakeRunner(python_dir=world.python_dir)

        code, out, err = _main(world, runner, "--no-upgrade")

        assert code == 0
        assert err == ""
        assert MINOR in out
        assert INSTALLATION in out
        assert runner.streamed == []

    def test_upgrade_streams_exactly_the_minor_of_ansibles_python(self, world: World) -> None:
        runner = FakeRunner(python_dir=world.python_dir)

        code, _, err = _main(world, runner)

        assert code == 0
        assert err == ""
        assert runner.streamed == [[UV_PATH, "python", "upgrade", MINOR]]

    def test_the_check_runs_before_the_upgrade(self, world: World) -> None:
        events: list[str] = []

        class Recording(FakeRunner):
            def capture(
                self, argv: Sequence[str], *, timeout: float
            ) -> subprocess.CompletedProcess[str]:
                events.append("capture")
                return super().capture(argv, timeout=timeout)

            def stream(
                self, argv: Sequence[str], *, extra_env: Mapping[str, str] | None = None
            ) -> int:
                events.append("stream")
                return super().stream(argv, extra_env=extra_env)

        _main(world, Recording(python_dir=world.python_dir))

        assert events == ["capture", "capture", "stream"]

    def test_minor_comes_from_the_interpreter_not_from_other_installations(
        self, world: World
    ) -> None:
        (world.python_dir / "cpython-3.12.4-macos-aarch64-none" / "bin").mkdir(parents=True)
        runner = FakeRunner(python_dir=world.python_dir)

        _main(world, runner)

        assert runner.streamed == [[UV_PATH, "python", "upgrade", MINOR]]

    def test_failed_upgrade_exits_one_names_the_minor_and_the_exit_code(self, world: World) -> None:
        runner = FakeRunner(python_dir=world.python_dir, stream_returncode=7)

        code, _, err = _main(world, runner)

        assert code == 1
        assert f"uv python upgrade {MINOR}" in err
        assert "exit 7" in err
        assert REINSTALL in err

    def test_unknown_argument_is_a_usage_error(self, world: World) -> None:
        with pytest.raises(SystemExit) as raised:
            _main(world, FakeRunner(python_dir=world.python_dir), "--force")
        assert raised.value.code == 2


TOOL_UPGRADE = [UV_PATH, "tool", "upgrade", "ansible"]
PYTHON_UPGRADE = [UV_PATH, "python", "upgrade", MINOR]
TOOL_REINSTALL = "uv tool install --force --with-executables-from ansible-core ansible"


def _link_interpreter(world: World, link: Path) -> Path:
    link.parent.mkdir(parents=True)
    link.symlink_to(world.interpreter)
    world.playbook.write_text(f"#!{link}\n", encoding="utf-8")
    return link


@pytest.fixture
def tool_dir(world: World) -> Path:
    return world.root / "uv" / "tools"


class TestMainAnsibleUvTool:
    def test_upgrade_mode_upgrades_the_tool_after_the_python_with_managed_python_only(
        self, world: World, tool_dir: Path
    ) -> None:
        _link_interpreter(world, tool_dir / "ansible" / "bin" / "python")
        runner = FakeRunner(python_dir=world.python_dir, tool_dir=tool_dir)

        code, _, err = _main(world, runner)

        assert code == 0
        assert err == ""
        assert runner.streamed == [PYTHON_UPGRADE, TOOL_UPGRADE]
        assert runner.streamed_env[-1] == {"UV_PYTHON_PREFERENCE": "only-managed"}

    def test_failed_tool_upgrade_exits_one_with_its_exit_code_and_the_reinstall_command(
        self, world: World, tool_dir: Path
    ) -> None:
        _link_interpreter(world, tool_dir / "ansible" / "bin" / "python")
        runner = FakeRunner(
            python_dir=world.python_dir,
            tool_dir=tool_dir,
            stream_returncodes={tuple(TOOL_UPGRADE): 5},
        )

        code, _, err = _main(world, runner)

        assert code == 1
        assert "`uv tool upgrade ansible` failed (exit 5)" in err
        assert TOOL_REINSTALL in err
        assert runner.streamed == [PYTHON_UPGRADE, TOOL_UPGRADE]

    def test_no_upgrade_streams_nothing(self, world: World, tool_dir: Path) -> None:
        _link_interpreter(world, tool_dir / "ansible" / "bin" / "python")
        runner = FakeRunner(python_dir=world.python_dir, tool_dir=tool_dir)

        code, _, err = _main(world, runner, "--no-upgrade")

        assert code == 0
        assert err == ""
        assert runner.streamed == []

    @pytest.mark.parametrize(
        "relative",
        [
            "pipx/venvs/ansible/bin/python",
            "uv/tools/ansible-lint/bin/python",
            "uv/tools/nested/ansible/bin/python",
        ],
        ids=["pipx-venv", "other-uv-tool", "ansible-nested-below-the-tool-dir"],
    )
    def test_an_interpreter_that_is_not_the_uv_tool_ansible_is_skipped_with_a_notice(
        self, world: World, tool_dir: Path, relative: str
    ) -> None:
        _link_interpreter(world, world.root / relative)
        runner = FakeRunner(python_dir=world.python_dir, tool_dir=tool_dir)

        code, out, err = _main(world, runner)

        assert code == 0
        assert err == ""
        assert "Ansible upgrade skipped: it is not the uv tool `ansible`" in out
        assert runner.streamed == [PYTHON_UPGRADE]


class TestPythonCompatibility:
    def test_script_parses_as_python_39(self) -> None:
        ast.parse(SCRIPT.read_text(encoding="utf-8"), filename=str(SCRIPT), feature_version=(3, 9))

    def test_script_uses_only_the_standard_library(self) -> None:
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
        modules = {
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        } | {
            (node.module or "").split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
        }
        assert modules <= set(sys.stdlib_module_names)
