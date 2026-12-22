"""Static contract of the sops age key tasks, the profile switch and the sops formula.

The activation expression is rendered against the role defaults overlaid by a profile, and the
remaining guarantees are read off the task structure, as test_openbao_age_identity_deploy.py does
for the OpenBao identity.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from jinja2 import Environment, StrictUndefined

REPO_ROOT = Path(__file__).resolve().parents[2]
ROLE = REPO_ROOT / "roles/devbox"
TASKS = ROLE / "tasks/darwin/configure_sops_age_key.yml"
MAIN_DARWIN = ROLE / "tasks/main_darwin.yml"
PROFILES = REPO_ROOT / "profiles"

TAG = "sops"
SWITCH = "devbox_sops_age_key_enabled"
AGE_KEYGEN = "/opt/homebrew/bin/age-keygen"
KEY_FILE = "{{ devbox_sops_age_key_file }}"

type Yaml = str | int | float | bool | list[Yaml] | dict[str, Yaml] | None
type Node = dict[str, Yaml]


def _mapping(value: Yaml) -> Node:
    assert isinstance(value, dict)
    return value


def _mappings(value: Yaml) -> list[Node]:
    assert isinstance(value, list)
    return [_mapping(item) for item in value]


def _strings(value: Yaml) -> list[str]:
    assert isinstance(value, list)
    return [str(item) for item in value]


def _parse(path: Path) -> Yaml:
    parsed: Yaml = yaml.safe_load(path.read_text(encoding="utf-8"))
    return parsed


def _load(path: Path) -> list[Node]:
    return _mappings(_parse(path))


def _all_tasks(tasks: list[Node]) -> list[Node]:
    flat: list[Node] = []
    for task in tasks:
        flat.append(task)
        flat.extend(_all_tasks(_mappings(task.get("block", []))))
    return flat


def _task(fragment: str) -> Node:
    return next(t for t in _all_tasks(_load(TASKS)) if fragment in str(t["name"]))


def _block() -> Node:
    return next(t for t in _load(TASKS) if "block" in t)


def _block_names() -> list[str]:
    return [str(t["name"]) for t in _mappings(_block()["block"])]


def _role_defaults() -> Node:
    merged: Node = {}
    for path in sorted((ROLE / "defaults/main").glob("*.yml")):
        merged.update(_mapping(_parse(path) or {}))
    return merged


def _profile(name: str) -> Node:
    return _mapping(_parse(PROFILES / f"{name}.yml") or {})


def _profile_variables(name: str) -> Node:
    variables = _role_defaults()
    variables.update(_profile(name))
    return variables


def _truthy(value: Yaml) -> bool:
    return value is True or str(value).lower() in {"true", "yes", "1"}


def _env() -> Environment:
    env = Environment(undefined=StrictUndefined, autoescape=True)
    env.filters["bool"] = _truthy
    return env


def _set_fact(key: str) -> str:
    facts = _mapping(_task("resolve paths")["ansible.builtin.set_fact"])
    return str(facts[key])


def _active(variables: Node) -> bool:
    rendered = _env().from_string(_set_fact("devbox_sops_age_key_active")).render(**variables)
    assert rendered.strip() in {"True", "False"}
    return rendered.strip() == "True"


def _resolved(key: str, home: str = "/Users/u") -> str:
    return _env().from_string(_set_fact(key)).render(ansible_facts={"env": {"HOME": home}})


@pytest.mark.parametrize(("value", "expected"), [(True, True), (False, False)])
def test_key_is_managed_exactly_when_the_switch_is_on(*, value: bool, expected: bool) -> None:
    assert _active({SWITCH: value}) is expected


def test_key_is_not_managed_when_the_switch_is_undefined() -> None:
    assert _active({}) is False


def test_role_defaults_leave_the_switch_off() -> None:
    assert _role_defaults()[SWITCH] is False


def test_work_profile_manages_the_key_and_personal_does_not() -> None:
    assert _active(_profile_variables("work")) is True
    assert _active(_profile_variables("personal")) is False


def test_key_lives_where_sops_looks_for_it_on_macos() -> None:
    assert _resolved("devbox_sops_age_dir") == "/Users/u/Library/Application Support/sops/age"
    assert _resolved("devbox_sops_age_key_file") == (
        "/Users/u/Library/Application Support/sops/age/keys.txt"
    )


def test_the_only_top_level_entries_are_the_paths_and_the_gated_block() -> None:
    tasks = _load(TASKS)
    assert len(tasks) == 2
    assert "ansible.builtin.set_fact" in tasks[0]
    assert tasks[1]["when"] == "devbox_sops_age_key_active | bool"


def test_no_task_ever_removes_the_key() -> None:
    for task in _all_tasks(_load(TASKS)):
        file_args = task.get("ansible.builtin.file")
        if file_args is not None:
            assert _mapping(file_args).get("state") != "absent", task["name"]
        assert "removes" not in str(task)


def test_age_keygen_presence_is_asserted_before_anything_is_generated() -> None:
    names = _block_names()

    def index(fragment: str) -> int:
        return next(i for i, name in enumerate(names) if fragment in name)

    assert index("look for age-keygen") < index("require age-keygen")
    assert index("require age-keygen") < index("ensure the directory exists")
    assert index("ensure the directory exists") < index("generate the key if absent")
    assert index("generate the key if absent") < index("restrict the key to its owner")
    assert index("restrict the key to its owner") < index("read the public key")


def test_presence_assertion_checks_the_binary_that_is_later_run() -> None:
    probe = _task("look for age-keygen")
    assert _mapping(probe["ansible.builtin.stat"])["path"] == AGE_KEYGEN
    check = _mapping(_task("require age-keygen")["ansible.builtin.assert"])
    assert _strings(check["that"]) == [f"{probe['register']}.stat.exists"]
    assert "brew install age" in " ".join(str(check["fail_msg"]).split())
    for name in ("generate the key if absent", "read the public key"):
        argv = _strings(_mapping(_task(name)["ansible.builtin.command"])["argv"])
        assert argv[0] == AGE_KEYGEN


def test_generation_never_overwrites_an_existing_key() -> None:
    command = _mapping(_task("generate the key if absent")["ansible.builtin.command"])
    assert command["creates"] == KEY_FILE
    assert _strings(command["argv"]) == [AGE_KEYGEN, "-o", KEY_FILE]


def test_directory_is_private_and_key_is_owner_only() -> None:
    directory = _mapping(_task("ensure the directory exists")["ansible.builtin.file"])
    assert directory == {"path": "{{ devbox_sops_age_dir }}", "state": "directory", "mode": "0700"}
    restrict = _mapping(_task("restrict the key to its owner")["ansible.builtin.file"])
    assert restrict == {"path": KEY_FILE, "mode": "0600"}


def test_public_key_is_derived_with_the_public_flag_and_never_changes_state() -> None:
    task = _task("read the public key")
    argv = _strings(_mapping(task["ansible.builtin.command"])["argv"])
    assert argv == [AGE_KEYGEN, "-y", KEY_FILE]
    assert task["changed_when"] is False


def test_only_the_public_key_is_printed_never_the_key_file() -> None:
    register = str(_task("read the public key")["register"])
    message = str(_mapping(_task("show the public key")["ansible.builtin.debug"])["msg"])
    assert f"{register}.stdout" in message
    for task in _all_tasks(_load(TASKS)):
        for module in ("ansible.builtin.slurp", "ansible.builtin.shell", "ansible.builtin.fetch"):
            assert module not in task, task["name"]


@pytest.mark.parametrize(
    "fragment", ["restrict the key to its owner", "read the public key", "show the public key"]
)
def test_tasks_that_need_the_generated_file_are_skipped_in_check_mode(fragment: str) -> None:
    assert _task(fragment)["when"] == "not ansible_check_mode"


def test_every_task_carries_the_sops_tag() -> None:
    for task in _load(TASKS):
        assert _strings(task["tags"]) == [TAG], task["name"]


def test_key_task_is_included_after_the_brew_formulae_outside_dev_mode() -> None:
    entries = _load(MAIN_DARWIN)
    wanted = "darwin/configure_sops_age_key.yml"
    matching = [t for t in entries if t.get("ansible.builtin.include_tasks") == wanted]
    assert len(matching) == 1
    assert matching[0]["when"] == "not (dev_mode | default(false) | bool)"
    includes = [str(t.get("ansible.builtin.include_tasks")) for t in _all_tasks(entries)]
    assert includes.index("darwin/install_from_brew_secondary.yml") < includes.index(wanted)


def test_sops_formula_is_installed_on_every_profile() -> None:
    assert "sops" in _strings(_role_defaults()["devbox_brew_secondary"])
    for path in sorted(PROFILES.glob("*.yml")):
        assert "sops" not in _strings(_profile(path.stem).get("devbox_extra_brew", [])), path.name
