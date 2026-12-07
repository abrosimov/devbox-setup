"""Static contract of the guard around the uv-managed Python that runs Ansible.

Every play keeps root from writing bytecode into that interpreter, and `make run` upgrades it
through scripts/ansible-python-upgrade.py before the playbook starts. Behaviour of the script is
covered by tests/scripts/test_ansible_python_upgrade.py, and that of the playbook's own uv tasks by
tests/deploy/test_upgrade_mode.py.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
PLAYBOOKS = sorted((REPO_ROOT / "playbooks").glob("*.yml"))
MAKEFILE = REPO_ROOT / "Makefile"
TARGET = "ansible-python-upgrade"
SCRIPT_RECIPE = "/usr/bin/python3 scripts/ansible-python-upgrade.py"
NO_UPGRADE = "--no-upgrade"


def _plays(path: Path) -> list[dict[str, object]]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, list), path.name
    plays: list[dict[str, object]] = []
    for item in loaded:
        assert isinstance(item, dict), path.name
        plays.append({str(key): value for key, value in item.items()})
    return plays


def _logical_lines() -> list[str]:
    return MAKEFILE.read_text(encoding="utf-8").replace("\\\n", " ").splitlines()


def _prerequisites(target: str) -> list[str]:
    for line in _logical_lines():
        if line.startswith(f"{target}:"):
            return line.partition(":")[2].split()
    msg = f"no rule for {target} in the Makefile"
    raise AssertionError(msg)


def _make_dry_run(
    tmp_path: Path, *args: str, virtual_env: str | None = None
) -> subprocess.CompletedProcess[str]:
    make = shutil.which("make")
    assert make is not None, "make is required to run the Makefile tests"
    environment = {"PATH": os.environ["PATH"], "HOME": str(tmp_path), "TMPDIR": str(tmp_path)}
    if virtual_env is not None:
        environment["VIRTUAL_ENV"] = virtual_env
    return subprocess.run(
        [make, "-n", "-f", str(MAKEFILE), *args],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def test_playbooks_are_found() -> None:
    assert {path.name for path in PLAYBOOKS} >= {"main.yml", "dotfiles.yml", "shell.yml"}


@pytest.mark.parametrize("path", PLAYBOOKS, ids=lambda path: path.name)
def test_every_play_keeps_python_from_writing_bytecode(path: Path) -> None:
    plays = _plays(path)
    assert plays
    for play in plays:
        environment = play.get("environment")
        assert isinstance(environment, dict), (path.name, play.get("name"))
        assert environment.get("PYTHONDONTWRITEBYTECODE") == "1", (path.name, play.get("name"))


@pytest.mark.parametrize("path", PLAYBOOKS, ids=lambda path: path.name)
def test_every_play_defers_homebrew_cleanup_until_ansible_exits(path: Path) -> None:
    plays = _plays(path)
    assert plays
    for play in plays:
        environment = play.get("environment")
        assert isinstance(environment, dict), (path.name, play.get("name"))
        assert environment.get("HOMEBREW_NO_INSTALL_CLEANUP") == "1", (path.name, play.get("name"))


def _recipe(target: str) -> list[str]:
    lines = _logical_lines()
    start = next(i for i, line in enumerate(lines) if line.startswith(f"{target}:"))
    conditionals = ("ifndef", "ifdef", "ifeq", "ifneq", "else", "endif")
    recipe: list[str] = []
    for line in lines[start + 1 :]:
        if line.strip() and not line.startswith("\t") and not line.startswith(conditionals):
            break
        command = line.strip().lstrip("@").strip()
        if line.startswith("\t") and command and not command.startswith("#"):
            recipe.append(command)
    return recipe


def _recipe_index(recipe: list[str], needle: str) -> int:
    return next(i for i, command in enumerate(recipe) if needle in command)


def test_run_cleans_homebrew_after_ansible_playbook() -> None:
    recipe = _recipe("run")

    assert _recipe_index(recipe, "brew cleanup") > _recipe_index(recipe, "ansible-playbook")


def test_run_cleanup_failure_cannot_fail_the_target() -> None:
    recipe = _recipe("run")

    command = recipe[_recipe_index(recipe, "brew cleanup")]
    assert re.search(r"brew cleanup\s*\|\|", command), command


def test_target_is_phony_so_it_runs_on_every_invocation() -> None:
    phony = next(line for line in _logical_lines() if line.startswith(".PHONY:"))
    assert TARGET in phony.removeprefix(".PHONY:").split()


def test_run_waits_for_the_upgrade_before_anything_else() -> None:
    assert _prerequisites("run")[0] == TARGET


def test_make_runs_the_upgrade_before_any_other_recipe_of_run(tmp_path: Path) -> None:
    result = _make_dry_run(tmp_path, "run", "PROFILE=personal")

    assert result.stdout.splitlines()[0].strip() == f"{SCRIPT_RECIPE} {_virtual_env_option('')}"


VIRTUAL_ENVS = [None, "/Users/u/.venvs/ansible"]
VIRTUAL_ENV_IDS = ["unset", "set"]


def _virtual_env_option(value: str) -> str:
    return f"--virtual-env '{value}'"


@pytest.mark.parametrize("virtual_env", VIRTUAL_ENVS, ids=VIRTUAL_ENV_IDS)
@pytest.mark.parametrize(
    "extra",
    ["", "-e foo=bar", "-e devbox_upgrade_mode=true", "-e devbox_upgrade_mode=falsey"],
)
def test_upgrade_is_requested_by_default_and_for_an_upgrade_run(
    tmp_path: Path, extra: str, virtual_env: str | None
) -> None:
    result = _make_dry_run(tmp_path, TARGET, f"EXTRA_VARS={extra}", virtual_env=virtual_env)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"{SCRIPT_RECIPE} {_virtual_env_option(virtual_env or '')}"


@pytest.mark.parametrize("virtual_env", VIRTUAL_ENVS, ids=VIRTUAL_ENV_IDS)
@pytest.mark.parametrize(
    "extra",
    [
        "-e devbox_upgrade_mode=false",
        "-e devbox_upgrade_mode=False",
        "-e devbox_upgrade_mode=no",
        "-e devbox_upgrade_mode=0",
        "-e foo=bar -e devbox_upgrade_mode=false --tags packages",
    ],
)
def test_install_only_run_passes_no_upgrade(
    tmp_path: Path, extra: str, virtual_env: str | None
) -> None:
    result = _make_dry_run(tmp_path, TARGET, f"EXTRA_VARS={extra}", virtual_env=virtual_env)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == (
        f"{SCRIPT_RECIPE} {_virtual_env_option(virtual_env or '')} {NO_UPGRADE}"
    )


@pytest.mark.parametrize("virtual_env", VIRTUAL_ENVS, ids=VIRTUAL_ENV_IDS)
def test_virtual_env_reaches_the_script_as_an_option_never_as_an_environment_prefix(
    tmp_path: Path, virtual_env: str | None
) -> None:
    result = _make_dry_run(tmp_path, TARGET, virtual_env=virtual_env)

    assert result.returncode == 0, result.stderr
    assert "VIRTUAL_ENV=" not in result.stdout
    assert result.stdout.strip().startswith(SCRIPT_RECIPE)


def test_recipe_uses_the_system_python_and_an_existing_script() -> None:
    assert (REPO_ROOT / "scripts/ansible-python-upgrade.py").is_file()
    recipe = next(
        line
        for line in MAKEFILE.read_text(encoding="utf-8").splitlines()
        if "scripts/ansible-python-upgrade.py" in line and line.startswith("\t")
    )
    assert recipe.lstrip("\t@").startswith("/usr/bin/python3 ")


def test_script_is_linted_and_type_checked_with_its_test() -> None:
    line = next(line for line in _logical_lines() if line.startswith("PY_PATHS_COMMON :="))
    paths = line.partition(":=")[2].split()
    assert "scripts/ansible-python-upgrade.py" in paths
    assert "tests/scripts/test_ansible_python_upgrade.py" in paths
