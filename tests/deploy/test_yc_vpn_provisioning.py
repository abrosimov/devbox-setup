"""Static contract of the yc-vpn provisioning: personal profile only.

yc-vpn needs the `yc` CLI (the `yandex-cloud-cli` cask), itself (a uv tool
installed from a git requirement) and `wg-quick` (the `wireguard-tools`
formula), and a run writes this Mac's tunnel config while the server exists.
The work profile and the base defaults install none of them and leave the
tunnel switch off.

The tunnel task file is checked without running it: `wg-quick` and `yc-vpn`
would be looked up on the real PATH ahead of any fake, and the tasks write
root-owned files. Its `when` conditions are instead evaluated in order, with
Ansible's short-circuit and skipped-result semantics, against every
combination of export exit code, tunnel state and config change.
"""

from __future__ import annotations

import json
import posixpath
import re
from pathlib import Path

import pytest
import yaml
from jinja2 import Environment, StrictUndefined, select_autoescape

ROOT = Path(__file__).resolve().parents[2]
PROFILES = ROOT / "profiles"
PERSONAL = PROFILES / "personal.yml"
WORK = PROFILES / "work.yml"
ALL_PROFILES = sorted(PROFILES.glob("*.yml"))
OTHER_PROFILES = [path for path in ALL_PROFILES if path != PERSONAL]
CORE = ROOT / "roles/devbox/defaults/main/core.yml"
PACKAGES = ROOT / "roles/devbox/defaults/main/packages.yml"
TASKS_DIR = ROOT / "roles/devbox/tasks"
MAIN_DARWIN = TASKS_DIR / "main_darwin.yml"
TUNNEL_TASKS = TASKS_DIR / "darwin/configure_yc_vpn_tunnel.yml"

CASK = "yandex-cloud-cli"
FORMULA = "wireguard-tools"
TOOL = "mechane-yc-vpn"
SPEC = "git+https://github.com/abrosimov/mechane#subdirectory=yc-vpn"
WIREGUARD = 1451685025
SWITCH = "devbox_yc_vpn_tunnel_enabled"
APPSTORE_INCLUDE = "darwin/install_from_appstore.yml"
UV_INCLUDE = "darwin/install_from_uv.yml"
TUNNEL_INCLUDE = "darwin/configure_yc_vpn_tunnel.yml"
BREW_BLOCK = "Install necessary and secondary Homebrew packages (cleanup deferred)"

CONFIG_TEXT = (
    "[Interface]\n"
    "PrivateKey = aB3+/cD9eF0gH1iJ2kL3mN4oP5qR6sT7uV8wX9yZ0A=\n"
    "Address = 10.8.0.2/32\n"
    "\n"
    "[Peer]\n"
    "PublicKey = zY9+/xW8vU7tS6rQ5pO4nM3lK2jI1hG0fE9dC8bA7Z=\n"
    "AllowedIPs = 0.0.0.0/0\n"
    "Endpoint = 203.0.113.7:51820"
)
TASK_ORDER = ["read", "warn", "stat", "mkdir", "write", "down", "up", "remove"]

Doc = dict


def _load(path: Path) -> Doc:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def _task_list(path: Path) -> list[Doc]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, list)
    return loaded


def _tool_name(entry: str | Doc) -> str:
    return entry["name"] if isinstance(entry, dict) else entry


def _effective(profile: Path) -> Doc:
    return {**_load(CORE), **_load(profile)}


def test_personal_profile_installs_the_yc_cask() -> None:
    assert CASK in _load(PERSONAL)["devbox_extra_brew_casks"]


def test_personal_profile_installs_yc_vpn_from_the_mechane_git_requirement() -> None:
    tools = _load(PERSONAL)["devbox_extra_uv_tools"]
    (entry,) = [tool for tool in tools if _tool_name(tool) == TOOL]
    assert entry == {"name": TOOL, "spec": SPEC}


def test_personal_profile_installs_wireguard_tools_beside_its_other_formulae() -> None:
    brew = _load(PERSONAL)["devbox_extra_brew"]
    assert FORMULA in brew
    assert {"openbao", "openssh"} <= set(brew)


