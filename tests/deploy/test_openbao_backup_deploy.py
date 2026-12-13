"""Static contract between the OpenBao backup tasks, their LaunchAgent and the script.

Behavioural coverage of the script lives in tests/scripts/test_openbao_backup.py.
"""

from __future__ import annotations

import plistlib
from pathlib import Path

import pytest
import yaml
from jinja2 import Environment, StrictUndefined

type YamlValue = bool | int | float | str | list[YamlValue] | dict[str, YamlValue] | None
type YamlMap = dict[str, YamlValue]

REPO_ROOT = Path(__file__).resolve().parents[2]
ROLE = REPO_ROOT / "roles/devbox"
TASKS = ROLE / "tasks/darwin/configure_openbao_backup.yml"
MAIN_DARWIN = ROLE / "tasks/main_darwin.yml"
PLAYBOOK = REPO_ROOT / "playbooks/openbao_backup.yml"
PLIST_TEMPLATE = ROLE / "templates/darwin/Library/LaunchAgents/local.openbao-backup.plist.j2"
SCRIPT = REPO_ROOT / "scripts/openbao-backup.py"
PROFILES = REPO_ROOT / "profiles"
SWITCH = "devbox_openbao_backup_enabled"
ACTIVE = "devbox_openbao_backup_active"

HOME = "/Users/u"
DIR = f"{HOME}/.local/share/openbao-backup"
CONFIG = f"{HOME}/.config/openbao-backup/config.json"
LOG = f"{HOME}/Library/Logs/openbao-backup.log"


def _mapping(value: YamlValue) -> YamlMap:
    assert isinstance(value, dict)
    return {str(key): item for key, item in value.items()}


def _mappings(value: YamlValue) -> list[YamlMap]:
    assert isinstance(value, list)
    return [_mapping(item) for item in value]


def _strings(value: YamlValue) -> list[str]:
    assert isinstance(value, list)
    return [str(item) for item in value]


def _load(path: Path) -> list[YamlMap]:
    return _mappings(yaml.safe_load(path.read_text(encoding="utf-8")))


def _all_tasks(tasks: list[YamlMap]) -> list[YamlMap]:
    flat: list[YamlMap] = []
    for task in tasks:
        flat.append(task)
        flat.extend(_all_tasks(_mappings(task.get("block", []))))
    return flat


def _task(suffix: str) -> YamlMap:
    return next(t for t in _all_tasks(_load(TASKS)) if str(t["name"]).endswith(suffix))


def _names(tasks: list[YamlMap]) -> list[str]:
    return [str(task["name"]) for task in tasks]


def _environment() -> Environment:
    env = Environment(undefined=StrictUndefined, autoescape=True)
    env.filters["bool"] = lambda value: value is True or str(value).lower() in {"true", "yes", "1"}
    return env


def _render_plist() -> YamlMap:
    rendered = (
        _environment()
        .from_string(PLIST_TEMPLATE.read_text(encoding="utf-8"))
        .render(
            devbox_openbao_backup_dir=DIR,
            devbox_openbao_backup_config=CONFIG,
            devbox_openbao_backup_log=LOG,
        )
    )
    return _mapping(plistlib.loads(rendered.encode()))


def _resolved_paths() -> dict[str, str]:
    facts = _mapping(_task("resolve paths")["ansible.builtin.set_fact"])
    context = {"ansible_facts": {"env": {"HOME": HOME}, "user_uid": 501}}
    return {
        name: _environment().from_string(str(raw)).render(**context) for name, raw in facts.items()
    }


def _role_defaults() -> YamlMap:
    merged: YamlMap = {}
    for path in sorted((ROLE / "defaults/main").glob("*.yml")):
        merged.update(_mapping(yaml.safe_load(path.read_text(encoding="utf-8")) or {}))
    return merged


def _profile(name: str) -> YamlMap:
    return _mapping(yaml.safe_load((PROFILES / f"{name}.yml").read_text(encoding="utf-8")) or {})


def _decide(variables: YamlMap, *, config_exists: bool) -> bool:
    expression = str(
        _mapping(_task("decide whether this machine backs up")["ansible.builtin.set_fact"])[ACTIVE]
    )
    rendered = (
        _environment()
        .from_string(expression)
        .render(
            **variables,
            devbox_openbao_backup_config_stat={"stat": {"exists": config_exists}},
        )
    )
    assert rendered.strip() in {"True", "False"}
    return rendered.strip() == "True"


def _active(profile: str, *, config_exists: bool) -> bool:
    return _decide({**_role_defaults(), **_profile(profile)}, config_exists=config_exists)


def test_agent_runs_the_deployed_script_with_the_system_interpreter() -> None:
    plist = _render_plist()
    assert plist["Label"] == "local.openbao-backup"
    assert plist["ProgramArguments"] == [
        "/usr/bin/python3",
        f"{DIR}/openbao-backup.py",
        "--config",
        CONFIG,
        "--log",
        LOG,
    ]


