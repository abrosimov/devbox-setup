#!/usr/bin/python3
"""Upgrade Ansible and the uv-managed Python that runs it, before the playbook starts.

`uv python upgrade` deletes an installation before replacing it, so the playbook
never upgrades the minor version it runs on. This pre-flight does it instead,
after checking that the interpreter still runs and that the user owns every file
uv would delete. For the same reason it then upgrades Ansible with `uv tool
upgrade` when Ansible is the uv tool `ansible`: the playbook would otherwise
replace its own controller's files while it runs. Run by `make run` with the
system Python, because the interpreter under check may be the broken one.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, Protocol, TextIO

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

PROG = "ansible-python-upgrade"
ANSIBLE_PLAYBOOK = "ansible-playbook"
ANSIBLE_TOOL = "ansible"
ANSIBLE_TOOL_REINSTALL = (
    "UV_PYTHON_PREFERENCE=only-managed "
    "uv tool install --force --with-executables-from ansible-core ansible"
)
MANAGED_PYTHON_ENV = MappingProxyType({"UV_PYTHON_PREFERENCE": "only-managed"})
UV = "uv"
EXIT_OK = 0
EXIT_FAILED = 1
CHECK_TIMEOUT_SECONDS = 30
SHEBANG_MAX_BYTES = 1024
FOREIGN_PATHS_SHOWN = 5
PYTHON_PROGRAM = re.compile(r"python[0-9.]*")
MINOR_FROM_BASENAME = re.compile(r"python(\d+\.\d+)")
MINOR_FROM_INSTALLATION = re.compile(r"[a-z]+-(\d+\.\d+)")


class PreflightError(Exception):
    pass


@dataclass(frozen=True)
class Installation:
    root: Path
    minor: str


class Runner(Protocol):
    def capture(
        self, argv: Sequence[str], *, timeout: float
    ) -> subprocess.CompletedProcess[str]: ...

    def stream(self, argv: Sequence[str], *, extra_env: Mapping[str, str] | None = None) -> int: ...


class SubprocessRunner:
    def capture(self, argv: Sequence[str], *, timeout: float) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            list(argv),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )

    def stream(self, argv: Sequence[str], *, extra_env: Mapping[str, str] | None = None) -> int:
        env = None if extra_env is None else {**os.environ, **extra_env}
        # No timeout: killing uv mid-upgrade leaves the half-deleted installation
        # this script exists to prevent; uv bounds its own network reads.
        return subprocess.run(list(argv), stdin=subprocess.DEVNULL, env=env, check=False).returncode


def parse_shebang(line: str) -> str:
    if not line.startswith("#!"):
        msg = f"{ANSIBLE_PLAYBOOK} has no shebang line"
        raise PreflightError(msg)
    words = line[2:].split()
    if not words:
        msg = f"{ANSIBLE_PLAYBOOK} has an empty shebang line"
        raise PreflightError(msg)
    program = words[0]
    if Path(program).name == "env":
        arguments = [word for word in words[1:] if not word.startswith("-") and "=" not in word]
        if not arguments:
            msg = f"{ANSIBLE_PLAYBOOK} shebang names no program after env"
            raise PreflightError(msg)
        program = arguments[0]
    if PYTHON_PROGRAM.fullmatch(Path(program).name) is None:
        msg = f"cannot tell which Python runs {ANSIBLE_PLAYBOOK}: its shebang names {program}"
        raise PreflightError(msg)
    return program


def resolve_interpreter(program: str, which: Callable[[str], str | None]) -> str:
    if Path(program).is_absolute():
        return program
    found = which(program)
    if found is None:
        msg = f"{program}, named by the {ANSIBLE_PLAYBOOK} shebang, is not on PATH"
        raise PreflightError(msg)
    return found


def locate_installation(
    interpreter_realpath: Path, python_dir_realpath: Path
) -> Installation | None:
    try:
        relative = interpreter_realpath.relative_to(python_dir_realpath)
    except ValueError:
        return None
    if not relative.parts:
        return None
    root = python_dir_realpath / relative.parts[0]
    basename_match = MINOR_FROM_BASENAME.fullmatch(interpreter_realpath.name)
    if basename_match is not None:
        return Installation(root, basename_match.group(1))
    root_match = MINOR_FROM_INSTALLATION.match(root.name)
    if root_match is not None:
        return Installation(root, root_match.group(1))
    msg = f"cannot tell the Python minor version of {interpreter_realpath}"
    raise PreflightError(msg)


def find_foreign_paths(root: Path, uid: int) -> list[Path]:
    foreign: list[Path] = []
    if root.lstat().st_uid != uid:
        foreign.append(root)
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        for name in [*dirnames, *filenames]:
            path = Path(directory) / name
            if path.lstat().st_uid != uid:
                foreign.append(path)
    return sorted(foreign)


def read_shebang(script: Path) -> str:
    try:
        with script.open("rb") as handle:
            first_line = handle.readline(SHEBANG_MAX_BYTES)
    except OSError as error:
        msg = f"cannot read {script}: {error.strerror}"
        raise PreflightError(msg) from error
    return first_line.decode("utf-8", errors="replace").rstrip("\r\n")


def _uv_dir(runner: Runner, uv: str, kind: str) -> Path:
    try:
        completed = runner.capture([uv, kind, "dir"], timeout=CHECK_TIMEOUT_SECONDS)
    except (OSError, subprocess.TimeoutExpired) as error:
        msg = f"`uv {kind} dir` did not run: {error}"
        raise PreflightError(msg) from error
    directory = completed.stdout.strip()
    if completed.returncode != 0 or not directory:
        detail = completed.stderr.strip() or f"exit {completed.returncode}"
        msg = f"`uv {kind} dir` failed: {detail}"
        raise PreflightError(msg)
    return Path(directory)


def uv_python_dir(runner: Runner, uv: str) -> Path:
    return _uv_dir(runner, uv, "python")


def uv_tool_dir(runner: Runner, uv: str) -> Path:
    return _uv_dir(runner, uv, "tool")


def interpreter_runs(runner: Runner, interpreter: str) -> bool:
    try:
        completed = runner.capture([interpreter, "-c", "pass"], timeout=CHECK_TIMEOUT_SECONDS)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return completed.returncode == 0


def foreign_paths_message(root: Path, foreign: Sequence[Path]) -> str:
    shown = "\n".join(f"  {path}" for path in foreign[:FOREIGN_PATHS_SHOWN])
    return (
        f"{len(foreign)} path(s) in {root} are not owned by you, so `uv python upgrade` "
        f"would delete part of Ansible's Python and then fail. First of them:\n{shown}\n"
        f"Give them back and re-run:\n"
        f'  sudo chown -R "$(id -un)" "{root}"'
    )


def runs_from_ansible_tool(runner: Runner, uv: str, interpreter: str) -> bool:
    # Unresolved on purpose: the realpath of a uv tool's Python lies in `uv python dir`.
    interpreter_path = Path(interpreter).absolute()
    if ANSIBLE_TOOL not in interpreter_path.parent.parts:
        return False
    environment = uv_tool_dir(runner, uv).absolute() / ANSIBLE_TOOL
    return environment in interpreter_path.parents


def _is_inside(path: Path, directory: Path) -> bool:
    return (
        directory.absolute() in path.absolute().parents
        or Path(os.path.realpath(directory)) in Path(os.path.realpath(path)).parents
    )


def not_ansible_tool_notice(playbook: str, virtual_env: str | None) -> str:
    if virtual_env and _is_inside(Path(playbook), Path(virtual_env)):
        return (
            f"{PROG}: Ansible upgrade skipped: it comes from the active virtualenv {virtual_env} "
            f"({ANSIBLE_PLAYBOOK} on PATH is {playbook}), which this run does not upgrade. "
            f"Run `deactivate` before `make` so that the uv tool `{ANSIBLE_TOOL}` is used."
        )
    return (
        f"{PROG}: Ansible upgrade skipped: it is not the uv tool `{ANSIBLE_TOOL}` "
        f"({ANSIBLE_PLAYBOOK} on PATH is {playbook}). To switch to the uv tool, run:\n"
        f"  {ANSIBLE_TOOL_REINSTALL}"
    )


def unmanaged_ansible_tool_notice(playbook: str, interpreter: str) -> str:
    return (
        f"{PROG}: Ansible upgrade skipped: it is the uv tool `{ANSIBLE_TOOL}` "
        f"({ANSIBLE_PLAYBOOK} on PATH is {playbook}), but its Python {interpreter} is not "
        f"managed by uv. To reinstall it on a uv-managed Python, run:\n"
        f"  {ANSIBLE_TOOL_REINSTALL}"
    )


def unmanaged_python_notice(
    runner: Runner, uv: str, interpreter: str, playbook: str, virtual_env: str | None
) -> str:
    if runs_from_ansible_tool(runner, uv, interpreter):
        return unmanaged_ansible_tool_notice(playbook, interpreter)
    return not_ansible_tool_notice(playbook, virtual_env)


def upgrade_ansible_tool(
    runner: Runner,
    uv: str,
    interpreter: str,
    *,
    playbook: str,
    virtual_env: str | None,
    stdout: TextIO,
) -> None:
    if not runs_from_ansible_tool(runner, uv, interpreter):
        print(not_ansible_tool_notice(playbook, virtual_env), file=stdout)
        return
    returncode = runner.stream([uv, "tool", "upgrade", ANSIBLE_TOOL], extra_env=MANAGED_PYTHON_ENV)
    if returncode != 0:
        msg = (
            f"`uv tool upgrade {ANSIBLE_TOOL}` failed (exit {returncode}). "
            f"If Ansible no longer starts, reinstall it:\n"
            f"  {ANSIBLE_TOOL_REINSTALL}"
        )
        raise PreflightError(msg)


def preflight(
    *,
    upgrade: bool,
    runner: Runner,
    which: Callable[[str], str | None],
    uid: int,
    stdout: TextIO,
    virtual_env: str | None,
) -> None:
    playbook = which(ANSIBLE_PLAYBOOK)
    if playbook is None:
        msg = f"{ANSIBLE_PLAYBOOK} is not on PATH; run `make init` first"
        raise PreflightError(msg)
    interpreter = resolve_interpreter(parse_shebang(read_shebang(Path(playbook))), which)
    uv = which(UV)
    if uv is None:
        msg = f"{UV} is not on PATH; it manages the Python that may run Ansible"
        raise PreflightError(msg)
    python_dir = Path(os.path.realpath(uv_python_dir(runner, uv)))
    installation = locate_installation(Path(os.path.realpath(interpreter)), python_dir)
    if installation is None:
        print(
            f"{PROG}: Ansible runs on {interpreter}, which uv does not manage, "
            "so this run neither checks nor upgrades it",
            file=stdout,
        )
        if upgrade:
            print(
                unmanaged_python_notice(runner, uv, interpreter, playbook, virtual_env),
                file=stdout,
            )
        return
    if not interpreter_runs(runner, interpreter):
        msg = (
            f"Ansible's Python {installation.minor} ({interpreter}) is broken. Reinstall it:\n"
            f"  uv python install --reinstall {installation.minor}"
        )
        raise PreflightError(msg)
    try:
        foreign = find_foreign_paths(installation.root, uid)
    except OSError as error:
        msg = f"cannot inspect {installation.root}: {error}"
        raise PreflightError(msg) from error
    if foreign:
        raise PreflightError(foreign_paths_message(installation.root, foreign))
    if not upgrade:
        print(
            f"{PROG}: Ansible's Python {installation.minor} ({installation.root.name}) "
            "runs and is owned by you",
            file=stdout,
        )
        return
    returncode = runner.stream([uv, "python", "upgrade", installation.minor])
    if returncode != 0:
        msg = (
            f"`uv python upgrade {installation.minor}` failed (exit {returncode}). "
            f"If Ansible no longer starts, reinstall its Python:\n"
            f"  uv python install --reinstall {installation.minor}"
        )
        raise PreflightError(msg)
    upgrade_ansible_tool(
        runner, uv, interpreter, playbook=playbook, virtual_env=virtual_env, stdout=stdout
    )


def _parse_arguments(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog=PROG, description=__doc__)
    parser.add_argument(
        "--no-upgrade",
        action="store_true",
        help="only check that Ansible's Python runs and is owned by you",
    )
    parser.add_argument(
        "--virtual-env",
        metavar="PATH",
        help="the active virtualenv (empty means none); defaults to $VIRTUAL_ENV",
    )
    return parser.parse_args(argv)


def main(
    argv: Sequence[str] | None = None,
    *,
    runner: Runner | None = None,
    which: Callable[[str], str | None] = shutil.which,
    uid: int | None = None,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
    environ: Mapping[str, str] = os.environ,
) -> int:
    arguments = _parse_arguments(argv)
    virtual_env: str | None = arguments.virtual_env
    if virtual_env is None:
        virtual_env = environ.get("VIRTUAL_ENV")
    try:
        preflight(
            upgrade=not arguments.no_upgrade,
            runner=SubprocessRunner() if runner is None else runner,
            which=which,
            uid=os.getuid() if uid is None else uid,
            stdout=stdout,
            virtual_env=virtual_env or None,
        )
    except PreflightError as error:
        print(f"{PROG}: {error}", file=stderr)
        return EXIT_FAILED
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
