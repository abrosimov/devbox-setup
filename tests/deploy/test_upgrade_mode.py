"""Static contract of upgrade mode: a provisioning run upgrades by default.

`devbox_upgrade_mode` defaults to true so `make personal` / `make work` keep
managed software current; `-e devbox_upgrade_mode=false` still gives an
install-only run. Casks upgrade through a dedicated `state: latest` task
because `brew upgrade` rejects the `--adopt` the install tasks pass.
"""

from __future__ import annotations

import ast
import json
import os
import re
import shlex
import subprocess
import sys
import warnings
from pathlib import Path
from typing import TYPE_CHECKING

import yaml
from jinja2 import Environment, StrictUndefined, select_autoescape

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "roles/devbox/defaults/main/core.yml"
PROFILES = ROOT / "profiles"
TASKS_DIR = ROOT / "roles/devbox/tasks/darwin"
MAKEFILE = ROOT / "Makefile"
SWITCH = "devbox_upgrade_mode"
CASK = "community.general.homebrew_cask"
CASK_FILES = ("install_from_brew_primary.yml", "install_from_brew_secondary.yml")

Doc = dict


def _tasks(name: str) -> list[Doc]:
    loaded = yaml.safe_load((TASKS_DIR / name).read_text(encoding="utf-8"))
    assert isinstance(loaded, list)
    return loaded


def _all_task_files() -> Iterator[Path]:
    yield from sorted(TASKS_DIR.glob("*.yml"))


def _when(task: Doc) -> str:
    when = task.get("when", "")
    return " ".join(when) if isinstance(when, list) else str(when)


def _options(task: Doc) -> list[str]:
    options = task[CASK].get("install_options", [])
    return [options] if isinstance(options, str) else list(options)


def test_upgrade_mode_defaults_to_true() -> None:
    core = yaml.safe_load(CORE.read_text(encoding="utf-8"))
    assert core[SWITCH] is True


def test_no_task_falls_back_to_install_only() -> None:
    for path in _all_task_files():
        text = path.read_text(encoding="utf-8")
        assert f"{SWITCH} | default(false)" not in text, path.name


def test_upgrade_targets_are_gone() -> None:
    text = MAKEFILE.read_text(encoding="utf-8")
    assert re.search(r"^upgrade-(work|personal):", text, re.MULTILINE) is None
    assert "upgrade-work" not in text
    assert "upgrade-personal" not in text


def test_every_installed_cask_list_has_an_upgrade_task() -> None:
    for name in CASK_FILES:
        casks = [task for task in _tasks(name) if CASK in task and task[CASK]["state"] != "absent"]
        installs = {task[CASK]["name"] for task in casks if task[CASK]["state"] == "present"}
        upgrades = {task[CASK]["name"] for task in casks if task[CASK]["state"] == "latest"}
        assert installs == upgrades, name


def test_cask_upgrades_are_gated_not_greedy_and_never_adopt() -> None:
    for name in CASK_FILES:
        for task in _tasks(name):
            if CASK not in task or task[CASK]["state"] != "latest":
                continue
            assert SWITCH in _when(task), task["name"]
            assert not task[CASK].get("greedy", False), task["name"]
            assert "adopt" not in _options(task), task["name"]
            assert task.get("no_log") is True, task["name"]


def test_cask_installs_let_a_failure_fail_the_run() -> None:
    # The module stops at the first failing cask with brew's whole stderr as
    # `msg`, so a tolerated phrase in it silently skips every later cask.
    installs = [
        (name, task)
        for name in CASK_FILES
        for task in _tasks(name)
        if CASK in task and task[CASK]["state"] == "present"
    ]
    assert installs
    for name, task in installs:
        assert "failed_when" not in task, (name, task["name"])


AGY_STAT_TASK = "Check for an agy binary the antigravity-cli cask does not own"
AGY_REMOVE_TASK = "Remove the foreign agy binary (the antigravity-cli cask owns that path)"
CASK_INSTALL_TASK = "Install Homebrew casks"


