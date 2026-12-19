"""Static contract of the yc-vpn provisioning: personal profile only.

yc-vpn needs the `yc` CLI (the `yandex-cloud-cli` cask), itself (a uv tool
installed from a git requirement) and `wg-quick` (the `wireguard-tools`
formula), and a run writes this Mac's tunnel config while the server exists.
The work profile and the base defaults install none of them and leave the
tunnel switch off.

The tunnel task file is checked without running it: `wg-quick` and `yc-vpn`
would be looked up on the real PATH ahead of any fake, and the tasks write
root-owned files. Its `when` conditions and `set_fact` templates are instead
evaluated in order with Jinja, with Ansible's short-circuit and skipped-result
semantics, against every combination of export result, tunnel state and
config on disk.
"""

from __future__ import annotations

import base64
import itertools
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
TASK_ORDER = [
    "read",
    "decide",
    "warn",
    "stat",
    "slurp",
    "compare",
    "down",
    "mkdir",
    "write",
    "up",
    "remove",
]
STALE_STATE_STDERR = "wg-quick: `yc-vpn' is not a WireGuard interface"
OLD_CONFIG_TEXT = CONFIG_TEXT.replace("203.0.113.7", "198.51.100.9")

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


def _b64decode(value: str) -> str:
    return base64.b64decode(value).decode("utf-8")


def _logic_env() -> Environment:
    env = Environment(
        undefined=StrictUndefined,
        keep_trailing_newline=True,
        autoescape=select_autoescape(default_for_string=False),
    )
    env.filters["bool"] = _to_bool
    env.filters["dirname"] = posixpath.dirname
    env.filters["b64decode"] = _b64decode
    env.tests["changed"] = _changed
    return env


def _conditions(task: Doc, key: str = "when") -> list[str]:
    conditions = task.get(key)
    if conditions is None:
        return []
    if isinstance(conditions, list):
        return [str(item) for item in conditions]
    return [str(conditions)]


def _all_hold(conditions: list[str], context: Doc) -> bool:
    env = _logic_env()
    return all(
        bool(env.compile_expression(condition, undefined_to_none=False)(**context))
        for condition in conditions
    )


def _holds(task: Doc, context: Doc) -> bool:
    return _all_hold(_conditions(task), context)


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
    if module == "ansible.builtin.set_fact":
        (fact,) = args
        return module, fact
    return module, ""