def test_agent_runs_once_a_day_at_a_fixed_time_and_not_at_load() -> None:
    plist = _render_plist()
    slot = _mapping(plist["StartCalendarInterval"])
    assert set(slot) == {"Hour", "Minute"}
    assert isinstance(slot["Hour"], int)
    assert isinstance(slot["Minute"], int)
    assert 0 <= slot["Hour"] <= 23
    assert 0 <= slot["Minute"] <= 59
    assert "RunAtLoad" not in plist
    assert "StartInterval" not in plist


def test_agent_finds_homebrew_task_and_logs_interpreter_crashes() -> None:
    plist = _render_plist()
    path = str(_mapping(plist["EnvironmentVariables"])["PATH"]).split(":")
    assert "/opt/homebrew/bin" in path
    assert plist["StandardErrorPath"] == LOG


def test_plist_script_path_is_where_the_task_copies_the_script() -> None:
    copy = _mapping(_task("deploy the script")["ansible.builtin.copy"])
    dest = _environment().from_string(str(copy["dest"])).render(devbox_openbao_backup_dir=DIR)
    assert _strings(_render_plist()["ProgramArguments"])[1] == dest


def test_deployed_script_is_the_executable_repository_script() -> None:
    copy = _mapping(_task("deploy the script")["ansible.builtin.copy"])
    assert str(copy["src"]).endswith("/scripts/openbao-backup.py")
    assert str(copy["dest"]) == "{{ devbox_openbao_backup_dir }}/openbao-backup.py"
    assert copy["mode"] == "0755"
    assert SCRIPT.read_text(encoding="utf-8").startswith("#!/usr/bin/python3\n")


def test_paths_resolve_under_the_home_directory() -> None:
    assert _resolved_paths() == {
        "devbox_openbao_backup_config": CONFIG,
        "devbox_openbao_backup_dir": DIR,
        "devbox_openbao_backup_log": LOG,
        "devbox_openbao_backup_plist": f"{HOME}/Library/LaunchAgents/local.openbao-backup.plist",
        "devbox_openbao_backup_service": "gui/501/local.openbao-backup",
    }


def test_service_and_plist_label_name_the_same_agent() -> None:
    label = str(_render_plist()["Label"])
    assert _resolved_paths()["devbox_openbao_backup_service"].endswith(f"/{label}")
    assert _resolved_paths()["devbox_openbao_backup_plist"].endswith(f"/{label}.plist")


def test_plist_is_deployed_from_the_template_to_the_agent_path() -> None:
    template = _mapping(_task("deploy LaunchAgent plist")["ansible.builtin.template"])
    assert Path(str(template["src"]).replace("{{ role_path }}", str(ROLE))) == PLIST_TEMPLATE
    assert template["dest"] == "{{ devbox_openbao_backup_plist }}"
    assert template["mode"] == "0644"


@pytest.mark.parametrize(
    ("enabled", "config_exists", "expected"),
    [
        (True, True, True),
        (True, False, False),
        (False, True, False),
        (False, False, False),
        ("yes", True, True),
        ("no", True, False),
    ],
)
def test_agent_is_active_only_when_enabled_and_the_config_exists(
    *, enabled: bool | str, config_exists: bool, expected: bool
) -> None:
    assert _decide({SWITCH: enabled}, config_exists=config_exists) is expected


def test_missing_switch_means_inactive() -> None:
    assert _decide({}, config_exists=True) is False


def test_only_the_personal_profile_backs_up() -> None:
    assert _active("personal", config_exists=True) is True
    assert _active("work", config_exists=True) is False
    assert _active("personal", config_exists=False) is False


def test_install_block_and_teardown_follow_the_same_decision() -> None:
    install = _task("install and schedule")
    teardown = _task("tear down (profile off or no local config)")
    assert install["when"] == f"{ACTIVE} | bool"
    assert teardown["when"] == f"not ({ACTIVE} | bool)"


def test_teardown_boots_out_and_removes_the_plist_and_the_script_directory() -> None:
    teardown = _mappings(_task("tear down (profile off or no local config)")["block"])
    assert _names(teardown)[:2] == [
        "OpenBao backup — bootout LaunchAgent",
        "OpenBao backup — remove LaunchAgent plist and script",
    ]
    bootout, remove = teardown[0], teardown[1]
    command = _mapping(bootout["ansible.builtin.command"])
    assert _strings(command["argv"]) == [
        "/bin/launchctl",
        "bootout",
        "{{ devbox_openbao_backup_service }}",
    ]
    assert bootout["when"] == "devbox_openbao_backup_status.rc == 0"
    removal = _mapping(remove["ansible.builtin.file"])
    assert removal["state"] == "absent"
    assert _strings(remove["loop"]) == [
        "{{ devbox_openbao_backup_plist }}",
        "{{ devbox_openbao_backup_dir }}",
    ]