def test_foreign_agy_removal_spares_the_casks_own_symlink() -> None:
    stat = _command_task(AGY_STAT_TASK)
    remove = _command_task(AGY_REMOVE_TASK)
    assert remove["ansible.builtin.file"]["state"] == "absent"
    assert remove["ansible.builtin.file"]["path"] == stat["ansible.builtin.stat"]["path"]
    assert f"not {stat['register']}.stat.islnk" in _when(remove)


def test_foreign_agy_is_removed_before_the_cask_install() -> None:
    names = [task["name"] for task in _tasks("install_from_brew_secondary.yml")]
    order = [AGY_STAT_TASK, AGY_REMOVE_TASK, CASK_INSTALL_TASK]
    assert [name for name in names if name in order] == order


def test_no_binaries_survives_the_upgrade() -> None:
    upgrades = [
        task
        for task in _tasks("install_from_brew_secondary.yml")
        if CASK in task and task[CASK]["state"] == "latest" and "no_binaries" in task[CASK]["name"]
    ]
    assert len(upgrades) == 1
    assert _options(upgrades[0]) == ["no-binaries"]


def test_uv_tools_are_installed_in_both_modes() -> None:
    install = next(task for task in _tasks("install_from_uv.yml") if "uv tool install" in str(task))
    assert SWITCH not in _when(install)
    upgrade = next(task for task in _tasks("install_from_uv.yml") if "uv tool upgrade" in str(task))
    assert SWITCH in _when(upgrade)


UV_FILE = "install_from_uv.yml"
UV_DIR_TASK = "Locate uv-managed Python installations"
UV_ANSIBLE_MINOR_TASK = "Identify the uv-managed Python minor version running Ansible"
UV_LIST_TASK = "List installed uv-managed Python versions"
UV_SELECT_TASK = "Select uv-managed Python minor versions to upgrade"
UV_FOREIGN_TASK = "Find uv-managed Python files not owned by the user"
UV_REFUSE_TASK = "Refuse to upgrade uv-managed Python with files the user cannot delete"
UPGRADE_MINORS = "devbox_uv_python_upgrade_minors"
UV_PYTHON_UPGRADE_TASK = "Upgrade uv-managed Python to the latest patch releases"
UV_HEALTH_TASK = "Check Python tool environments run on uv-managed Python"
UV_INSTALL_TASK = "Install Python tools via uv"
UV_TOOL_UPGRADE_TASK = "Upgrade Python tools via uv"


def _uv_task(name: str) -> Doc:
    tasks = [task for task in _tasks(UV_FILE) if task["name"] == name]
    assert len(tasks) == 1, name
    return tasks[0]


def _uv_install_command() -> Doc:
    return _uv_task(UV_INSTALL_TASK)["ansible.builtin.command"]


def test_uv_tool_install_takes_over_a_launcher_owned_by_another_installer() -> None:
    cmd = _uv_install_command()["cmd"]
    assert cmd.startswith("uv tool install ")
    assert "--force" in cmd.split()
    assert cmd.endswith("{{ item.item.spec }}")


def test_uv_tool_install_runs_only_for_an_unhealthy_environment() -> None:
    install = _uv_task(UV_INSTALL_TASK)
    health = _uv_task(UV_HEALTH_TASK)
    assert install["loop"] == "{{ " + health["register"] + ".results }}"
    assert _when(install).replace(" ", "") == "item.rc!=0"
    assert "creates" not in install["ansible.builtin.command"]
    assert "removes" not in install["ansible.builtin.command"]
    assert "/.local/bin/" not in str(install)


def test_uv_tool_health_check_runs_the_tools_own_interpreter() -> None:
    health = _uv_task(UV_HEALTH_TASK)
    argv = health["ansible.builtin.command"]["argv"]
    assert health["loop"] == "{{ devbox_uv_tool_entries }}"
    assert argv[0].endswith("/.local/share/uv/tools/{{ item.name }}/bin/python")
    assert "/.local/bin/" not in argv[0]


def test_uv_tool_health_check_compares_against_the_uv_python_dir() -> None:
    argv = _uv_task(UV_HEALTH_TASK)["ansible.builtin.command"]["argv"]
    dir_task = _uv_task(UV_DIR_TASK)
    assert dir_task["ansible.builtin.command"]["cmd"] == "uv python dir"
    assert dir_task["changed_when"] is False
    assert "sys.base_prefix" in " ".join(argv)
    assert any(dir_task["register"] in arg for arg in argv[1:])