@pytest.mark.parametrize("profile", ALL_PROFILES, ids=lambda path: path.name)
def test_no_profile_installs_the_wireguard_app_from_the_app_store(profile: Path) -> None:
    assert WIREGUARD not in _load(profile).get("devbox_appstore_apps", [])
    assert str(WIREGUARD) not in profile.read_text(encoding="utf-8")


@pytest.mark.parametrize("profile", ALL_PROFILES, ids=lambda path: path.name)
def test_the_tunnel_switch_is_on_for_personal_and_off_for_every_other_profile(
    profile: Path,
) -> None:
    assert _effective(profile)[SWITCH] is (profile == PERSONAL)


def test_work_profile_installs_none_of_the_yc_vpn_pieces() -> None:
    work = _load(WORK)
    assert CASK not in work.get("devbox_extra_brew_casks", [])
    assert FORMULA not in work.get("devbox_extra_brew", [])
    assert TOOL not in [_tool_name(tool) for tool in work.get("devbox_extra_uv_tools", [])]
    assert SWITCH not in work


@pytest.mark.parametrize("profile", OTHER_PROFILES, ids=lambda path: path.name)
def test_no_profile_other_than_personal_mentions_yc_vpn(profile: Path) -> None:
    text = profile.read_text(encoding="utf-8")
    for needle in (CASK, FORMULA, TOOL, "mechane", "yc_vpn", "yc-vpn"):
        assert needle not in text, needle


def test_base_defaults_install_none_of_them() -> None:
    core = _load(CORE)
    packages = _load(PACKAGES)
    assert core["devbox_extra_brew_casks"] == []
    assert core["devbox_extra_uv_tools"] == []
    assert packages["devbox_appstore_apps"] == []
    assert TOOL not in [_tool_name(tool) for tool in packages["devbox_packages"]["uv_tools"]]
    formulae = [core["devbox_extra_brew"]] + [packages[key] for key in packages if "brew" in key]
    for names in formulae:
        assert FORMULA not in names
    for needle in (CASK, TOOL, str(WIREGUARD)):
        assert needle not in CORE.read_text(encoding="utf-8"), needle
        assert needle not in PACKAGES.read_text(encoding="utf-8"), needle


def test_base_defaults_leave_the_tunnel_off_with_this_macs_client_and_wg_quick_paths() -> None:
    core = _load(CORE)
    assert core[SWITCH] is False
    assert core["devbox_yc_vpn_client"] == 1
    assert core["devbox_yc_vpn_tunnel"] == {
        "config": "/etc/wireguard/yc-vpn.conf",
        "state_file": "/var/run/wireguard/yc-vpn.name",
    }


def _tasks() -> list[Doc]:
    return _task_list(MAIN_DARWIN)


def _include_file(task: Doc) -> str | None:
    include = task.get("ansible.builtin.include_tasks")
    return include["file"] if isinstance(include, dict) else include


def _include(file: str) -> Doc:
    includes = [task for task in _tasks() if _include_file(task) == file]
    assert len(includes) == 1
    return includes[0]


def _to_bool(value: str | int) -> bool:
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1", "on"}
    return value != 0


def _changed(value: object) -> bool:
    return isinstance(value, dict) and value.get("changed") is True


def _logic_env() -> Environment:
    env = Environment(
        undefined=StrictUndefined,
        keep_trailing_newline=True,
        autoescape=select_autoescape(default_for_string=False),
    )
    env.filters["bool"] = _to_bool
    env.filters["dirname"] = posixpath.dirname
    env.tests["changed"] = _changed
    return env


def _conditions(task: Doc) -> list[str]:
    when = task.get("when")
    if when is None:
        return []
    return [str(item) for item in when] if isinstance(when, list) else [str(when)]


def _holds(task: Doc, context: Doc) -> bool:
    env = _logic_env()
    return all(
        bool(env.compile_expression(condition, undefined_to_none=False)(**context))
        for condition in _conditions(task)
    )