LABELS = {
    ("ansible.builtin.command", "yc-vpn export"): "read",
    ("ansible.builtin.set_fact", "devbox_yc_vpn_action"): "decide",
    ("ansible.builtin.command", "wg-quick down yc-vpn"): "down",
    ("ansible.builtin.command", "wg-quick up yc-vpn"): "up",
    ("ansible.builtin.debug", ""): "warn",
    ("ansible.builtin.stat", ""): "stat",
    ("ansible.builtin.slurp", ""): "slurp",
    ("ansible.builtin.set_fact", "devbox_yc_vpn_differs"): "compare",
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
    assert "register" not in write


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
    assert stat["register"] == "devbox_yc_vpn_up"


def test_slurp_reads_the_config_on_disk_as_root_and_never_fails_the_play() -> None:
    slurp = _labelled()["slurp"]
    assert list(slurp["ansible.builtin.slurp"]) == ["src"]
    assert _render(slurp["ansible.builtin.slurp"]["src"]) == "/etc/wireguard/yc-vpn.conf"
    assert slurp["become"] is True
    assert slurp["failed_when"] is False
    assert slurp["no_log"] is True
    assert slurp["register"] == "devbox_yc_vpn_current"


def test_decide_and_compare_are_unconditional_set_facts_that_register_nothing() -> None:
    labelled = _labelled()
    assert "when" not in labelled["decide"]
    assert "register" not in labelled["decide"]
    assert "register" not in labelled["compare"]
    assert labelled["compare"]["no_log"] is True


def test_the_tunnel_comes_down_before_the_config_is_replaced_or_removed() -> None:
    order = list(_labelled())
    position = order.index
    assert position("read") < position("decide") < position("stat") < position("down")
    assert position("slurp") < position("compare") < position("down")
    assert position("down") < position("mkdir") < position("write") < position("up")
    assert position("down") < position("remove")


def _used_attributes(task: Doc, variable: str) -> set[str]:
    reference = re.compile(
        re.escape(variable) + r"(?!\w)(?:\.(\w+)|\[\s*\\*['\"](\w+)\\*['\"]\s*\])?"
    )
    return {
        dotted or bracketed or "<whole result>"
        for dotted, bracketed in reference.findall(_own_text(task))
    }


def _own_text(task: Doc) -> str:
    return json.dumps(task)


def test_every_task_that_carries_the_config_text_hides_its_output() -> None:
    labelled = _labelled()
    for label in ("read", "slurp", "compare", "write"):
        assert labelled[label].get("no_log") is True, label
    carrying = {
        label
        for label, task in labelled.items()
        if label in {"read", "slurp"}
        or "stdout" in _own_text(task)
        or "devbox_yc_vpn_current" in _own_text(task)
        or "content" in task[_module(task)]
    }
    assert carrying == {"read", "slurp", "decide", "compare", "write"}
    assert {label for label in carrying if labelled[label].get("no_log") is not True} <= {"decide"}


def test_the_export_output_reaches_only_decide_compare_warn_and_write() -> None:
    labelled = _labelled()
    assert labelled["read"]["register"] == "devbox_yc_vpn_export"
    used = {
        label: _used_attributes(task, "devbox_yc_vpn_export")
        for label, task in labelled.items()
        if label != "read"
    }
    assert {label for label, attributes in used.items() if attributes} == {
        "decide",
        "warn",
        "compare",
        "write",
    }
    assert {label for label, attributes in used.items() if "stdout" in attributes} == {
        "decide",
        "compare",
        "write",
    }
    assert used["decide"] <= {"rc", "stdout"}
    assert used["warn"] <= {"rc", "stderr"}
    assert used["compare"] <= {"stdout"}
    assert used["write"] <= {"stdout"}


def test_the_config_write_uses_the_export_output_only_as_its_content() -> None:
    write = _labelled()["write"]
    args = write["ansible.builtin.copy"]
    outside_content = {**write, "ansible.builtin.copy": {**args, "content": ""}}
    assert "devbox_yc_vpn_export" not in _own_text(outside_content)
    assert "stdout" in args["content"]


def test_the_config_on_disk_reaches_only_the_comparison() -> None:
    for label, task in _labelled().items():
        if label == "slurp":
            continue
        expected = {"content"} if label == "compare" else set()
        assert _used_attributes(task, "devbox_yc_vpn_current") == expected, label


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


def _fact(label: str, extra: Doc) -> str:
    ((_, template),) = _labelled()[label]["ansible.builtin.set_fact"].items()
    return _render(template, extra).strip()


def _fact_value(rendered: str) -> str | bool:
    return {"True": True, "False": False}.get(rendered, rendered)


def _export(rc: int, stdout: str = CONFIG_TEXT, stderr: str = "") -> Doc:
    return {"rc": rc, "stdout": stdout, "stderr": stderr, "changed": False}


@pytest.mark.parametrize(
    ("export", "action"),
    [
        (_export(0), "write"),
        (_export(0, f"\n{CONFIG_TEXT}\n"), "write"),
        (_export(0, ""), "keep"),
        (_export(0, "\n"), "keep"),
        (_export(0, " \t\n  "), "keep"),
        (_export(3, "", "no server"), "remove"),
        (_export(3), "remove"),
        (_export(1, CONFIG_TEXT, "yc is not logged in"), "keep"),
        (_export(1, ""), "keep"),
        (_export(2, ""), "keep"),
        (_export(4), "keep"),
        (_export(127, ""), "keep"),
        (_export(255), "keep"),
        ({"rc": 2, "msg": "[Errno 2] No such file or directory: b'yc-vpn'"}, "keep"),
    ],
    ids=[
        "rc0-config-write",
        "rc0-padded-config-write",
        "rc0-empty-keep",
        "rc0-newline-keep",
        "rc0-blank-keep",
        "rc3-empty-remove",
        "rc3-config-remove",
        "rc1-config-keep",
        "rc1-empty-keep",
        "rc2-keep",
        "rc4-keep",
        "rc127-keep",
        "rc255-keep",
        "missing-executable-keep",
    ],
)
def test_the_decision_is_one_action_word_chosen_from_the_exit_code_and_a_non_empty_config(
    *, export: Doc, action: str
) -> None:
    assert _fact("decide", {"devbox_yc_vpn_export": export}) == action


def _slurped(text: str | None) -> Doc:
    if text is None:
        return {
            "changed": False,
            "failed": False,
            "msg": "file not found: /etc/wireguard/yc-vpn.conf",
        }
    content = base64.b64encode(text.encode("utf-8")).decode("ascii")
    return {"changed": False, "encoding": "base64", "content": content}


ON_DISK = {
    "same": CONFIG_TEXT + "\n",
    "different": OLD_CONFIG_TEXT + "\n",
    "missing": None,
}


@pytest.mark.parametrize(
    ("on_disk", "differs"),
    [
        (CONFIG_TEXT + "\n", False),
        (OLD_CONFIG_TEXT + "\n", True),
        (None, True),
        (CONFIG_TEXT, True),
        (CONFIG_TEXT + "\n\n", True),
        (CONFIG_TEXT + " \n", True),
        ("\n" + CONFIG_TEXT + "\n", True),
        (CONFIG_TEXT.replace("\n", "\r\n") + "\r\n", True),
        ("", True),
    ],
    ids=[
        "same",
        "different-endpoint",
        "missing",
        "no-trailing-newline",
        "extra-trailing-newline",
        "trailing-space",
        "leading-newline",
        "crlf",
        "empty-file",
    ],
)
def test_the_config_differs_unless_the_file_on_disk_is_the_export_and_one_newline(
    *, on_disk: str | None, differs: bool
) -> None:
    context = {
        "devbox_yc_vpn_export": _export(0),
        "devbox_yc_vpn_current": _slurped(on_disk),
    }
    assert _fact("compare", context) == str(differs)


@pytest.mark.parametrize(
    ("rc", "stderr", "failed"),
    [
        (0, "", False),
        (0, "wg-quick: warning: something", False),
        (1, STALE_STATE_STDERR, False),
        (1, "wg-quick: `utun4' is not a WireGuard interface", False),
        (1, "", True),
        (1, "wg-quick: `/etc/wireguard/yc-vpn.conf' does not exist", True),
        (1, "Permission denied", True),
        (255, "wg-quick: `yc-vpn' is not a WireGuard", True),
    ],
    ids=[
        "success",
        "success-with-warning",
        "stale-state-file",
        "stale-state-file-other-interface",
        "failure-no-stderr",
        "failure-no-config",
        "failure-permission",
        "failure-partial-phrase",
    ],
)
def test_down_fails_the_play_unless_wg_quick_says_the_interface_is_already_gone(
    *, rc: int, stderr: str, failed: bool
) -> None:
    down = _labelled()["down"]
    context = {"devbox_yc_vpn_down": {"rc": rc, "stdout": "", "stderr": stderr}}
    assert _all_hold(_conditions(down, "failed_when"), context) is failed


@pytest.mark.parametrize(
    ("rc", "stderr", "changed"),
    [(0, "", True), (1, STALE_STATE_STDERR, False)],
    ids=["brought-down", "was-already-down"],
)
def test_down_reports_a_change_only_when_wg_quick_took_the_tunnel_down(
    *, rc: int, stderr: str, changed: bool
) -> None:
    down = _labelled()["down"]
    context = {"devbox_yc_vpn_down": {"rc": rc, "stdout": "", "stderr": stderr}}
    assert _all_hold(_conditions(down, "changed_when"), context) is changed


def _skipped() -> Doc:
    return {"changed": False, "skipped": True}


def _simulate(rc: int, *, up: bool, disk: str, stdout: str = CONFIG_TEXT) -> list[str]:
    results = {
        "read": _export(rc, stdout),
        "stat": {"changed": False, "stat": {"exists": up}},
        "slurp": _slurped(ON_DISK[disk]),
    }
    context = _context()
    ran: list[str] = []
    for label, task in _labelled().items():
        if not _holds(task, context):
            result = _skipped()
        elif _module(task) == "ansible.builtin.set_fact":
            ran.append(label)
            ((fact, template),) = task["ansible.builtin.set_fact"].items()
            context[fact] = _fact_value(_render(template, context).strip())
            continue
        else:
            ran.append(label)
            result = results.get(label, {"changed": True})
        if "register" in task:
            context[task["register"]] = result
    return ran


@pytest.mark.parametrize("disk", ["same", "different", "missing"])
@pytest.mark.parametrize("up", [False, True], ids=["tunnel-down", "tunnel-up"])
@pytest.mark.parametrize("rc", [1, 2, 4, 127, 255])
def test_any_other_export_exit_only_warns_and_touches_nothing(
    *, rc: int, up: bool, disk: str
) -> None:
    assert _simulate(rc, up=up, disk=disk) == ["read", "decide", "warn"]


@pytest.mark.parametrize("disk", ["same", "different", "missing"])
@pytest.mark.parametrize("up", [False, True], ids=["tunnel-down", "tunnel-up"])
@pytest.mark.parametrize("stdout", ["", "\n", " \t\n  "], ids=["empty", "newline", "blank"])
def test_an_empty_config_with_exit_zero_behaves_as_keep(
    *, stdout: str, up: bool, disk: str
) -> None:
    assert _simulate(0, up=up, disk=disk, stdout=stdout) == ["read", "decide", "warn"]


@pytest.mark.parametrize("disk", ["same", "different", "missing"])
@pytest.mark.parametrize("stdout", ["", CONFIG_TEXT], ids=["empty", "config"])
@pytest.mark.parametrize(
    ("up", "expected"),
    [
        (False, ["read", "decide", "stat", "remove"]),
        (True, ["read", "decide", "stat", "down", "remove"]),
    ],
    ids=["tunnel-down", "tunnel-up"],
)
def test_no_server_takes_a_running_tunnel_down_then_removes_the_config(
    *, up: bool, expected: list[str], stdout: str, disk: str
) -> None:
    assert _simulate(3, up=up, disk=disk, stdout=stdout) == expected


@pytest.mark.parametrize(
    ("up", "disk", "expected"),
    [
        (False, "same", ["read", "decide", "stat", "slurp", "compare", "mkdir", "write"]),
        (False, "different", ["read", "decide", "stat", "slurp", "compare", "mkdir", "write"]),
        (False, "missing", ["read", "decide", "stat", "slurp", "compare", "mkdir", "write"]),
        (True, "same", ["read", "decide", "stat", "slurp", "compare", "mkdir", "write"]),
        (
            True,
            "different",
            ["read", "decide", "stat", "slurp", "compare", "down", "mkdir", "write", "up"],
        ),
        (
            True,
            "missing",
            ["read", "decide", "stat", "slurp", "compare", "down", "mkdir", "write", "up"],
        ),
    ],
    ids=[
        "down-same",
        "down-different",
        "down-missing",
        "up-same",
        "up-different",
        "up-missing",
    ],
)
def test_export_success_writes_the_config_and_restarts_only_a_running_tunnel_whose_config_changed(
    *, up: bool, disk: str, expected: list[str]
) -> None:
    assert _simulate(0, up=up, disk=disk) == expected


@pytest.mark.parametrize(
    ("rc", "stdout", "up", "disk"),
    list(
        itertools.product(
            [0, 3, 1, 2, 127],
            ["", CONFIG_TEXT],
            [False, True],
            ["same", "different", "missing"],
        )
    ),
)
def test_the_running_tunnel_is_always_down_before_its_config_is_replaced_or_removed(
    *, rc: int, stdout: str, up: bool, disk: str
) -> None:
    ran = _simulate(rc, up=up, disk=disk, stdout=stdout)
    assert ran == [label for label in TASK_ORDER if label in ran]
    writes = "write" in ran
    removes = "remove" in ran
    changes = writes and disk != "same"
    assert ("down" in ran) is (up and (removes or changes))
    assert ("up" in ran) is (up and changes)
    if writes and "down" in ran:
        assert ran.index("down") < ran.index("mkdir") < ran.index("write") < ran.index("up")
    if removes and "down" in ran:
        assert ran.index("down") < ran.index("remove")
    if not writes and not removes:
        assert ran == ["read", "decide", "warn"]
