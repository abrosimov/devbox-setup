"""Static contract of how the playbook leaves Homebrew ready for `make run`'s `brew cleanup`.

Bytecode that root wrote into a Homebrew keg (a module once ran under become on that keg's
Python) makes `brew cleanup` fail on the keg it can no longer delete. The playbook removes that
bytecode and never runs `brew cleanup` itself; `make run` does after the playbook exits, as pinned
by tests/deploy/test_ansible_python_upgrade_deploy.py.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
TASKS_DIR = REPO_ROOT / "roles" / "devbox" / "tasks"
MAIN_DARWIN = TASKS_DIR / "main_darwin.yml"
FINALIZE_BREW = TASKS_DIR / "darwin" / "finalize_brew.yml"
CELLAR = "/opt/homebrew/Cellar"


@dataclass(frozen=True)
class Task:
    name: str
    include_tasks: str | None
    command_argv: tuple[str, ...] | None
    file_path: str | None
    file_state: str | None
    become: bool | None
    check_mode: bool | None
    changed_when: bool | None
    register: str | None
    loop: str | None


def _str_or_none(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _bool_or_none(value: object) -> bool | None:
    return value if isinstance(value, bool) else None


def _task(raw: object) -> Task:
    assert isinstance(raw, dict)
    command = raw.get("ansible.builtin.command")
    argv = command.get("argv") if isinstance(command, dict) else None
    file_module = raw.get("ansible.builtin.file")
    file_args = file_module if isinstance(file_module, dict) else {}
    return Task(
        name=str(raw.get("name", "")),
        include_tasks=_str_or_none(raw.get("ansible.builtin.include_tasks")),
        command_argv=tuple(str(arg) for arg in argv) if isinstance(argv, list) else None,
        file_path=_str_or_none(file_args.get("path")),
        file_state=_str_or_none(file_args.get("state")),
        become=_bool_or_none(raw.get("become")),
        check_mode=_bool_or_none(raw.get("check_mode")),
        changed_when=_bool_or_none(raw.get("changed_when")),
        register=_str_or_none(raw.get("register")),
        loop=_str_or_none(raw.get("loop")),
    )


def _tasks(path: Path) -> list[Task]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, list), path.name
    return [_task(item) for item in loaded]


def test_no_role_task_runs_brew_cleanup() -> None:
    offenders: list[str] = []
    for path in sorted(TASKS_DIR.rglob("*.yml")):
        loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
        if "brew cleanup" in yaml.safe_dump(loaded) or "- cleanup" in yaml.safe_dump(loaded):
            offenders.append(str(path.relative_to(REPO_ROOT)))
    assert offenders == []


def test_darwin_flow_runs_the_homebrew_step() -> None:
    includes = [task.include_tasks for task in _tasks(MAIN_DARWIN)]
    assert "darwin/finalize_brew.yml" in includes


def test_finds_bytecode_in_the_cellar_the_user_does_not_own() -> None:
    find = _tasks(FINALIZE_BREW)[0]
    argv = find.command_argv
    assert argv is not None

    assert argv[:2] == ("find", CELLAR)
    assert "__pycache__" in argv
    assert "*.pyc" in argv
    user_flag = argv.index("-user")
    assert argv[user_flag - 1] == "!"
    assert argv[user_flag + 1] == "{{ ansible_facts['user_id'] }}"
    assert "-prune" in argv
    assert find.become in (None, False)
    assert find.check_mode is False
    assert find.changed_when is False


def test_removes_every_path_found_as_root() -> None:
    find, remove = _tasks(FINALIZE_BREW)[:2]
    assert find.register is not None

    assert (remove.file_path, remove.file_state) == ("{{ item }}", "absent")
    assert remove.become is True
    assert remove.loop == f"{{{{ {find.register}.stdout_lines }}}}"