def test_uv_tool_health_check_never_fails_or_reports_change() -> None:
    health = _uv_task(UV_HEALTH_TASK)
    assert health["failed_when"] is False
    assert health["changed_when"] is False
    assert health["register"]


def test_uv_tools_run_on_uv_managed_python_only() -> None:
    for name in (UV_INSTALL_TASK, UV_TOOL_UPGRADE_TASK):
        assert _uv_task(name)["environment"]["UV_PYTHON_PREFERENCE"] == "only-managed", name


def test_uv_python_patch_upgrade_follows_the_switch_and_reports_from_output() -> None:
    upgrade = _uv_task(UV_PYTHON_UPGRADE_TASK)
    assert SWITCH in _when(upgrade)
    assert upgrade["changed_when"] is not True
    assert upgrade["register"] in upgrade["changed_when"]


def _regex_replace(value: object, pattern: str, replacement: str) -> str:
    return re.sub(pattern, replacement, f"{value}")


def _template_env() -> Environment:
    env = Environment(
        undefined=StrictUndefined, autoescape=select_autoescape(default_for_string=False)
    )
    env.filters["from_json"] = json.loads
    env.filters["regex_replace"] = _regex_replace
    return env


def _render(template: str, **variables: object) -> str:
    with warnings.catch_warnings():
        # Jinja decodes the `\g<1>` of regex_replace with unicode-escape and warns about `\g`.
        warnings.simplefilter("ignore", DeprecationWarning)
        return _template_env().from_string(template).render(**variables)


def _uv_python_list(*versions: tuple[str, str]) -> str:
    return json.dumps([{"implementation": impl, "version": version} for impl, version in versions])


def _selected_minors(installed: str, ansible_minor: str) -> list[str]:
    template = _uv_task(UV_SELECT_TASK)["ansible.builtin.set_fact"][UPGRADE_MINORS]
    rendered = _render(
        template,
        devbox_uv_python_installed={"stdout": installed},
        devbox_uv_ansible_minor={"stdout": ansible_minor},
    )
    selected = ast.literal_eval(rendered)
    assert isinstance(selected, list)
    return selected


def test_uv_python_upgrade_names_the_selected_minors_and_nothing_else() -> None:
    upgrade = _uv_task(UV_PYTHON_UPGRADE_TASK)["ansible.builtin.command"]
    assert "cmd" not in upgrade
    for minors in ([], ["3.12"], ["3.11", "3.12"]):
        rendered = _render(upgrade["argv"], **{UPGRADE_MINORS: minors})
        assert ast.literal_eval(rendered) == ["uv", "python", "upgrade", *minors]


def test_uv_python_upgrade_is_skipped_when_no_minor_is_selected() -> None:
    when = _when(_uv_task(UV_PYTHON_UPGRADE_TASK)).replace(" ", "")
    assert f"{UPGRADE_MINORS}|length>0" in when


def test_selection_leaves_out_the_minor_that_runs_ansible() -> None:
    installed = _uv_python_list(
        ("cpython", "3.13.2"), ("cpython", "3.12.9"), ("cpython", "3.11.11")
    )
    assert _selected_minors(installed, "3.13") == ["3.11", "3.12"]


def test_selection_ignores_whitespace_around_the_ansible_minor() -> None:
    installed = _uv_python_list(("cpython", "3.13.2"), ("cpython", "3.12.9"))
    assert _selected_minors(installed, "3.13\n") == ["3.12"]


def test_selection_is_everything_when_ansible_runs_on_a_python_uv_does_not_manage() -> None:
    installed = _uv_python_list(("cpython", "3.13.2"), ("cpython", "3.12.9"))
    assert _selected_minors(installed, "") == ["3.12", "3.13"]


def test_selection_names_each_minor_once_whatever_the_patch_releases() -> None:
    installed = _uv_python_list(
        ("cpython", "3.12.9"), ("cpython", "3.12.4"), ("cpython", "3.12.10"), ("cpython", "3.9.6")
    )
    assert _selected_minors(installed, "3.13") == ["3.12", "3.9"]