def test_teardown_keeps_the_log_and_the_local_config() -> None:
    removed = _strings(_task("remove LaunchAgent plist and script")["loop"])
    assert not any("log" in item or "config" in item for item in removed)


def test_install_block_deploys_validates_then_schedules_in_that_order() -> None:
    install = _mappings(_task("install and schedule")["block"])
    names = _names(install)
    order = [
        next(i for i, name in enumerate(names) if marker in name)
        for marker in (
            "deploy the script",
            "validate the config",
            "deploy LaunchAgent plist",
            "bootout LaunchAgent (plist changed)",
            "bootstrap LaunchAgent",
        )
    ]
    assert order == sorted(order)


def test_config_is_validated_by_the_interpreter_the_agent_uses() -> None:
    validate = _task("validate the config")
    argv = _strings(_mapping(validate["ansible.builtin.command"])["argv"])
    assert argv == [
        "/usr/bin/python3",
        "{{ devbox_openbao_backup_dir }}/openbao-backup.py",
        "--check-config",
        "--config",
        "{{ devbox_openbao_backup_config }}",
    ]
    assert validate["changed_when"] is False
    assert validate["when"] == "not ansible_check_mode"


def test_agent_is_bootstrapped_into_the_user_gui_domain_when_new_or_changed() -> None:
    bootstrap = _task("bootstrap LaunchAgent")
    argv = _strings(_mapping(bootstrap["ansible.builtin.command"])["argv"])
    assert argv == [
        "/bin/launchctl",
        "bootstrap",
        "gui/{{ ansible_facts['user_uid'] }}",
        "{{ devbox_openbao_backup_plist }}",
    ]
    conditions = _strings(bootstrap["when"])
    assert "not ansible_check_mode" in conditions
    assert (
        "devbox_openbao_backup_plist_result.changed or devbox_openbao_backup_status.rc != 0"
        in conditions
    )


def test_changed_plist_boots_the_loaded_agent_out_first_without_failing_the_run() -> None:
    bootout = _task("bootout LaunchAgent (plist changed)")
    conditions = _strings(bootout["when"])
    assert "devbox_openbao_backup_plist_result.changed" in conditions
    assert "devbox_openbao_backup_status.rc == 0" in conditions
    assert bootout["failed_when"] is False


def test_provisioning_never_starts_a_backup() -> None:
    for task in _all_tasks(_load(TASKS)):
        command = task.get("ansible.builtin.command")
        if command is not None:
            assert "kickstart" not in _strings(_mapping(command)["argv"]), task["name"]
        assert "ansible.builtin.shell" not in task, task["name"]


def test_status_probe_does_not_change_state_or_fail_the_run() -> None:
    probe = _task("check LaunchAgent bootstrap status")
    assert _strings(_mapping(probe["ansible.builtin.command"])["argv"])[:2] == [
        "/bin/launchctl",
        "print",
    ]
    assert probe["changed_when"] is False
    assert probe["failed_when"] is False
    assert probe["check_mode"] is False


def test_every_task_is_tagged_for_the_backup_and_launchagent_runs() -> None:
    tasks = _load(TASKS)
    assert tasks
    for task in tasks:
        assert {"openbao-backup", "launchagent"} <= set(_strings(task["tags"])), task["name"]


def test_wired_into_darwin_flow_outside_dev_mode() -> None:
    entry = next(
        t
        for t in _load(MAIN_DARWIN)
        if t.get("ansible.builtin.include_tasks") == "darwin/configure_openbao_backup.yml"
    )
    assert str(entry["when"]).startswith("not (dev_mode")


def test_fast_path_playbook_deploys_the_overlay_then_the_backup() -> None:
    (play,) = _load(PLAYBOOK)
    imports = [_mapping(task["ansible.builtin.import_role"]) for task in _mappings(play["tasks"])]
    assert {str(entry["name"]) for entry in imports} == {"devbox"}
    assert [entry["tasks_from"] for entry in imports] == [
        "install_configs.yml",
        "darwin/configure_openbao_backup.yml",
    ]


def test_fast_path_playbook_gathers_facts_for_the_user_id_and_home() -> None:
    (play,) = _load(PLAYBOOK)
    assert play["gather_facts"] is True
    assert play["connection"] == "local"
    for vars_file in _strings(play["vars_files"]):
        assert (PLAYBOOK.parent / vars_file).resolve().is_file()


def test_switch_is_off_by_default() -> None:
    assert _role_defaults()[SWITCH] is False


def test_only_the_personal_profile_switches_the_backup_on() -> None:
    assert _profile("personal")[SWITCH] is True
    for profile in sorted(PROFILES.glob("*.yml")):
        if profile.stem != "personal":
            assert _profile(profile.stem).get(SWITCH, False) is not True, profile.stem
    assert {**_role_defaults(), **_profile("work")}[SWITCH] is False