def test_app_store_include_is_not_active_in_main_darwin() -> None:
    assert [task for task in _tasks() if _include_file(task) == APPSTORE_INCLUDE] == []


def test_tunnel_include_points_at_an_existing_task_file() -> None:
    assert (TASKS_DIR / TUNNEL_INCLUDE).is_file()


def test_tunnel_include_follows_the_uv_tools_that_install_yc_vpn() -> None:
    tasks = _tasks()
    assert tasks.index(_include(UV_INCLUDE)) < tasks.index(_include(TUNNEL_INCLUDE))


def test_tunnel_include_follows_the_homebrew_install_that_provides_wireguard_tools() -> None:
    names = [task["name"] for task in _tasks()]
    assert names.index(BREW_BLOCK) < names.index(_include(TUNNEL_INCLUDE)["name"])


def test_tunnel_include_carries_the_yc_vpn_tag_on_itself_and_on_its_tasks() -> None:
    task = _include(TUNNEL_INCLUDE)
    assert "yc-vpn" in task["tags"]
    assert "yc-vpn" in task["ansible.builtin.include_tasks"]["apply"]["tags"]


@pytest.mark.parametrize(
    ("variables", "runs"),
    [
        ({SWITCH: True}, True),
        ({SWITCH: True, "dev_mode": False}, True),
        ({SWITCH: True, "dev_mode": "false"}, True),
        ({SWITCH: True, "dev_mode": True}, False),
        ({SWITCH: True, "dev_mode": "true"}, False),
        ({SWITCH: False}, False),
        ({SWITCH: False, "dev_mode": False}, False),
        ({SWITCH: False, "dev_mode": True}, False),
        ({SWITCH: "false"}, False),
        ({SWITCH: "true"}, True),
    ],
    ids=[
        "on",
        "on-dev_mode-false",
        "on-dev_mode-string-false",
        "on-dev_mode-true",
        "on-dev_mode-string-true",
        "off",
        "off-dev_mode-false",
        "off-dev_mode-true",
        "off-string-false",
        "on-string-true",
    ],
)
def test_tunnel_include_runs_only_with_the_switch_on_outside_dev_mode(
    *, variables: Doc, runs: bool
) -> None:
    assert _holds(_include(TUNNEL_INCLUDE), variables) is runs


def _tunnel_tasks() -> list[Doc]:
    return _task_list(TUNNEL_TASKS)


def _module(task: Doc) -> str:
    return next(key for key in task if key.startswith("ansible.builtin."))


def _signature(task: Doc) -> tuple[str, str]:
    module = _module(task)
    args = task[module]
    if module == "ansible.builtin.command":
        argv = args["argv"]
        return module, " ".join(argv[:2] if argv[0] == "yc-vpn" else argv)
    if module == "ansible.builtin.file":
        return module, args["state"]
    return module, ""


LABELS = {
    ("ansible.builtin.command", "yc-vpn export"): "read",
    ("ansible.builtin.command", "wg-quick down yc-vpn"): "down",
    ("ansible.builtin.command", "wg-quick up yc-vpn"): "up",
    ("ansible.builtin.debug", ""): "warn",
    ("ansible.builtin.stat", ""): "stat",
    ("ansible.builtin.copy", ""): "write",
    ("ansible.builtin.file", "directory"): "mkdir",
    ("ansible.builtin.file", "absent"): "remove",
}


def _label(task: Doc) -> str:
    signature = _signature(task)
    assert signature in LABELS, f"unclassified tunnel task: {task['name']}"
    return LABELS[signature]


def _labelled() -> dict[str, Doc]:
    tasks = _tunnel_tasks()
    labels = [_label(task) for task in tasks]
    assert labels == TASK_ORDER
    return dict(zip(labels, tasks, strict=True))


def _context() -> Doc:
    core = _load(CORE)
    return {
        "devbox_yc_vpn_client": core["devbox_yc_vpn_client"],
        "devbox_yc_vpn_tunnel": core["devbox_yc_vpn_tunnel"],
        "ansible_facts": {"env": {"PATH": "/usr/bin:/bin"}},
    }