def test_selection_compares_whole_minors_not_prefixes() -> None:
    installed = _uv_python_list(("cpython", "3.1.0"), ("cpython", "3.13.2"), ("cpython", "3.12.9"))
    assert _selected_minors(installed, "3.13") == ["3.1", "3.12"]


def test_selection_leaves_out_other_implementations() -> None:
    installed = _uv_python_list(("pypy", "3.10.14"), ("cpython", "3.12.9"))
    assert _selected_minors(installed, "3.13") == ["3.12"]


def test_selection_is_empty_when_ansible_python_is_the_only_one() -> None:
    assert _selected_minors(_uv_python_list(("cpython", "3.13.2")), "3.13") == []
    assert _selected_minors("[]", "") == []


def test_ansible_minor_probe_names_the_minor_only_for_a_python_inside_the_uv_dir() -> None:
    argv = _uv_task(UV_ANSIBLE_MINOR_TASK)["ansible.builtin.command"]["argv"]
    assert argv[0] == "{{ ansible_playbook_python }}"
    assert argv[1] == "-c"
    base = Path(os.path.realpath(sys.base_prefix))
    expected = f"{sys.version_info.major}.{sys.version_info.minor}"

    def probe(uv_dir: str) -> str:
        completed = subprocess.run(
            [sys.executable, "-c", argv[2], uv_dir],
            capture_output=True,
            text=True,
            check=True,
            timeout=60,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        return completed.stdout.strip()

    assert probe(str(base.parent)) == expected
    assert probe(str(base)) == ""
    assert probe(str(base / "elsewhere")) == ""
    assert probe(str(base)[:-1]) == ""


def test_ansible_minor_probe_receives_the_uv_python_dir() -> None:
    argv = _uv_task(UV_ANSIBLE_MINOR_TASK)["ansible.builtin.command"]["argv"]
    dir_register = _uv_task(UV_DIR_TASK)["register"]
    assert dir_register in argv[3]


def test_ansible_minor_probe_never_reports_change() -> None:
    probe = _uv_task(UV_ANSIBLE_MINOR_TASK)
    assert probe["changed_when"] is False
    assert probe["register"] == "devbox_uv_ansible_minor"


def test_uv_python_pre_upgrade_tasks_follow_the_switch() -> None:
    for name in (
        UV_ANSIBLE_MINOR_TASK,
        UV_LIST_TASK,
        UV_SELECT_TASK,
        UV_FOREIGN_TASK,
        UV_REFUSE_TASK,
        UV_PYTHON_UPGRADE_TASK,
    ):
        assert SWITCH in _when(_uv_task(name)), name


def test_uv_python_lists_only_installed_managed_installations() -> None:
    cmd = _uv_task(UV_LIST_TASK)["ansible.builtin.command"]["cmd"].split()
    assert cmd[:3] == ["uv", "python", "list"]
    assert {"--only-installed", "--managed-python"} <= set(cmd)
    assert cmd[cmd.index("--output-format") + 1] == "json"


def test_uv_python_ownership_check_looks_for_files_of_other_users_under_the_uv_dir() -> None:
    check = _uv_task(UV_FOREIGN_TASK)
    argv = check["ansible.builtin.command"]["argv"]
    assert argv[0] == "find"
    assert _uv_task(UV_DIR_TASK)["register"] in argv[1]
    assert argv[2:5] == ["!", "-uid", "{{ ansible_facts['user_uid'] }}"]
    assert argv[-1] == "-print"
    assert check["changed_when"] is False
    assert UPGRADE_MINORS in _when(check)


def test_uv_python_refusal_stops_the_run_only_when_foreign_files_exist() -> None:
    refusal = _uv_task(UV_REFUSE_TASK)
    assert "ansible.builtin.fail" in refusal
    when = _when(refusal).replace(" ", "")
    foreign = _uv_task(UV_FOREIGN_TASK)["register"]
    assert f"{foreign}.stdout|trim|length>0" in when
    assert f"{UPGRADE_MINORS}|length>0" in when


def test_uv_python_refusal_names_the_count_at_most_five_paths_and_the_fix() -> None:
    message = _uv_task(UV_REFUSE_TASK)["ansible.builtin.fail"]["msg"]
    uv_dir = "/Users/u/.local/share/uv/python"
    lines = [f"{uv_dir}/cpython-3.12.9/lib/f{index}.pyc" for index in range(8)]

    rendered = _render(
        message,
        devbox_uv_python_foreign={"stdout_lines": lines},
        devbox_uv_python_dir={"stdout": uv_dir + "\n"},
    )

    assert rendered.startswith(f"8 path(s) under {uv_dir} ")
    assert [line in rendered for line in lines] == [True] * 5 + [False] * 3
    assert f'sudo chown -R "$(id -un)" "{uv_dir}"' in rendered
    assert not rendered.endswith("\n")


UV_ENTRIES_TASK = "List the Python tools to install"
UV_ENTRIES_FACT = "devbox_uv_tool_entries"
YC_VPN_SPEC = "git+https://github.com/abrosimov/mechane#subdirectory=yc-vpn"
YC_VPN = {"name": "mechane-yc-vpn", "spec": YC_VPN_SPEC}
RUFF = {"name": "ruff", "spec": "ruff"}


def _uv_tool_entries(base: list[str | Doc], extra: list[str | Doc]) -> list[Doc]:
    template = _uv_task(UV_ENTRIES_TASK)["ansible.builtin.set_fact"][UV_ENTRIES_FACT]
    rendered = _render(template, devbox_packages={"uv_tools": base}, devbox_extra_uv_tools=extra)
    entries = ast.literal_eval(rendered)
    assert isinstance(entries, list)
    return entries


def test_uv_tool_entries_task_defines_the_fact_the_loops_read() -> None:
    fact = _uv_task(UV_ENTRIES_TASK)["ansible.builtin.set_fact"]
    assert list(fact) == [UV_ENTRIES_FACT]
    for name in (UV_HEALTH_TASK, UV_TOOL_UPGRADE_TASK):
        assert _uv_task(name)["loop"] == "{{ " + UV_ENTRIES_FACT + " }}", name


def test_uv_tool_entries_turn_a_bare_name_into_name_and_spec() -> None:
    assert _uv_tool_entries(["ruff"], []) == [RUFF]


def test_uv_tool_entries_keep_the_name_and_the_spec_of_a_mapping_apart() -> None:
    assert _uv_tool_entries(["ruff"], [YC_VPN]) == [RUFF, YC_VPN]


def test_uv_tool_entries_with_an_empty_extra_list_are_the_base_tools_only() -> None:
    assert _uv_tool_entries(["ruff", "ansible-lint"], []) == [
        RUFF,
        {"name": "ansible-lint", "spec": "ansible-lint"},
    ]


def test_uv_tool_entries_list_the_base_tools_first_then_the_extra_ones_in_order() -> None:
    other = {"name": "other", "spec": "git+https://example.invalid/other"}
    entries = _uv_tool_entries(["ruff", YC_VPN], ["plain", other])
    assert [entry["name"] for entry in entries] == ["ruff", "mechane-yc-vpn", "plain", "other"]
    assert entries[1] == YC_VPN
    assert entries[2] == {"name": "plain", "spec": "plain"}
    assert entries[3] == other


def test_uv_tool_entries_are_empty_when_no_tool_is_listed() -> None:
    assert _uv_tool_entries([], []) == []


def test_uv_tool_entries_of_the_real_lists_add_yc_vpn_on_personal_only() -> None:
    packages = yaml.safe_load(PACKAGES.read_text(encoding="utf-8"))["devbox_packages"]
    core = yaml.safe_load(CORE.read_text(encoding="utf-8"))
    base = [{"name": tool, "spec": tool} for tool in packages["uv_tools"]]
    personal = yaml.safe_load((PROFILES / "personal.yml").read_text(encoding="utf-8"))
    work = yaml.safe_load((PROFILES / "work.yml").read_text(encoding="utf-8"))
    on_personal = _uv_tool_entries(packages["uv_tools"], personal["devbox_extra_uv_tools"])
    on_work = _uv_tool_entries(
        packages["uv_tools"], work.get("devbox_extra_uv_tools", core["devbox_extra_uv_tools"])
    )
    assert on_personal == [*base, YC_VPN]
    assert on_work == base


def test_uv_tool_install_command_is_one_argument_per_word_with_the_spec_last() -> None:
    cmd = _uv_install_command()["cmd"]
    for entry in (YC_VPN, RUFF):
        rendered = _render(cmd, item={"item": entry, "rc": 1})
        assert shlex.split(rendered) == ["uv", "tool", "install", "--force", entry["spec"]]
    assert YC_VPN["name"] not in _render(cmd, item={"item": YC_VPN, "rc": 1})


def test_uv_tool_install_is_labelled_by_the_name_not_the_spec() -> None:
    label = _uv_task(UV_INSTALL_TASK)["loop_control"]["label"]
    assert _render(label, item={"item": YC_VPN, "rc": 1}) == "mechane-yc-vpn"


def test_uv_tool_health_check_looks_for_the_tool_directory_by_name_not_by_spec() -> None:
    health = _uv_task(UV_HEALTH_TASK)
    uv_dir = {_uv_task(UV_DIR_TASK)["register"]: {"stdout": "/uv/python\n"}}
    argv = [
        _render(arg, lookup=_lookup, item=YC_VPN, **uv_dir)
        for arg in health["ansible.builtin.command"]["argv"]
    ]
    assert argv[0] == f"{HOME}/.local/share/uv/tools/mechane-yc-vpn/bin/python"
    assert argv[3] == "/uv/python/"
    assert not [arg for arg in argv if YC_VPN_SPEC in arg]
    assert _render(health["loop_control"]["label"], item=YC_VPN) == "mechane-yc-vpn"


def test_uv_tool_upgrade_names_the_tool_not_the_spec() -> None:
    upgrade = _uv_task(UV_TOOL_UPGRADE_TASK)
    cmd = _render(upgrade["ansible.builtin.command"]["cmd"], item=YC_VPN)
    assert shlex.split(cmd) == ["uv", "tool", "upgrade", "mechane-yc-vpn"]
    assert _render(upgrade["loop_control"]["label"], item=YC_VPN) == "mechane-yc-vpn"


def test_uv_tasks_run_in_dependency_order() -> None:
    names = [task["name"] for task in _tasks(UV_FILE)]
    order = [
        UV_DIR_TASK,
        UV_ANSIBLE_MINOR_TASK,
        UV_LIST_TASK,
        UV_SELECT_TASK,
        UV_FOREIGN_TASK,
        UV_REFUSE_TASK,
        UV_PYTHON_UPGRADE_TASK,
        UV_ENTRIES_TASK,
        UV_HEALTH_TASK,
        UV_INSTALL_TASK,
        UV_TOOL_UPGRADE_TASK,
    ]
    assert [name for name in names if name in order] == order


PACKAGES = ROOT / "roles/devbox/defaults/main/packages.yml"
ANSIBLE_HEALTH_TASK = "Check the Ansible uv tool environment runs on uv-managed Python"
ANSIBLE_INSTALL_TASK = "Install Ansible as a uv tool"
PIPX_REMOVE_TASK = "Remove the pipx Ansible environment the uv tool replaced"
ANSIBLE_TASKS = (ANSIBLE_HEALTH_TASK, ANSIBLE_INSTALL_TASK, PIPX_REMOVE_TASK)
HOME = "/Users/u"
UV_TOOL_UPGRADE = re.compile(r"uv\W+tool\W+upgrade")


def _lookup(plugin: str, key: str) -> str:
    assert (plugin, key) == ("ansible.builtin.env", "HOME")
    return HOME


def _holds(task: Doc, variables: Doc) -> bool:
    when = task["when"]
    conditions = when if isinstance(when, list) else [when]
    return all(
        _render("{{ " + condition + " }}", lookup=_lookup, **variables) == "True"
        for condition in conditions
    )


def test_ansible_uv_tool_tasks_exist_once_and_follow_the_tool_upgrade_in_order() -> None:
    for name in ANSIBLE_TASKS:
        _uv_task(name)
    names = [task["name"] for task in _tasks(UV_FILE)]
    order = [UV_TOOL_UPGRADE_TASK, *ANSIBLE_TASKS]
    assert [name for name in names if name in order] == order


def test_ansible_uv_tool_install_argv_and_managed_python_preference() -> None:
    install = _uv_task(ANSIBLE_INSTALL_TASK)
    assert install["ansible.builtin.command"]["argv"] == [
        "uv",
        "tool",
        "install",
        "--force",
        "--with-executables-from",
        "ansible-core",
        "ansible",
    ]
    assert install["environment"]["UV_PYTHON_PREFERENCE"] == "only-managed"


def test_ansible_uv_tool_install_runs_exactly_when_the_health_check_fails() -> None:
    install = _uv_task(ANSIBLE_INSTALL_TASK)
    register = _uv_task(ANSIBLE_HEALTH_TASK)["register"]
    assert register in _when(install)
    for rc in (1, 2, 127):
        assert _holds(install, {register: {"rc": rc}}), rc
    assert not _holds(install, {register: {"rc": 0}})
    assert _holds(install, {register: {}})


def test_ansible_uv_tool_health_check_inspects_the_tools_own_interpreter() -> None:
    health = _uv_task(ANSIBLE_HEALTH_TASK)
    argv = health["ansible.builtin.command"]["argv"]
    assert argv[0].endswith("/.local/share/uv/tools/ansible/bin/python")
    assert _uv_task(UV_DIR_TASK)["register"] in argv[3]
    assert health["failed_when"] is False
    assert health["changed_when"] is False


def test_ansible_is_never_upgraded_by_the_playbook() -> None:
    upgraders = [
        task["name"]
        for task in _tasks(UV_FILE)
        if UV_TOOL_UPGRADE.search(str({key: value for key, value in task.items() if key != "name"}))
    ]
    assert upgraders == [UV_TOOL_UPGRADE_TASK]
    assert _uv_task(UV_TOOL_UPGRADE_TASK)["loop"] == "{{ devbox_uv_tool_entries }}"
    packages = yaml.safe_load(PACKAGES.read_text(encoding="utf-8"))
    core = yaml.safe_load(CORE.read_text(encoding="utf-8"))
    lists = {
        "base": packages["devbox_packages"]["uv_tools"],
        "core extra": core["devbox_extra_uv_tools"],
    }
    for profile in sorted(PROFILES.glob("*.yml")):
        extra = yaml.safe_load(profile.read_text(encoding="utf-8")).get("devbox_extra_uv_tools", [])
        lists[f"profile {profile.name}"] = extra
    for label, entries in lists.items():
        rendered = _uv_tool_entries(entries, [])
        assert "ansible" not in [entry["name"] for entry in rendered], label
        assert "ansible" not in [entry["spec"] for entry in rendered], label


def test_pipx_ansible_environment_is_removed_by_path_with_state_absent() -> None:
    remove = _uv_task(PIPX_REMOVE_TASK)["ansible.builtin.file"]
    assert remove["state"] == "absent"
    assert remove["path"].endswith("/.local/pipx/venvs/ansible")


def test_pipx_ansible_environment_is_removed_only_once_the_uv_tool_runs_and_pipx_does_not() -> None:
    remove = _uv_task(PIPX_REMOVE_TASK)
    register = _uv_task(ANSIBLE_HEALTH_TASK)["register"]
    assert register in _when(remove)
    assert "ansible_playbook_python" in _when(remove)
    uv_python = f"{HOME}/.local/share/uv/tools/ansible/bin/python"
    pipx = f"{HOME}/.local/pipx/venvs/ansible"

    def holds(health: Doc, python: str) -> bool:
        return _holds(remove, {register: health, "ansible_playbook_python": python})

    assert holds({"rc": 0}, uv_python)
    assert not holds({"rc": 0}, f"{pipx}/bin/python")
    assert not holds({"rc": 1}, uv_python)
    assert not holds({}, uv_python)
    assert holds({"rc": 0}, f"{pipx}-lint/bin/python")
    assert holds({"rc": 0}, f"{pipx}2/bin/python")


def _command_task(name: str) -> Doc:
    tasks = [task for task in _tasks("install_from_brew_secondary.yml") if task["name"] == name]
    assert len(tasks) == 1, name
    return tasks[0]


FORMULA = "community.general.homebrew"
FORMULA_LIST_TASKS = ("Install Homebrew apps", "Install Homebrew apps kept at latest")


def _formula_upgrade_all_tasks() -> list[Doc]:
    return [
        task
        for task in _tasks("install_from_brew_secondary.yml")
        if FORMULA in task and task[FORMULA].get("upgrade_all")
    ]


def test_one_task_upgrades_every_formula_and_only_formulae() -> None:
    (task,) = _formula_upgrade_all_tasks()
    module = task[FORMULA]
    assert module["upgrade_all"] is True
    assert module["upgrade_options"] == ["formula"]
    assert "name" not in module
    assert "state" not in module


def test_full_formula_upgrade_follows_the_switch() -> None:
    (task,) = _formula_upgrade_all_tasks()
    assert SWITCH in _when(task)


def test_full_formula_upgrade_runs_after_both_formula_list_tasks() -> None:
    (upgrade,) = _formula_upgrade_all_tasks()
    names = [task["name"] for task in _tasks("install_from_brew_secondary.yml")]
    for listed in FORMULA_LIST_TASKS:
        assert names.count(listed) == 1, listed
        assert names.index(listed) < names.index(upgrade["name"]), listed


TOOLCHAIN_UPGRADES = {
    # task name -> (path it must already exist at, text in changed_when)
    "Update Rust toolchains": (".cargo/bin/rustc", "(updated|installed) - "),
    "Update opam package repositories": (".opam/default", "synchronised from"),
    "Upgrade OCaml packages": (".opam/default", "The following actions "),
    "Upgrade SWI-Prolog LSP server": (".local/share/swi-prolog/pack/lsp_server", "upgraded"),
}


def test_toolchain_upgrades_are_gated_and_need_an_existing_install() -> None:
    for name, (path, _) in TOOLCHAIN_UPGRADES.items():
        task = _command_task(name)
        command = task["ansible.builtin.command"]
        assert SWITCH in _when(task), name
        assert command["removes"].endswith("/" + path), name
        assert "creates" not in command, name


def test_toolchain_upgrades_report_change_from_output() -> None:
    for name, (_, needle) in TOOLCHAIN_UPGRADES.items():
        task = _command_task(name)
        assert task["changed_when"] is not True, name
        assert needle in task["changed_when"], name
        assert task["register"] in task["changed_when"], name


def test_toolchain_upgrades_run_after_their_first_install() -> None:
    names = [task["name"] for task in _tasks("install_from_brew_secondary.yml")]
    order = [
        ("Init Rust toolchain", "Update Rust toolchains"),
        ("Install necessary OCaml packages", "Update opam package repositories"),
        ("Update opam package repositories", "Upgrade OCaml packages"),
        ("Install SWI-Prolog LSP server", "Upgrade SWI-Prolog LSP server"),
    ]
    for first, then in order:
        assert names.index(first) < names.index(then), (first, then)


def test_rustup_never_self_updates() -> None:
    argv = _command_task("Update Rust toolchains")["ansible.builtin.command"]["argv"]
    assert argv == ["rustup", "update", "--no-self-update"]


def test_opam_commands_answer_their_own_prompts() -> None:
    # A Homebrew upgrade of opam makes the next opam command ask to upgrade the
    # ~/.opam layout; unanswered, a non-interactive run says "n" and exits 10.
    for name in ("Update opam package repositories", "Upgrade OCaml packages"):
        argv = _command_task(name)["ansible.builtin.command"]["argv"]
        assert {"-y", "--yes"} & set(argv), name


def test_first_installs_are_unchanged() -> None:
    for name in ("Init Rust toolchain", "Install necessary OCaml packages"):
        task = _command_task(name)
        assert "creates" in task["ansible.builtin.command"], name
        assert "when" not in task, name


def test_app_store_follows_the_switch() -> None:
    (task,) = _tasks("install_from_appstore.yml")
    assert SWITCH in task["community.general.mas"]["state"]