def _lookup(_plugin: str, name: str) -> str:
    return {"HOME": "/Users/tester"}[name]


def _render(template: str, extra: Doc | None = None) -> str:
    variables = {**_context(), "lookup": _lookup, **(extra or {})}
    return _logic_env().from_string(template).render(**variables)


def test_tunnel_file_holds_exactly_the_expected_tasks_in_order() -> None:
    assert list(_labelled()) == TASK_ORDER


def test_export_reads_this_macs_client_with_an_argv_and_never_fails_the_play() -> None:
    read = _labelled()["read"]
    assert read["ansible.builtin.command"] == {
        "argv": ["yc-vpn", "export", "{{ devbox_yc_vpn_client }}"]
    }
    assert read["failed_when"] is False
    assert read["changed_when"] is False
    assert read["no_log"] is True
    assert "when" not in read


def test_export_argv_renders_the_client_number_as_one_argument() -> None:
    argv = _labelled()["read"]["ansible.builtin.command"]["argv"]
    assert [_render(item) for item in argv] == ["yc-vpn", "export", "1"]
    assert _render(argv[-1], {"devbox_yc_vpn_client": 2}) == "2"


def test_export_runs_as_the_invoking_user_so_it_uses_that_users_yc_login() -> None:
    read = _labelled()["read"]
    assert not read.get("become")
    assert "become_user" not in read


def test_export_finds_yc_vpn_in_the_uv_bin_directory_and_yc_in_homebrew() -> None:
    path = _render(_labelled()["read"]["environment"]["PATH"])
    assert path == "/opt/homebrew/bin:/Users/tester/.local/bin:/usr/bin:/bin"


@pytest.mark.parametrize("label", ["down", "up"])
def test_wg_quick_is_found_in_homebrew_when_sudo_resets_the_path(label: str) -> None:
    task = _labelled()[label]
    assert task["become"] is True
    assert _render(task["environment"]["PATH"]).startswith("/opt/homebrew/bin:")


def test_write_task_installs_the_config_root_only_at_the_wg_quick_path() -> None:
    write = _labelled()["write"]
    args = write["ansible.builtin.copy"]
    assert args["dest"] == "{{ devbox_yc_vpn_tunnel.config }}"
    assert _render(args["dest"]) == "/etc/wireguard/yc-vpn.conf"
    assert (args["owner"], args["group"], args["mode"]) == ("root", "wheel", "0600")
    assert write["become"] is True
    assert write["no_log"] is True


def test_config_directory_is_root_only() -> None:
    mkdir = _labelled()["mkdir"]
    args = mkdir["ansible.builtin.file"]
    assert _render(args["path"]) == "/etc/wireguard"
    assert (args["owner"], args["group"], args["mode"]) == ("root", "wheel", "0700")
    assert mkdir["become"] is True


def test_write_content_is_the_export_output_with_one_trailing_newline() -> None:
    content = _labelled()["write"]["ansible.builtin.copy"]["content"]
    export = {"rc": 0, "stdout": CONFIG_TEXT, "stderr": ""}
    assert _render(content, {"devbox_yc_vpn_export": export}) == CONFIG_TEXT + "\n"


def test_remove_task_deletes_the_config_path_as_root() -> None:
    remove = _labelled()["remove"]
    assert remove["ansible.builtin.file"] == {
        "path": "{{ devbox_yc_vpn_tunnel.config }}",
        "state": "absent",
    }
    assert remove["become"] is True


def test_stat_task_looks_at_the_wg_quick_state_file() -> None:
    stat = _labelled()["stat"]
    assert _render(stat["ansible.builtin.stat"]["path"]) == "/var/run/wireguard/yc-vpn.name"


def _own_text(task: Doc) -> str:
    return json.dumps(task)


def test_every_task_that_handles_the_config_content_hides_its_output() -> None:
    handling = [
        task
        for task in _tunnel_tasks()
        if _label(task) == "read" or "stdout" in _own_text(task) or "content" in task[_module(task)]
    ]
    assert [_label(task) for task in handling] == ["read", "write"]
    assert all(task.get("no_log") is True for task in handling)


_REFERENCE = re.compile(r"devbox_yc_vpn_export(?:\.(\w+)|\[\s*['\"](\w+)['\"]\s*\])?")


def _used_attributes(task: Doc) -> set[str]:
    return {
        dotted or bracketed or "<whole result>"
        for dotted, bracketed in _REFERENCE.findall(_own_text(task))
    }


def test_the_export_output_reaches_no_task_but_the_config_write() -> None:
    assert _labelled()["read"]["register"] == "devbox_yc_vpn_export"
    for label, task in _labelled().items():
        if label == "read":
            continue
        allowed = {"rc", "stdout"} if label == "write" else {"rc", "stderr"}
        assert _used_attributes(task) <= allowed, label
    write = _labelled()["write"]
    args = write["ansible.builtin.copy"]
    outside_content = {**write, "ansible.builtin.copy": {**args, "content": ""}}
    assert "stdout" not in _own_text(outside_content)
    assert "stdout" in args["content"]


def test_the_warning_never_prints_the_export_stdout() -> None:
    warn = _labelled()["warn"]["ansible.builtin.debug"]
    export = {"rc": 1, "stdout": CONFIG_TEXT, "stderr": "yc is not logged in"}
    message = _render(warn["msg"], {"devbox_yc_vpn_export": export})
    assert "exited 1" in message
    assert "yc is not logged in" in message
    assert "PrivateKey" not in message


def test_the_warning_survives_a_missing_executable_that_leaves_no_stderr() -> None:
    warn = _labelled()["warn"]["ansible.builtin.debug"]
    export = {"rc": 2, "msg": "[Errno 2] No such file or directory: b'yc-vpn'"}
    assert "exited 2" in _render(warn["msg"], {"devbox_yc_vpn_export": export})


def _skipped() -> Doc:
    return {"changed": False, "skipped": True}


def _simulate(rc: int, *, up: bool, changed: bool) -> list[str]:
    results = {
        "read": {"rc": rc, "stdout": CONFIG_TEXT, "stderr": "", "changed": False},
        "stat": {"changed": False, "stat": {"exists": up}},
        "write": {"changed": changed},
    }
    context = _context()
    ran: list[str] = []
    for label, task in _labelled().items():
        if _holds(task, context):
            ran.append(label)
            result = results.get(label, {"changed": True})
        else:
            result = _skipped()
        if "register" in task:
            context[task["register"]] = result
    return ran


@pytest.mark.parametrize(
    ("up", "changed", "expected"),
    [
        (False, False, ["read", "stat", "mkdir", "write"]),
        (False, True, ["read", "stat", "mkdir", "write"]),
        (True, False, ["read", "stat", "mkdir", "write"]),
        (True, True, ["read", "stat", "mkdir", "write", "down", "up"]),
    ],
    ids=["down-same", "down-changed", "up-same", "up-changed"],
)
def test_export_success_writes_the_config_and_restarts_only_a_running_tunnel_that_changed(
    *, up: bool, changed: bool, expected: list[str]
) -> None:
    assert _simulate(0, up=up, changed=changed) == expected


@pytest.mark.parametrize(
    ("up", "expected"),
    [
        (False, ["read", "stat", "remove"]),
        (True, ["read", "stat", "down", "remove"]),
    ],
    ids=["tunnel-down", "tunnel-up"],
)
def test_no_server_takes_a_running_tunnel_down_then_removes_the_config(
    *, up: bool, expected: list[str]
) -> None:
    assert _simulate(3, up=up, changed=False) == expected


@pytest.mark.parametrize("up", [False, True], ids=["tunnel-down", "tunnel-up"])
@pytest.mark.parametrize("rc", [1, 2, 4, 127, 255])
def test_any_other_export_exit_only_warns_and_touches_nothing(*, rc: int, up: bool) -> None:
    assert _simulate(rc, up=up, changed=True) == ["read", "warn"]
