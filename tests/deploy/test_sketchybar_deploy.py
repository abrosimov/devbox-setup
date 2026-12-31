"""Deployment contract of the SketchyBar status bar and the bottom bar.

Artefacts that have to agree: the Lua rc templates (declare each bar and its items), the
renderers in Hammerspoon (set those items by name), the Rift config (reserves room at the
top and bottom of each display and names the workspaces), the LaunchAgent of the bottom
bar, configure_sketchybar.yml and its include, and the two NSGlobalDomain keys that hide
the macOS menu bar. Each rc is rendered the way Ansible's template module does and executed
against a fake binary that records its arguments; the items' mouse scripts are run under
`sh` against fake `rift-cli`, `date` and bar binaries. Nothing here starts a service.
"""

from __future__ import annotations

import copy
import itertools
import json
import os
import plistlib
import re
import shlex
import subprocess
import sys
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final, cast

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template
from jinja2 import Environment, StrictUndefined, Undefined, select_autoescape

if TYPE_CHECKING:
    from collections.abc import Callable

type RunLua = Callable[..., object]
type Doc = dict[str, object]
type Commands = list[tuple[str, list[str]]]

REPO_ROOT = Path(__file__).resolve().parents[2]
ROLE = REPO_ROOT / "roles/devbox"
DEFAULTS_DIR = ROLE / "defaults/main"
PROFILES_DIR = REPO_ROOT / "profiles"
RC_TEMPLATE = ROLE / "templates/darwin/.config/sketchybar/sketchybarrc.j2"
RIFT_TEMPLATE = ROLE / "templates/darwin/.config/rift/config.toml.j2"
TASKS_FILE = ROLE / "tasks/darwin/configure_sketchybar.yml"
MAIN_DARWIN = ROLE / "tasks/main_darwin.yml"
MAIN_TASKS = ROLE / "tasks/main.yml"
HAMMERSPOON = ROLE / "files/.hammerspoon"
RENDER_LUA = ROLE / "files/.hammerspoon/modules/bar_render.lua"
BOTTOM_LUA = ROLE / "files/.hammerspoon/modules/bar_bottom.lua"
BAR_LUA = ROLE / "files/.hammerspoon/modules/bar.lua"
BOTTOM_TEMPLATE = ROLE / "templates/darwin/.config/bottom_bar/sketchybarrc.j2"
PLIST_TEMPLATE = ROLE / "templates/darwin/Library/LaunchAgents/local.bottom-bar.plist.j2"

PROFILE_NAMES: Final = ("personal", "work")
INCLUDE_PATH: Final = "darwin/configure_sketchybar.yml"
WM_INCLUDE_PATH: Final = "darwin/configure_window_manager.yml"
WORKSPACES: Final = [f"ws.{n}" for n in range(1, 10)]
SESSION_ITEMS: Final = ["clock", "input", "network"]
GAP: Final = "gap.right"
LOAD_ITEMS: Final = ["headphones", "battery", "disk", "ram", "cpu"]
STATUS_GAP: Final = "gap.status"
STATUS_ITEMS: Final = ["inbox", "edge"]
GAPS: Final = {GAP, STATUS_GAP}
GROUPS: Final = ["workspaces", "session", "load", "status"]
RIGHT_ITEMS: Final = [*SESSION_ITEMS, GAP, *LOAD_ITEMS, STATUS_GAP, *STATUS_ITEMS]
RIGHT_ITEMS_WITHOUT_EDGE: Final = [item for item in RIGHT_ITEMS if item != "edge"]
ITEMS: Final = [*WORKSPACES, *RIGHT_ITEMS]
ICON_ITEMS_WITHOUT_EDGE: Final = (
    "network",
    "headphones",
    "battery",
    "disk",
    "ram",
    "cpu",
    "inbox",
)
ICON_ITEMS: Final = (*ICON_ITEMS_WITHOUT_EDGE, "edge")
WORKSPACE_EVENTS: Final = ["mouse.entered", "mouse.exited", "mouse.scrolled"]
WINDOW_SLOTS: Final = 12
WINDOWS: Final = [f"win.{n}" for n in range(1, WINDOW_SLOTS + 1)]
PRIVACY_ITEMS: Final = ["privacy.camera", "privacy.mic"]
BOTTOM_RIGHT_ITEMS: Final = ["pub", *PRIVACY_ITEMS]
BOTTOM_ITEMS: Final = [*WINDOWS, *BOTTOM_RIGHT_ITEMS]
GROUP_BG: Final = "0xff2a2a37"
GROUP_BORDER: Final = "0xff363646"
ACCENT: Final = "0xff7e9cd8"
TRANSPARENT: Final = "0x00000000"
RELOGIN_HINT: Final = "Re-login hint (only when a login-cached setting changed)"
FLAGS: Final = {"--bar", "--default", "--add", "--set", "--subscribe"}
SERVICE: Final = "community.general.homebrew_services"
TEMPLATE: Final = "ansible.builtin.template"
DIRECTORY: Final = "ansible.builtin.file"
COMMAND: Final = "ansible.builtin.command"
COPY: Final = "ansible.builtin.copy"
HOME: Final = "/Users/tester"
USER_UID: Final = 501
AGENT_LABEL: Final = "local.bottom-bar"

FAKE_SKETCHYBAR: Final = """#!/bin/sh
printf '%s\\0' "$@" > "$SKETCHYBAR_RECORD_DIR/call.$$"
exit "${FAKE_SKETCHYBAR_RC:-0}"
"""


def _mapping(path: Path) -> Doc:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def _task_list(path: Path) -> list[Doc]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, list)
    return loaded


def _role_defaults() -> Doc:
    merged: Doc = {}
    for path in sorted(DEFAULTS_DIR.glob("*.yml")):
        merged.update(_mapping(path))
    return merged


def _profile_vars(profile: str) -> Doc:
    return {**_role_defaults(), **_mapping(PROFILES_DIR / f"{profile}.yml")}


def _render(template: Path, profile: str, **overrides: object) -> str:
    env = Environment(
        undefined=StrictUndefined,
        trim_blocks=True,
        keep_trailing_newline=True,
        autoescape=select_autoescape(default_for_string=False),
    )
    return env.from_string(template.read_text(encoding="utf-8")).render(
        **{**_profile_vars(profile), **overrides}
    )


def _edge_packages(profile: str, **edge: object) -> Doc:
    packages = copy.deepcopy(cast("Doc", _profile_vars(profile)["devbox_packages"]))
    packages["otelbox_edge"] = {**cast("Doc", packages["otelbox_edge"]), **edge}
    return packages


def _rift_workspace_names(profile: str) -> list[str]:
    facts = {"env": {"HOME": "/Users/tester"}}
    config = tomllib.loads(_render(RIFT_TEMPLATE, profile, ansible_facts=facts))
    names = config["virtual_workspaces"]["workspace_names"]
    assert isinstance(names, list)
    return [str(name) for name in names]


def _to_bool(value: object) -> bool:
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1", "on"}
    return bool(value)


def _changed(result: Doc) -> bool:
    return bool(result.get("changed"))


def _logic_env() -> Environment:
    env = Environment(
        undefined=StrictUndefined, autoescape=select_autoescape(default_for_string=False)
    )
    filters = cast("dict[str, Callable[..., object]]", env.filters)
    tests = cast("dict[str, Callable[..., object]]", env.tests)
    filters["bool"] = _to_bool
    tests["changed"] = _changed
    return env


def _conditions(task: Doc) -> list[str]:
    when = task.get("when")
    if when is None:
        return []
    if isinstance(when, list):
        return [str(item) for item in when]
    return [str(when)]


def _holds(task: Doc, **context: object) -> bool:
    env = _logic_env()
    return all(bool(env.compile_expression(c)(**context)) for c in _conditions(task))


def _module_of(task: Doc) -> str:
    return next(key for key in task if key.startswith(("ansible.", "community.")))


def _flatten(tasks: list[Doc], when: list[str], tags: list[str]) -> list[Doc]:
    flat: list[Doc] = []
    for task in tasks:
        own_when = [*when, *_conditions(task)]
        own_tags = [*tags, *cast("list[str]", task.get("tags", []))]
        if "block" in task:
            flat.extend(_flatten(cast("list[Doc]", task["block"]), own_when, own_tags))
        else:
            flat.append({**task, "when": own_when, "tags": own_tags})
    return flat


def _all_tasks() -> list[Doc]:
    return _flatten(_task_list(TASKS_FILE), [], [])


def _top_tasks() -> list[Doc]:
    return [task for task in _all_tasks() if str(task["name"]).startswith("SketchyBar")]


def _bottom_tasks() -> list[Doc]:
    return [task for task in _all_tasks() if str(task["name"]).startswith("Bottom bar")]


def _bottom(fragment: str, *, nth: int = 0) -> Doc:
    matches = [task for task in _bottom_tasks() if fragment in str(task["name"])]
    assert len(matches) > nth, fragment
    return matches[nth]


def _bottom_args(fragment: str, *, nth: int = 0) -> Doc:
    task = _bottom(fragment, nth=nth)
    args = task[_module_of(task)]
    assert isinstance(args, dict)
    return args


def _is_settings_task(task: Doc) -> bool:
    return "Hammerspoon bar settings" in str(task["name"])


def _by_module(module: str) -> Doc:
    matches = [task for task in _top_tasks() if module in task and not _is_settings_task(task)]
    assert len(matches) == 1, module
    return matches[0]


def _settings_args(module: str) -> dict[str, str]:
    (task,) = [task for task in _top_tasks() if module in task and _is_settings_task(task)]
    args = task[module]
    assert isinstance(args, dict)
    return {str(key): str(value) for key, value in args.items()}


def _args_of(module: str) -> Doc:
    args = _by_module(module)[module]
    assert isinstance(args, dict)
    return args


@dataclass(frozen=True)
class RcRun:
    calls: list[list[str]]
    returncode: int
    stderr: str


def _run_rc(
    lua: str,
    workdir: Path,
    text: str,
    *,
    sketchybar_rc: int = 0,
    sketchybar_installed: bool = True,
    binary: str = "sketchybar",
) -> RcRun:
    bin_dir = workdir / "bin"
    record_dir = workdir / "calls"
    bin_dir.mkdir(parents=True)
    record_dir.mkdir()
    if sketchybar_installed:
        fake = bin_dir / binary
        fake.write_text(FAKE_SKETCHYBAR, encoding="utf-8")
        fake.chmod(0o755)
    rc = workdir / "sketchybarrc"
    rc.write_text(text, encoding="utf-8")
    env = {
        "PATH": str(bin_dir),
        "SKETCHYBAR_RECORD_DIR": str(record_dir),
        "FAKE_SKETCHYBAR_RC": str(sketchybar_rc),
    }
    done = subprocess.run(
        [lua, str(rc)], env=env, capture_output=True, text=True, check=False, timeout=30
    )
    calls = [
        path.read_bytes().decode("utf-8").split("\0")[:-1] for path in sorted(record_dir.iterdir())
    ]
    return RcRun(calls, done.returncode, done.stderr)


def _rendered_run(lua: str, workdir: Path, profile: str, **overrides: object) -> RcRun:
    return _run_rc(lua, workdir, _render(RC_TEMPLATE, profile, **overrides))


def _bottom_run(lua: str, workdir: Path, profile: str, **overrides: object) -> RcRun:
    text = _render(BOTTOM_TEMPLATE, profile, **overrides)
    return _run_rc(lua, workdir, text, binary="bottom_bar")


def _commands(run: RcRun) -> Commands:
    assert run.returncode == 0, run.stderr
    assert len(run.calls) == 1
    commands: Commands = []
    for arg in run.calls[0]:
        if arg in FLAGS:
            commands.append((arg, []))
        else:
            assert commands, f"argument {arg!r} before any flag"
            commands[-1][1].append(arg)
    return commands


def _properties(words: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for word in words:
        key, separator, value = word.partition("=")
        assert separator == "=", word
        result[key] = value
    return result


def _declared(commands: Commands) -> list[tuple[str, str]]:
    return [
        (words[1], words[2]) for flag, words in commands if flag == "--add" and words[0] == "item"
    ]


def _set_properties(commands: Commands) -> dict[str, dict[str, str]]:
    return {words[0]: _properties(words[1:]) for flag, words in commands if flag == "--set"}


def _flag_properties(commands: Commands, flag: str) -> dict[str, str]:
    return _properties(next(words for name, words in commands if name == flag))


def _brackets(commands: Commands) -> dict[str, list[str]]:
    return {
        words[1]: words[2:] for flag, words in commands if flag == "--add" and words[0] == "bracket"
    }


def _subscriptions(commands: Commands) -> list[tuple[str, list[str]]]:
    return [(words[0], words[1:]) for flag, words in commands if flag == "--subscribe"]


class TestRcTemplate:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_it_is_a_lua_script_run_by_the_homebrew_interpreter(self, profile: str) -> None:
        assert _render(RC_TEMPLATE, profile).startswith("#!/usr/bin/env lua\n")

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_it_declares_every_item_in_one_sketchybar_call(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))

        assert [name for name, _ in _declared(commands)] == ITEMS

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_workspaces_sit_left_and_the_readings_right(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        positions = dict(_declared(_commands(_rendered_run(lua, tmp_path, profile))))

        assert positions == {
            **dict.fromkeys(WORKSPACES, "left"),
            **dict.fromkeys(RIGHT_ITEMS, "right"),
        }

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_front_app_item_is_gone_because_the_bottom_bar_lists_the_windows(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        run = _rendered_run(lua, tmp_path, profile)
        commands = _commands(run)

        assert "front_app" not in [name for name, _ in _declared(commands)]
        assert "front_app" not in _set_properties(commands)
        assert not [arg for arg in run.calls[0] if "front_app" in arg]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_right_side_is_added_rightmost_first(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))

        right = [name for name, position in _declared(commands) if position == "right"]

        assert right == RIGHT_ITEMS

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_item_is_added_once_before_it_is_set(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        added: set[str] = set()
        for flag, words in _commands(_rendered_run(lua, tmp_path, profile)):
            if flag == "--add":
                assert words[1] not in added
                added.add(words[1])
            if flag == "--set":
                assert words[0] in added, words[0]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_bar_is_on_top_of_every_display_at_the_configured_height(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        bar = _flag_properties(_commands(_rendered_run(lua, tmp_path, profile)), "--bar")

        assert bar["position"] == "top"
        assert bar["display"] == "all"
        assert bar["sticky"] == "on"
        assert bar["height"] == str(_profile_vars(profile)["devbox_sketchybar_height"])
        assert bar["padding_left"] == "6"
        assert bar["padding_right"] == str(_profile_vars(profile)["devbox_sketchybar_right_inset"])

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_items_default_to_the_configured_font_without_icons(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        default = _flag_properties(_commands(_rendered_run(lua, tmp_path, profile)), "--default")

        assert default["label.font"] == _profile_vars(profile)["devbox_sketchybar_font"]
        assert default["icon.drawing"] == "off"

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_workspaces_start_hidden_labelled_with_their_number_and_inset_from_the_bar(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, profile)))
        height = int(cast("int", _profile_vars(profile)["devbox_sketchybar_height"]))

        for number in range(1, 10):
            properties = settings[f"ws.{number}"]
            assert properties["drawing"] == "off"
            assert properties["label"] == str(number)
            assert int(properties["background.height"]) < height

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_a_workspace_pill_sits_inside_its_group_pill_which_sits_inside_the_bar(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, profile)))
        height = int(cast("int", _profile_vars(profile)["devbox_sketchybar_height"]))

        workspace = int(settings["ws.1"]["background.height"])
        group = int(settings["workspaces"]["background.height"])

        assert workspace < group < height

    def test_the_height_font_and_inset_variables_reach_the_bar_the_pills_and_the_default_font(
        self, lua: str, tmp_path: Path
    ) -> None:
        font = "Kirill's $HOME Mono:Bold:13.0"

        commands = _commands(
            _rendered_run(
                lua,
                tmp_path,
                "personal",
                devbox_sketchybar_height=40,
                devbox_sketchybar_font=font,
                devbox_sketchybar_right_inset=57,
            )
        )
        settings = _set_properties(commands)

        assert _flag_properties(commands, "--bar")["padding_right"] == "57"
        assert _flag_properties(commands, "--bar")["height"] == "40"
        assert settings["ws.1"]["background.height"] == "28"
        assert {settings[g]["background.height"] for g in GROUPS} == {"34"}
        assert _flag_properties(commands, "--default")["label.font"] == font
        assert settings["cpu"]["icon.font"] == font

    def test_a_taller_bar_gives_taller_workspace_pills(self, lua: str, tmp_path: Path) -> None:
        pills = [
            int(
                _set_properties(
                    _commands(
                        _rendered_run(
                            lua, tmp_path / str(height), "personal", devbox_sketchybar_height=height
                        )
                    )
                )["ws.1"]["background.height"]
            )
            for height in (24, 48)
        ]

        assert pills[0] < pills[1]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_no_item_polls_or_updates_itself_because_hammerspoon_pushes_every_value(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        run = _rendered_run(lua, tmp_path, profile)
        commands = _commands(run)

        assert not [arg for arg in run.calls[0] if re.match(r"(?:\w+\.)?update_freq=", arg)]
        assert not [arg for arg in run.calls[0] if re.match(r"(?:\w+\.)?updates=", arg)]
        for _, events in _subscriptions(commands):
            assert not [event for event in events if not event.startswith("mouse.")]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_only_mouse_actions_have_scripts_the_workspaces_most_of_them(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))

        scripted = {
            (item, key)
            for item, props in _set_properties(commands).items()
            for key in props
            if "script" in key or "update_freq" in key
        }

        assert scripted == {
            *((workspace, "click_script") for workspace in WORKSPACES),
            *((workspace, "script") for workspace in WORKSPACES),
            ("cpu", "click_script"),
            ("ram", "click_script"),
            ("clock", "click_script"),
            ("inbox", "click_script"),
        }
        assert not [key for key in _flag_properties(commands, "--default") if "script" in key]
        assert not [key for key in _flag_properties(commands, "--bar") if "script" in key]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_only_the_workspaces_subscribe_and_only_to_the_mouse_events_they_handle(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))

        assert _subscriptions(commands) == [(ws, WORKSPACE_EVENTS) for ws in WORKSPACES]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_an_item_is_added_before_it_is_subscribed_to_mouse_events(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        added: set[str] = set()
        for flag, words in _commands(_rendered_run(lua, tmp_path, profile)):
            if flag == "--add":
                added.add(words[1])
            if flag == "--subscribe":
                assert words[0] in added, words[0]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_it_exits_zero_when_sketchybar_succeeds(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        run = _rendered_run(lua, tmp_path, profile)

        assert run.returncode == 0, run.stderr

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    @pytest.mark.parametrize("sketchybar_rc", [1, 2, 127])
    def test_it_exits_non_zero_when_sketchybar_fails(
        self, lua: str, tmp_path: Path, profile: str, sketchybar_rc: int
    ) -> None:
        run = _run_rc(lua, tmp_path, _render(RC_TEMPLATE, profile), sketchybar_rc=sketchybar_rc)

        assert len(run.calls) == 1
        assert run.returncode != 0

    def test_it_exits_non_zero_when_sketchybar_is_not_installed(
        self, lua: str, tmp_path: Path
    ) -> None:
        run = _run_rc(lua, tmp_path, _render(RC_TEMPLATE, "personal"), sketchybar_installed=False)

        assert run.calls == []
        assert run.returncode != 0


def _run_click_script(script: str, home: Path, record: Path) -> list[str]:
    bin_dir = home / ".local/bin"
    bin_dir.mkdir(parents=True)
    fake = bin_dir / "rift-cli"
    fake.write_text('#!/bin/sh\nprintf \'%s\\n\' "$@" > "$RIFT_RECORD"\n', encoding="utf-8")
    fake.chmod(0o755)
    subprocess.run(
        ["/bin/sh", "-c", script],
        env={"HOME": str(home), "RIFT_RECORD": str(record), "PATH": "/usr/bin:/bin"},
        check=True,
        timeout=30,
    )
    return record.read_text(encoding="utf-8").splitlines()


class TestWorkspaceClick:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_each_workspace_item_switches_to_the_zero_based_index_of_its_number(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, profile)))

        assert {name: settings[name]["click_script"] for name in WORKSPACES} == {
            f"ws.{number}": f'"$HOME/.local/bin/rift-cli" execute workspace switch {number - 1}'
            for number in range(1, 10)
        }

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_only_the_workspaces_the_readings_and_the_inbox_have_a_click_script(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, profile)))

        assert [name for name, props in settings.items() if "click_script" in props] == [
            *WORKSPACES,
            "clock",
            "ram",
            "cpu",
            "inbox",
        ]

    @pytest.mark.parametrize("number", [1, 5, 9])
    def test_the_click_script_runs_rift_cli_from_home_with_the_workspace_index(
        self, lua: str, tmp_path: Path, number: int
    ) -> None:
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path / "rc", "personal")))
        home = tmp_path / "home with spaces"

        recorded = _run_click_script(
            settings[f"ws.{number}"]["click_script"], home, tmp_path / "recorded"
        )

        assert recorded == ["execute", "workspace", "switch", str(number - 1)]


class TestEdgeItem:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_edge_item_is_the_leftmost_of_the_status_group_right_after_inbox(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        declared = _declared(_commands(_rendered_run(lua, tmp_path, profile)))

        right = [name for name, position in declared if position == "right"]

        assert right[right.index("inbox") + 1 :] == ["edge"]
        assert dict(declared)["edge"] == "right"

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_readings_edge_and_inbox_items_alone_draw_an_icon_in_the_configured_font(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        font = str(_profile_vars(profile)["devbox_sketchybar_font"])

        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, profile)))

        for item in ICON_ITEMS:
            assert settings[item]["icon.drawing"] == "on", item
            assert settings[item]["icon.font"] == font, item
            assert settings[item]["icon.padding_right"] == "4", item
            assert settings[item]["padding_left"] == "6", item
            assert settings[item]["padding_right"] == "6", item
        assert {
            name for name, props in settings.items() if any(k.startswith("icon.") for k in props)
        } == set(ICON_ITEMS)

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_edge_item_is_declared_when_the_edge_is_enabled(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        packages = _edge_packages(profile, enabled=True)

        commands = _commands(_rendered_run(lua, tmp_path, profile, devbox_packages=packages))

        assert "edge" in [name for name, _ in _declared(commands)]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_a_machine_without_the_edge_gets_no_edge_item(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        packages = _edge_packages(profile, enabled=False)

        commands = _commands(_rendered_run(lua, tmp_path, profile, devbox_packages=packages))

        declared = _declared(commands)
        assert "edge" not in [name for name, _ in declared]
        assert [name for name, position in declared if position == "right"] == (
            RIGHT_ITEMS_WITHOUT_EDGE
        )
        assert "edge" not in _set_properties(commands)

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_a_machine_without_the_edge_still_declares_every_other_item_with_its_icons(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        packages = _edge_packages(profile, enabled=False)
        font = str(_profile_vars(profile)["devbox_sketchybar_font"])

        commands = _commands(_rendered_run(lua, tmp_path, profile, devbox_packages=packages))

        assert [name for name, _ in _declared(commands)] == [
            *WORKSPACES,
            *RIGHT_ITEMS_WITHOUT_EDGE,
        ]
        settings = _set_properties(commands)
        assert {
            (item, key)
            for item, props in settings.items()
            for key in props
            if key.startswith("icon.")
        } == {
            (item, key)
            for item in ICON_ITEMS_WITHOUT_EDGE
            for key in ("icon.drawing", "icon.font", "icon.padding_right")
        }
        for item in ICON_ITEMS_WITHOUT_EDGE:
            assert settings[item]["icon.drawing"] == "on", item
            assert settings[item]["icon.font"] == font, item

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_a_missing_enabled_flag_counts_as_enabled(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        packages = _edge_packages(profile)
        edge = cast("Doc", packages["otelbox_edge"])
        del edge["enabled"]

        commands = _commands(_rendered_run(lua, tmp_path, profile, devbox_packages=packages))

        assert "edge" in [name for name, _ in _declared(commands)]


class TestInboxItem:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_inbox_item_is_declared_on_every_machine_even_without_the_edge(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        packages = _edge_packages(profile, enabled=False)

        commands = _commands(_rendered_run(lua, tmp_path, profile, devbox_packages=packages))

        assert dict(_declared(commands))["inbox"] == "right"

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_inbox_item_is_the_rightmost_of_the_status_group(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))

        right = [name for name, position in _declared(commands) if position == "right"]

        assert right[right.index(STATUS_GAP) + 1] == "inbox"

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_inbox_item_is_always_drawn(self, lua: str, tmp_path: Path, profile: str) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))

        settings = _set_properties(commands)["inbox"]

        assert settings.get("drawing", "on") == "on"
        assert not [
            words
            for flag, words in commands
            if flag == "--set" and words[0] == "inbox" and "drawing=off" in words
        ]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_a_click_opens_the_url_event_hammerspoon_binds_for_the_inbox(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, profile)))["inbox"]
        bound = re.search(r'INBOX_URL_EVENT\s*=\s*"([^"]+)"', BAR_LUA.read_text(encoding="utf-8"))

        assert bound is not None
        assert settings["click_script"] == f"open -g hammerspoon://{bound.group(1)}"

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_inbox_is_in_the_status_group(self, lua: str, tmp_path: Path, profile: str) -> None:
        brackets = _brackets(_commands(_rendered_run(lua, tmp_path, profile)))

        assert "inbox" in brackets["status"]
        assert "inbox" not in brackets["session"]
        assert "inbox" not in brackets["load"]


def _driven_items(run_lua: RunLua, workspace_names: list[str]) -> set[str]:
    script = """
package.path = DATA.root .. "/?.lua"
local system = require("modules.bar_system")
local render = dofile(DATA.render)
local view = {}
for i, name in ipairs(DATA.names) do
  view[i] = { name = name, display_uuid = "D1", layout = "M", visible = true, occupied = true }
end
local args = render.workspace_args(view, { D1 = 1 })
local status = render.status_args({
  cpu = 1, ram = 2, clock = "c", input = "EN",
  battery = { percent = 50, charging = false },
})
for _, arg in ipairs(status) do args[#args + 1] = arg end
local edge = render.edge_args({ state = "ok", percent = 12, level = "ok", markers = {} })
for _, arg in ipairs(edge) do args[#args + 1] = arg end
local inbox = render.inbox_args({ count = 2, level = "warning" })
for _, arg in ipairs(inbox) do args[#args + 1] = arg end
for _, list in ipairs({
  system.network_args({ kind = "wired", vpn = false }),
  system.disk_args(50),
  system.headphones_args(80),
}) do
  for _, arg in ipairs(list) do args[#args + 1] = arg end
end
print(encode(args))
"""
    data = {"root": str(HAMMERSPOON), "render": str(RENDER_LUA), "names": workspace_names}
    args = cast("list[str]", run_lua(script, data))
    return {args[i + 1] for i, arg in enumerate(args) if arg == "--set"}


class TestAgreementWithTheRenderer:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_item_the_renderer_sets_is_declared_by_the_rc(
        self, lua: str, run_lua: RunLua, tmp_path: Path, profile: str
    ) -> None:
        declared = {n for n, _ in _declared(_commands(_rendered_run(lua, tmp_path, profile)))}

        driven = _driven_items(run_lua, _rift_workspace_names(profile))

        assert driven - declared == set()

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_item_the_rc_declares_is_driven_by_the_renderer_except_the_spacers(
        self, lua: str, run_lua: RunLua, tmp_path: Path, profile: str
    ) -> None:
        declared = {n for n, _ in _declared(_commands(_rendered_run(lua, tmp_path, profile)))}

        driven = _driven_items(run_lua, _rift_workspace_names(profile))

        assert declared - driven == GAPS

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_without_the_edge_the_renderer_drives_only_the_edge_item_beyond_the_rc(
        self, lua: str, run_lua: RunLua, tmp_path: Path, profile: str
    ) -> None:
        packages = _edge_packages(profile, enabled=False)
        commands = _commands(_rendered_run(lua, tmp_path, profile, devbox_packages=packages))
        declared = {n for n, _ in _declared(commands)}

        driven = _driven_items(run_lua, _rift_workspace_names(profile))

        assert driven - declared == {"edge"}
        assert declared - driven == GAPS

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_workspace_items_are_the_workspaces_rift_names(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))

        items = [name for name, _ in _declared(commands) if name.startswith("ws.")]

        assert items == [f"ws.{name}" for name in _rift_workspace_names(profile)]

    def test_the_rc_paints_with_the_renderers_background_and_foreground(
        self, lua: str, run_lua: RunLua, tmp_path: Path
    ) -> None:
        script = "local render = dofile(DATA.render)\nprint(encode(render.COLOURS))"
        colours = cast("dict[str, str]", run_lua(script, {"render": str(RENDER_LUA)}))
        commands = _commands(_rendered_run(lua, tmp_path, "personal"))

        assert _flag_properties(commands, "--bar")["color"] == colours["bg"]
        assert _flag_properties(commands, "--default")["label.color"] == colours["fg"]


class TestConfigureTasks:
    def test_the_config_directory_is_created_before_the_config_is_written(self) -> None:
        modules = [_module_of(task) for task in _top_tasks()]
        args = _args_of(DIRECTORY)

        assert modules.index(DIRECTORY) < modules.index(TEMPLATE)
        assert args["state"] == "directory"
        assert args["path"] == "{{ devbox_paths.dotfiles_root_dir }}/.config/sketchybar"
        assert args["mode"] == "0755"

    def test_the_config_lands_executable_because_sketchybar_runs_it_directly(self) -> None:
        args = _args_of(TEMPLATE)

        assert args["mode"] == "0755"
        assert args["dest"] == (
            "{{ devbox_paths.dotfiles_root_dir }}/.config/sketchybar/sketchybarrc"
        )

    def test_the_template_source_exists_under_the_roles_templates(self) -> None:
        src = str(_args_of(TEMPLATE)["src"])

        assert src == "darwin/.config/sketchybar/sketchybarrc.j2"
        assert (ROLE / "templates" / src).is_file()

    @pytest.mark.parametrize("module", [DIRECTORY, TEMPLATE])
    def test_the_directory_and_config_are_written_in_dev_mode_too(self, module: str) -> None:
        task = _by_module(module)

        assert _holds(task, dev_mode=True)
        assert _holds(task, dev_mode=False)

    @pytest.mark.parametrize(
        ("dev_mode", "runs"),
        [
            (False, True),
            ("false", True),
            ("no", True),
            (True, False),
            ("true", False),
            ("True", False),
            ("yes", False),
        ],
    )
    def test_the_service_task_is_skipped_in_dev_mode_only(
        self, *, dev_mode: object, runs: bool
    ) -> None:
        assert _holds(_by_module(SERVICE), dev_mode=dev_mode) is runs

    def test_the_service_task_runs_when_dev_mode_is_not_defined(self) -> None:
        assert _holds(_by_module(SERVICE))

    def test_the_service_is_the_sketchybar_formula_started_with_brew_on_the_path(self) -> None:
        task = _by_module(SERVICE)
        environment = cast("dict[str, str]", task["environment"])

        assert _args_of(SERVICE)["name"] == "sketchybar"
        assert environment["PATH"].startswith("/opt/homebrew/bin:")

    def test_the_service_is_always_present_never_removed(self) -> None:
        assert _args_of(SERVICE)["state"] == "present"

    def test_the_service_task_runs_outside_dev_mode_with_no_other_condition(self) -> None:
        assert _holds(_by_module(SERVICE), dev_mode=False)
        assert _conditions(_by_module(SERVICE)) == ["not (dev_mode | default(false) | bool)"]

    def test_no_task_in_the_file_depends_on_a_window_manager_choice(self) -> None:
        for task in _all_tasks():
            assert "devbox_wm" not in json.dumps(task), task["name"]

    def test_the_reload_command_is_sketchybar_reload_by_absolute_path(self) -> None:
        assert _args_of(COMMAND)["argv"] == ["/opt/homebrew/bin/sketchybar", "--reload"]
        assert _by_module(COMMAND)["changed_when"] is True

    @pytest.mark.parametrize(
        ("dev_mode", "config_changed", "service_changed"),
        list(itertools.product([False, True], [False, True], [False, True])),
    )
    def test_the_reload_runs_only_when_the_config_changed_and_the_service_did_not(
        self, *, dev_mode: bool, config_changed: bool, service_changed: bool
    ) -> None:
        context = {
            "dev_mode": dev_mode,
            str(_by_module(TEMPLATE)["register"]): {"changed": config_changed},
            str(_by_module(SERVICE)["register"]): {"changed": service_changed},
        }

        expected = not dev_mode and config_changed and not service_changed

        assert _holds(_by_module(COMMAND), **context) is expected

    def test_a_skipped_service_task_does_not_block_the_reload_outside_dev_mode(self) -> None:
        context = {
            "dev_mode": False,
            str(_by_module(TEMPLATE)["register"]): {"changed": True},
            str(_by_module(SERVICE)["register"]): {"changed": False, "skipped": True},
        }

        assert _holds(_by_module(COMMAND), **context)

    def test_the_reload_reads_the_results_the_two_earlier_tasks_register(self) -> None:
        conditions = " ".join(_conditions(_by_module(COMMAND)))
        config_name = str(_by_module(TEMPLATE)["register"])
        service_name = str(_by_module(SERVICE)["register"])

        assert config_name in conditions
        assert service_name in conditions

    def test_the_tasks_run_in_the_order_directory_config_service_reload(self) -> None:
        modules = [_module_of(task) for task in _top_tasks()]

        assert modules == [DIRECTORY, TEMPLATE, DIRECTORY, COPY, SERVICE, COMMAND]

    def test_the_top_bar_tasks_come_first_and_the_bottom_bar_tasks_after_all_of_them(self) -> None:
        names = [str(task["name"]) for task in _all_tasks()]
        kinds = ["top" if name.startswith("SketchyBar") else "bottom" for name in names]

        assert set(kinds) == {"top", "bottom"}
        assert kinds == sorted(kinds, key=("top", "bottom").index)

    def test_every_task_carries_the_sketchybar_tag_including_those_inside_blocks(self) -> None:
        for task in _all_tasks():
            assert "sketchybar" in cast("list[str]", task["tags"]), task["name"]


class TestBarSettingsFile:
    @pytest.mark.parametrize(
        ("profile", "app"),
        [("personal", "ru.keepcoder.Telegram"), ("work", "com.microsoft.teams2")],
    )
    def test_each_profile_writes_its_own_apps_and_the_interval(
        self, profile: str, app: str
    ) -> None:
        templar = Templar(loader=DataLoader(), variables=_profile_vars(profile))

        content = templar.template(trust_as_template(_settings_args(COPY)["content"]))

        assert json.loads(str(content)) == {"badge_poll_seconds": 30, "badge_apps": [app]}

    def test_it_lands_where_the_bar_reads_it_outside_the_hammerspoon_directory(self) -> None:
        variables = {"devbox_paths": {"dotfiles_root_dir": HOME}}
        templar = Templar(loader=DataLoader(), variables=variables)

        dest, directory = (
            Path(str(templar.template(trust_as_template(path))))
            for path in (_settings_args(COPY)["dest"], _settings_args(DIRECTORY)["path"])
        )

        assert dest == Path(HOME, ".config/hammerspoon/bar.json")
        assert not dest.is_relative_to(Path(HOME, ".hammerspoon"))
        assert directory == dest.parent
        assert f'local BAR_SETTINGS = HOME .. "/{dest.relative_to(HOME)}"' in BAR_LUA.read_text(
            encoding="utf-8"
        )


class TestInclude:
    def _tasks(self) -> list[Doc]:
        return _task_list(MAIN_DARWIN)

    def _include(self) -> Doc:
        matches = [
            task
            for task in self._tasks()
            if task.get("ansible.builtin.include_tasks") == INCLUDE_PATH
        ]
        assert len(matches) == 1
        return matches[0]

    def test_the_included_file_exists(self) -> None:
        assert (ROLE / "tasks" / INCLUDE_PATH).is_file()

    def test_the_include_follows_the_window_manager_include(self) -> None:
        paths = [task.get("ansible.builtin.include_tasks") for task in self._tasks()]

        assert paths.index(INCLUDE_PATH) > paths.index(WM_INCLUDE_PATH)

    def test_the_include_runs_in_dev_mode_because_the_tasks_gate_themselves(self) -> None:
        include = self._include()

        assert _holds(include, dev_mode=True)
        assert _holds(include, dev_mode=False)

    def test_the_include_is_selectable_by_the_sketchybar_tag(self) -> None:
        assert "sketchybar" in cast("list[str]", self._include()["tags"])


class TestPackages:
    def test_sketchybar_and_the_lua_that_runs_its_config_are_installed(self) -> None:
        secondary = cast("list[str]", _role_defaults()["devbox_brew_secondary"])

        assert "sketchybar" in secondary
        assert "lua" in secondary


class TestMenuBarDefaults:
    @staticmethod
    def _entries(key: str, profile: str | None = None) -> list[Doc]:
        variables = _role_defaults() if profile is None else _profile_vars(profile)
        defaults = cast("list[Doc]", variables["devbox_macos_defaults"])
        return [entry for entry in defaults if entry["key"] == key]

    @pytest.mark.parametrize(
        ("key", "value"),
        [("_HIHideMenuBar", True), ("AppleMenuBarVisibleInFullscreen", False)],
    )
    def test_the_key_is_a_global_boolean_literal_with_the_value_rift_calls_for(
        self, key: str, *, value: bool
    ) -> None:
        (entry,) = self._entries(key)

        assert entry["domain"] == "NSGlobalDomain"
        assert entry["type"] == "bool"
        assert entry["value"] is value

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_profile_hides_the_menu_bar_because_it_runs_rift(self, profile: str) -> None:
        (hide,) = self._entries("_HIHideMenuBar", profile)
        (fullscreen,) = self._entries("AppleMenuBarVisibleInFullscreen", profile)

        assert (hide["value"], fullscreen["value"]) == (True, False)

    @pytest.mark.parametrize("profile", [None, *PROFILE_NAMES])
    def test_the_control_center_option_is_always_hide(self, profile: str | None) -> None:
        (entry,) = self._entries("AutoHideMenuBarOption", profile)

        assert entry["domain"] == "com.apple.controlcenter"
        assert "host" not in entry
        assert entry["type"] == "int"
        assert entry["value"] == 0

    def test_the_verify_task_accepts_zero_and_rejects_full_screen_only(self) -> None:
        (entry,) = self._entries("AutoHideMenuBarOption")

        assert not self._verify_fails(entry, 0, stdout="0\n")
        assert self._verify_fails(entry, 0, stdout="2\n")
        assert self._verify_fails(entry, 0, stdout="", rc=1)

    @pytest.mark.parametrize(
        ("key", "value"),
        [("_HIHideMenuBar", True), ("AppleMenuBarVisibleInFullscreen", False)],
    )
    def test_the_verify_task_accepts_what_defaults_read_prints_for_the_value(
        self, key: str, *, value: bool
    ) -> None:
        entry = self._entries(key)[0]

        assert not self._verify_fails(entry, value, stdout="1\n" if value else "0\n")

    @pytest.mark.parametrize(
        ("key", "value"),
        [("_HIHideMenuBar", True), ("AppleMenuBarVisibleInFullscreen", False)],
    )
    def test_the_verify_task_rejects_the_opposite_value_and_a_failed_read(
        self, key: str, *, value: bool
    ) -> None:
        entry = self._entries(key)[0]

        assert self._verify_fails(entry, value, stdout="0\n" if value else "1\n")
        assert self._verify_fails(entry, value, stdout="", rc=1)

    @staticmethod
    def _verify_fails(entry: Doc, value: object, *, stdout: str, rc: int = 0) -> bool:
        tasks = _task_list(ROLE / "tasks/darwin/configure_macos_defaults.yml")
        task = next(t for t in tasks if "Verify macOS user defaults" in str(t["name"]))
        env = Environment(
            undefined=StrictUndefined, autoescape=select_autoescape(default_for_string=False)
        )
        context = {
            "item": {**entry, "value": value},
            "devbox_macos_defaults_check": {"rc": rc, "stdout": stdout},
        }
        return bool(env.compile_expression(" ".join(str(task["failed_when"]).split()))(**context))


def _hint_task() -> Doc:
    return next(task for task in _task_list(MAIN_TASKS) if task.get("name") == RELOGIN_HINT)


def _hint_shown(results: list[Doc], **others: object) -> bool:
    context = {
        "devbox_macos_defaults_result": {"results": results},
        "devbox_user_result": {},
        "devbox_sh_cmd_space_write": {},
        "devbox_sh_cmd_opt_space_write": {},
        **others,
    }
    env = Environment(undefined=Undefined, autoescape=select_autoescape(default_for_string=False))
    return all(bool(env.compile_expression(c)(**context)) for c in _conditions(_hint_task()))


def _result(key: str, *, changed: bool | None) -> Doc:
    result: Doc = {"item": {"key": key}}
    if changed is not None:
        result["changed"] = changed
    return result


class TestReloginHint:
    def test_the_message_names_the_menu_bar_among_the_reasons_to_log_in_again(self) -> None:
        message = cast("Doc", _hint_task()["ansible.builtin.debug"])["msg"]

        assert "menu-bar" in " ".join(str(message).split())

    @pytest.mark.parametrize(
        "key",
        [
            "_HIHideMenuBar",
            "AppleMenuBarVisibleInFullscreen",
            "AutoHideMenuBarOption",
            "KeyRepeat",
            "InitialKeyRepeat",
        ],
    )
    def test_a_changed_login_cached_key_shows_the_hint(self, key: str) -> None:
        assert _hint_shown([_result("com.apple.other", changed=True), _result(key, changed=True)])

    @pytest.mark.parametrize("key", ["_HIHideMenuBar", "AppleMenuBarVisibleInFullscreen"])
    def test_an_unchanged_key_does_not(self, key: str) -> None:
        assert not _hint_shown([_result(key, changed=False)])

    def test_a_changed_key_that_needs_no_login_does_not(self) -> None:
        assert not _hint_shown([_result("autohide", changed=True)])

    def test_a_skipped_result_does_not(self) -> None:
        assert not _hint_shown([_result("_HIHideMenuBar", changed=None)])

    def test_no_results_do_not(self) -> None:
        assert not _hint_shown([])

    @pytest.mark.parametrize(
        "trigger",
        ["devbox_user_result", "devbox_sh_cmd_space_write", "devbox_sh_cmd_opt_space_write"],
    )
    def test_the_other_triggers_still_show_it(self, trigger: str) -> None:
        assert _hint_shown([], **{trigger: {"changed": True}})


class TestPills:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_four_brackets_group_the_workspaces_the_session_the_load_and_the_status(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        brackets = _brackets(_commands(_rendered_run(lua, tmp_path, profile)))

        assert brackets == {
            "workspaces": ["/ws\\..*/"],
            "session": SESSION_ITEMS,
            "load": LOAD_ITEMS,
            "status": STATUS_ITEMS,
        }

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_a_machine_without_the_edge_has_no_edge_in_the_status_group(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        packages = _edge_packages(profile, enabled=False)

        brackets = _brackets(
            _commands(_rendered_run(lua, tmp_path, profile, devbox_packages=packages))
        )

        assert brackets["status"] == ["inbox"]
        assert brackets["load"] == LOAD_ITEMS
        assert brackets["session"] == SESSION_ITEMS

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_workspace_pattern_matches_every_workspace_item_and_no_other_item(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))
        pattern = _brackets(commands)["workspaces"][0].strip("/")

        matched = [name for name, _ in _declared(commands) if re.search(pattern, name)]

        assert matched == WORKSPACES

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_groups_and_the_spacers_cover_the_right_side_exactly_once(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))
        brackets = _brackets(commands)

        grouped = [*brackets["session"], *brackets["load"], *brackets["status"]]

        assert sorted([*grouped, *GAPS]) == sorted(
            name for name, position in _declared(commands) if position == "right"
        )
        assert len(grouped) == len(set(grouped))

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_a_bracket_is_added_after_its_members_and_styled_after_it_is_added(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        added: list[str] = []
        for flag, words in _commands(_rendered_run(lua, tmp_path, profile)):
            if flag == "--add" and words[0] == "bracket":
                members = [m for m in words[2:] if not m.startswith("/")]
                assert set(members) <= set(added), words[1]
                assert not [m for m in words[2:] if m.startswith("/")] or any(
                    re.search(words[2].strip("/"), name) for name in added
                )
                added.append(words[1])
            elif flag == "--add":
                added.append(words[1])
            elif flag == "--set":
                assert words[0] in added, words[0]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_group_is_a_rounded_outlined_pill_a_little_shorter_than_the_bar(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, profile)))
        height = int(cast("int", _profile_vars(profile)["devbox_sketchybar_height"]))

        for group in GROUPS:
            assert settings[group] == {
                "background.drawing": "on",
                "background.color": GROUP_BG,
                "background.border_color": GROUP_BORDER,
                "background.border_width": "1",
                "background.corner_radius": "7",
                "background.height": str(height - 6),
            }, group

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    @pytest.mark.parametrize(
        ("gap", "before", "after"),
        [
            pytest.param(GAP, SESSION_ITEMS[-1], LOAD_ITEMS[0], id="session-to-load"),
            pytest.param(STATUS_GAP, LOAD_ITEMS[-1], STATUS_ITEMS[0], id="load-to-status"),
        ],
    )
    def test_each_spacer_between_two_groups_is_a_blank_fixed_width_item_in_no_group(
        self, lua: str, tmp_path: Path, profile: str, gap: str, before: str, after: str
    ) -> None:
        commands = _commands(_rendered_run(lua, tmp_path, profile))
        spacer = _set_properties(commands)[gap]

        assert spacer == {"width": "8", "label.drawing": "off"}
        assert gap not in list(itertools.chain.from_iterable(_brackets(commands).values()))
        right = [name for name, position in _declared(commands) if position == "right"]
        assert right[right.index(gap) - 1] == before
        assert right[right.index(gap) + 1] == after

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_workspace_items_are_outlined_in_transparent_until_hovered(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, profile)))

        for workspace in WORKSPACES:
            assert settings[workspace]["background.drawing"] == "on", workspace
            assert settings[workspace]["background.border_width"] == "1", workspace
            assert settings[workspace]["background.border_color"] == TRANSPARENT, workspace

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_top_bars_group_colour_is_the_one_the_bottom_bars_window_slots_use(
        self, lua: str, run_lua: RunLua, tmp_path: Path, profile: str
    ) -> None:
        script = """
local b = dofile(DATA.bottom)
local slot = { display = 1, label = "x", focused = false, click = "click_script=x" }
print(encode(b.window_args({ slot })))
"""
        args = cast("list[str]", run_lua(script, {"bottom": str(BOTTOM_LUA)}))
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, profile)))

        assert f"background.color={settings['workspaces']['background.color']}" in args


class _Fakes:
    def __init__(self, root: Path) -> None:
        self.home = root / "home with spaces"
        self.tmp = root / "tmp dir"
        self.bin = root / "bin"
        self.rift_record = root / "rift.log"
        self.bar_record = root / "bar.log"
        self.open_record = root / "open.log"
        (self.home / ".local/bin").mkdir(parents=True)
        self.tmp.mkdir()
        self.bin.mkdir()
        self._tool(self.home / ".local/bin/rift-cli", "RIFT_RECORD")
        self._tool(self.bin / "bar", "BAR_RECORD")
        self._tool(self.bin / "open", "OPEN_RECORD")
        if sys.platform != "darwin":
            stat = self.bin / "stat"
            stat.write_text(
                '#!/bin/sh\n[ "$1 $2" = "-f %m" ] && exec /usr/bin/stat -c %Y "$3"\nexit 2\n',
                encoding="utf-8",
            )
            stat.chmod(0o755)

    @staticmethod
    def _tool(path: Path, record: str) -> None:
        path.write_text(f'#!/bin/sh\nprintf \'%s\\n\' "$*" >> "${record}"\n', encoding="utf-8")
        path.chmod(0o755)

    @property
    def stamp(self) -> Path:
        return self.tmp / "sketchybar-workspace-scroll"

    @property
    def lock(self) -> Path:
        return self.tmp / "sketchybar-workspace-scroll.lock"

    def _env(self, *, sender: str, name: str, delta: str | None) -> dict[str, str]:
        env = {
            "HOME": str(self.home),
            "TMPDIR": str(self.tmp),
            "PATH": f"{self.bin}:/usr/bin:/bin",
            "BAR_NAME": str(self.bin / "bar"),
            "SENDER": sender,
            "NAME": name,
            "RIFT_RECORD": str(self.rift_record),
            "BAR_RECORD": str(self.bar_record),
            "OPEN_RECORD": str(self.open_record),
        }
        if delta is not None:
            env["SCROLL_DELTA"] = delta
        return env

    def run(self, script: str, *, sender: str, name: str = "ws.3", delta: str | None = None) -> int:
        done = subprocess.run(
            ["/bin/sh", "-c", script],
            env=self._env(sender=sender, name=name, delta=delta),
            check=False,
            timeout=30,
            capture_output=True,
        )
        return done.returncode

    def run_together(
        self, script: str, count: int, *, sender: str, delta: str | None = None
    ) -> list[int]:
        # Simultaneous events read one clock value. With the real clock a shell
        # the runner schedules a second after the first is a later scroll, which
        # the throttle rightly lets through, and the burst would switch twice.
        assert script.count("/usr/bin/perl") == 1
        clock = self.bin / "frozen-clock"
        clock.write_text(f"#!/bin/sh\necho {_now_ms()}\n", encoding="utf-8")
        clock.chmod(0o755)
        frozen = script.replace("/usr/bin/perl", shlex.quote(str(clock)))
        env = self._env(sender=sender, name="ws.3", delta=delta)
        procs = [
            subprocess.Popen(
                ["/bin/sh", "-c", frozen],
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            for _ in range(count)
        ]
        return [proc.wait(timeout=30) for proc in procs]

    def _lines(self, record: Path) -> list[list[str]]:
        if not record.exists():
            return []
        return [line.split() for line in record.read_text(encoding="utf-8").splitlines()]

    @property
    def rift_calls(self) -> list[list[str]]:
        return self._lines(self.rift_record)

    @property
    def bar_calls(self) -> list[list[str]]:
        return self._lines(self.bar_record)

    @property
    def opened(self) -> list[str]:
        return self.open_record.read_text(encoding="utf-8").splitlines()


def _item_script(commands: Commands, item: str, key: str = "script") -> str:
    return _set_properties(commands)[item][key]


class TestWorkspaceScript:
    @pytest.fixture
    def script(self, lua: str, tmp_path: Path) -> str:
        return _item_script(_commands(_rendered_run(lua, tmp_path / "rc", "personal")), "ws.3")

    @pytest.mark.parametrize("name", ["ws.1", "ws.3", "ws.9"])
    @pytest.mark.parametrize(
        ("sender", "colour"), [("mouse.entered", ACCENT), ("mouse.exited", TRANSPARENT)]
    )
    def test_hover_animates_the_border_of_the_hovered_item_through_the_bar_that_runs_it(
        self, script: str, tmp_path: Path, name: str, sender: str, colour: str
    ) -> None:
        fakes = _Fakes(tmp_path)

        returncode = fakes.run(script, sender=sender, name=name)

        assert returncode == 0
        assert fakes.bar_calls == [
            ["--animate", "tanh", "8", "--set", name, f"background.border_color={colour}"]
        ]
        assert fakes.rift_calls == []

    @pytest.mark.parametrize(
        "sender", ["mouse.clicked", "forced", "space_change", "front_app_switched", ""]
    )
    def test_any_other_event_does_nothing_and_succeeds(
        self, script: str, tmp_path: Path, sender: str
    ) -> None:
        fakes = _Fakes(tmp_path)

        returncode = fakes.run(script, sender=sender, delta="-1")

        assert returncode == 0
        assert (fakes.bar_calls, fakes.rift_calls) == ([], [])

    @pytest.mark.parametrize(
        "delta", ["-1", "-0.5", "-0.25", "-3", "-12", "-1.000000", "-0.001", "-0.000001"]
    )
    def test_scrolling_by_a_negative_amount_switches_to_the_next_workspace(
        self, script: str, tmp_path: Path, delta: str
    ) -> None:
        fakes = _Fakes(tmp_path)

        returncode = fakes.run(script, sender="mouse.scrolled", delta=delta)

        assert returncode == 0
        assert fakes.rift_calls == [["execute", "workspace", "next"]]
        assert fakes.bar_calls == []

    @pytest.mark.parametrize("delta", ["1", "0.5", "0.25", "12", "1.000000", "+3", "0.000001"])
    def test_scrolling_by_a_positive_amount_switches_to_the_previous_workspace(
        self, script: str, tmp_path: Path, delta: str
    ) -> None:
        fakes = _Fakes(tmp_path)

        returncode = fakes.run(script, sender="mouse.scrolled", delta=delta)

        assert returncode == 0
        assert fakes.rift_calls == [["execute", "workspace", "prev"]]
        assert fakes.bar_calls == []

    def test_the_scroll_goes_to_rift_whichever_item_the_pointer_is_over(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)

        fakes.run(script, sender="mouse.scrolled", name="ws.9", delta="-1")

        assert fakes.rift_calls == [["execute", "workspace", "next"]]


def _now_ms() -> int:
    return time.time_ns() // 1_000_000


def _early_in_a_second() -> int:
    while (now := _now_ms()) % 1_000 >= 50:
        time.sleep(0.005)
    return now


def _age_lock(lock: Path, seconds: int) -> None:
    anchor = time.time()
    os.utime(lock, (anchor - seconds, anchor - seconds))


class TestWorkspaceScrollThrottle:
    @pytest.fixture
    def script(self, lua: str, tmp_path: Path) -> str:
        return _item_script(_commands(_rendered_run(lua, tmp_path / "rc", "personal")), "ws.3")

    def test_a_scroll_with_nothing_recorded_switches_and_records_its_time_in_milliseconds(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)
        anchor = _now_ms()

        returncode = fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert returncode == 0
        assert fakes.rift_calls == [["execute", "workspace", "next"]]
        recorded = fakes.stamp.read_text(encoding="utf-8").strip()
        assert recorded.isdigit()
        assert anchor <= int(recorded) <= anchor + 10_000

    def test_the_lock_is_gone_once_a_switch_has_been_made(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)

        fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert not fakes.lock.exists()

    def test_three_scroll_events_in_quick_succession_switch_once(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)

        returncodes = [fakes.run(script, sender="mouse.scrolled", delta="-1") for _ in range(3)]

        assert returncodes == [0, 0, 0]
        assert fakes.rift_calls == [["execute", "workspace", "next"]]

    def test_a_burst_of_simultaneous_events_switches_exactly_once_and_leaves_no_lock(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)

        returncodes = fakes.run_together(script, 8, sender="mouse.scrolled", delta="-1")

        assert returncodes == [0] * 8
        assert fakes.rift_calls == [["execute", "workspace", "next"]]
        assert not fakes.lock.exists()

    def test_an_event_in_the_opposite_direction_right_after_a_switch_is_dropped_not_queued(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)

        fakes.run(script, sender="mouse.scrolled", delta="-1")
        fakes.run(script, sender="mouse.scrolled", delta="1")

        assert fakes.rift_calls == [["execute", "workspace", "next"]]

    def test_the_throttle_is_shared_by_every_workspace_item(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)

        fakes.run(script, sender="mouse.scrolled", name="ws.1", delta="-1")
        fakes.run(script, sender="mouse.scrolled", name="ws.9", delta="-1")

        assert len(fakes.rift_calls) == 1

    @pytest.mark.parametrize("age_ms", [1_400, 5_000, 3_600_000])
    def test_a_scroll_more_than_a_second_after_the_last_switch_switches_again(
        self, script: str, tmp_path: Path, age_ms: int
    ) -> None:
        fakes = _Fakes(tmp_path)
        anchor = _now_ms()
        fakes.stamp.write_text(f"{anchor - age_ms}\n", encoding="utf-8")

        returncode = fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert returncode == 0
        assert fakes.rift_calls == [["execute", "workspace", "next"]]
        assert int(fakes.stamp.read_text(encoding="utf-8")) >= anchor

    @pytest.mark.parametrize("age_ms", [0, 100, 600])
    def test_a_scroll_less_than_a_second_after_the_last_switch_does_nothing_and_keeps_the_record(
        self, script: str, tmp_path: Path, age_ms: int
    ) -> None:
        fakes = _Fakes(tmp_path)
        recorded = f"{_now_ms() - age_ms}\n"
        fakes.stamp.write_text(recorded, encoding="utf-8")

        returncode = fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert returncode == 0
        assert fakes.rift_calls == []
        assert fakes.stamp.read_text(encoding="utf-8") == recorded
        assert not fakes.lock.exists()

    def test_the_window_is_a_second_of_real_time_not_a_change_of_the_wall_clock_second(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)
        anchor = _early_in_a_second()
        fakes.stamp.write_text(f"{anchor - 100}\n", encoding="utf-8")

        returncode = fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert (anchor - 100) // 1_000 < anchor // 1_000
        assert returncode == 0
        assert fakes.rift_calls == []

    @pytest.mark.parametrize(
        "content", ["", "\n", "garbage", "12abc", "-5", "1.5", "1e3", " 42"], ids=repr
    )
    def test_a_record_that_is_not_a_whole_number_counts_as_no_record(
        self, script: str, tmp_path: Path, content: str
    ) -> None:
        fakes = _Fakes(tmp_path)
        fakes.stamp.write_text(content, encoding="utf-8")

        returncode = fakes.run(script, sender="mouse.scrolled", delta="1")

        assert returncode == 0
        assert fakes.rift_calls == [["execute", "workspace", "prev"]]
        assert fakes.stamp.read_text(encoding="utf-8").strip().isdigit()

    @pytest.mark.parametrize("ahead_ms", [500, 3_600_000, 10**12])
    def test_a_record_from_the_future_counts_as_no_record_and_is_rewritten(
        self, script: str, tmp_path: Path, ahead_ms: int
    ) -> None:
        fakes = _Fakes(tmp_path)
        anchor = _now_ms()
        fakes.stamp.write_text(f"{anchor + ahead_ms}\n", encoding="utf-8")

        returncode = fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert returncode == 0
        assert fakes.rift_calls == [["execute", "workspace", "next"]]
        assert anchor <= int(fakes.stamp.read_text(encoding="utf-8")) <= anchor + 10_000

    @pytest.mark.parametrize(
        "delta",
        ["", "0", "-0", "0.0", "-0.0", "0.000000", "-0.000", "+0", "00", ".0", "0e0", None],
        ids=repr,
    )
    def test_a_zero_or_missing_scroll_amount_does_nothing_and_touches_no_record_or_lock(
        self, script: str, tmp_path: Path, delta: str | None
    ) -> None:
        fakes = _Fakes(tmp_path)

        returncode = fakes.run(script, sender="mouse.scrolled", delta=delta)

        assert returncode == 0
        assert fakes.rift_calls == []
        assert fakes.bar_calls == []
        assert list(fakes.tmp.iterdir()) == []

    def test_a_zero_scroll_does_not_use_up_the_allowance_of_the_next_real_one(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)
        fakes.run(script, sender="mouse.scrolled", delta="0")

        fakes.run(script, sender="mouse.scrolled", delta="-0.5")

        assert fakes.rift_calls == [["execute", "workspace", "next"]]

    def test_a_zero_scroll_is_ignored_even_when_the_lock_is_held(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)
        fakes.lock.mkdir()
        _age_lock(fakes.lock, 600)

        returncode = fakes.run(script, sender="mouse.scrolled", delta="0")

        assert returncode == 0
        assert fakes.lock.is_dir()

    def test_an_event_that_finds_the_lock_held_is_dropped_and_leaves_the_lock_alone(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)
        fakes.lock.mkdir()

        returncode = fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert returncode == 0
        assert fakes.rift_calls == []
        assert fakes.lock.is_dir()
        assert not fakes.stamp.exists()

    def test_a_lock_a_few_seconds_old_is_still_respected(self, script: str, tmp_path: Path) -> None:
        fakes = _Fakes(tmp_path)
        fakes.lock.mkdir()
        _age_lock(fakes.lock, 2)

        fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert fakes.lock.is_dir()
        assert fakes.rift_calls == []

    @pytest.mark.parametrize("age_s", [10, 600])
    def test_a_lock_older_than_five_seconds_is_removed_but_that_event_is_still_dropped(
        self, script: str, tmp_path: Path, age_s: int
    ) -> None:
        fakes = _Fakes(tmp_path)
        fakes.lock.mkdir()
        _age_lock(fakes.lock, age_s)

        returncode = fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert returncode == 0
        assert not fakes.lock.exists()
        assert fakes.rift_calls == []

    def test_the_next_event_after_a_stale_lock_was_cleared_switches(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)
        fakes.lock.mkdir()
        _age_lock(fakes.lock, 10)
        fakes.run(script, sender="mouse.scrolled", delta="-1")

        fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert fakes.rift_calls == [["execute", "workspace", "next"]]

    def test_a_clock_that_cannot_be_read_drops_the_event_without_a_lock_or_an_error(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)
        assert script.count("/usr/bin/perl") == 1

        returncode = fakes.run(
            script.replace("/usr/bin/perl", "/usr/bin/false"), sender="mouse.scrolled", delta="-1"
        )

        assert returncode == 0
        assert fakes.rift_calls == []
        assert not fakes.lock.exists()
        assert not fakes.stamp.exists()

    @pytest.mark.parametrize("sender", ["mouse.entered", "mouse.exited", "mouse.clicked"])
    def test_other_events_neither_read_nor_leave_a_record_or_a_lock(
        self, script: str, tmp_path: Path, sender: str
    ) -> None:
        fakes = _Fakes(tmp_path)

        fakes.run(script, sender=sender, delta="-1")

        assert list(fakes.tmp.iterdir()) == []

    def test_hovering_does_not_use_up_the_scroll_allowance(
        self, script: str, tmp_path: Path
    ) -> None:
        fakes = _Fakes(tmp_path)
        fakes.run(script, sender="mouse.entered")
        fakes.run(script, sender="mouse.exited")

        fakes.run(script, sender="mouse.scrolled", delta="-1")

        assert fakes.rift_calls == [["execute", "workspace", "next"]]


class TestReadingClicks:
    @pytest.mark.parametrize(
        ("item", "opened"),
        [("cpu", "-a Activity Monitor"), ("ram", "-a Activity Monitor"), ("clock", "-a Calendar")],
    )
    def test_clicking_a_reading_opens_the_app_that_explains_it(
        self, lua: str, tmp_path: Path, item: str, opened: str
    ) -> None:
        script = _item_script(
            _commands(_rendered_run(lua, tmp_path / "rc", "personal")), item, "click_script"
        )
        fakes = _Fakes(tmp_path)

        returncode = fakes.run(script, sender="mouse.clicked", name=item)

        assert returncode == 0
        assert fakes.opened == [opened]

    @pytest.mark.parametrize(
        "item", ["battery", "disk", "headphones", "network", "input", GAP, STATUS_GAP]
    )
    def test_the_other_readings_do_nothing_on_a_click(
        self, lua: str, tmp_path: Path, item: str
    ) -> None:
        settings = _set_properties(_commands(_rendered_run(lua, tmp_path, "personal")))

        assert "click_script" not in settings.get(item, {})


class TestBottomRcTemplate:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_it_is_a_lua_script_run_by_the_homebrew_interpreter(self, profile: str) -> None:
        assert _render(BOTTOM_TEMPLATE, profile).startswith("#!/usr/bin/env lua\n")

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_it_declares_the_window_slots_then_pub_camera_and_mic_in_one_call_to_bottom_bar(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_bottom_run(lua, tmp_path, profile))

        assert [name for name, _ in _declared(commands)] == BOTTOM_ITEMS

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_windows_sit_left_and_the_pub_lease_and_privacy_indicators_right(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        positions = dict(_declared(_commands(_bottom_run(lua, tmp_path, profile))))

        assert positions == {
            **dict.fromkeys(WINDOWS, "left"),
            **dict.fromkeys(BOTTOM_RIGHT_ITEMS, "right"),
        }

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_it_talks_to_the_bottom_bar_instance_not_to_the_top_bar(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        text = _render(BOTTOM_TEMPLATE, profile)

        wrong_binary = _run_rc(lua, tmp_path, text, binary="sketchybar")

        assert wrong_binary.calls == []
        assert wrong_binary.returncode != 0

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_item_is_added_once_before_it_is_set_or_subscribed(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        added: set[str] = set()
        for flag, words in _commands(_bottom_run(lua, tmp_path, profile)):
            if flag == "--add":
                assert words[1] not in added
                added.add(words[1])
            if flag in {"--set", "--subscribe"}:
                assert words[0] in added, words[0]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_bar_is_at_the_bottom_of_every_display_at_the_configured_height(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        bar = _flag_properties(_commands(_bottom_run(lua, tmp_path, profile)), "--bar")

        assert bar["position"] == "bottom"
        assert bar["display"] == "all"
        assert bar["sticky"] == "on"
        assert bar["height"] == str(_profile_vars(profile)["devbox_bottom_bar_height"])

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_items_default_to_the_configured_font_without_icons(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        default = _flag_properties(_commands(_bottom_run(lua, tmp_path, profile)), "--default")

        assert default["label.font"] == _profile_vars(profile)["devbox_sketchybar_font"]
        assert default["icon.drawing"] == "off"

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_window_slot_starts_hidden_as_an_outlined_pill_with_a_capped_label(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        settings = _set_properties(_commands(_bottom_run(lua, tmp_path, profile)))
        height = int(cast("int", _profile_vars(profile)["devbox_bottom_bar_height"]))

        for window in WINDOWS:
            properties = settings[window]
            assert properties["drawing"] == "off", window
            assert properties["label.max_chars"] == "32", window
            assert properties["background.drawing"] == "on", window
            assert properties["background.border_width"] == "1", window
            assert properties["background.border_color"] == TRANSPARENT, window
            assert int(properties["background.height"]) < height, window

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_pub_and_privacy_items_start_hidden_and_alone_draw_an_icon(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        font = str(_profile_vars(profile)["devbox_sketchybar_font"])

        settings = _set_properties(_commands(_bottom_run(lua, tmp_path, profile)))

        for item in BOTTOM_RIGHT_ITEMS:
            assert settings[item]["drawing"] == "off", item
            assert settings[item]["icon.drawing"] == "on", item
            assert settings[item]["icon.font"] == font, item
        for item in PRIVACY_ITEMS:
            assert settings[item]["label.drawing"] == "off", item
        assert {
            n for n, props in settings.items() if any(k.startswith("icon.") for k in props)
        } == set(BOTTOM_RIGHT_ITEMS)

    def test_the_height_and_font_variables_reach_the_bar_the_pills_and_the_icons(
        self, lua: str, tmp_path: Path
    ) -> None:
        font = "Kirill's $HOME Mono:Bold:13.0"

        commands = _commands(
            _bottom_run(
                lua, tmp_path, "personal", devbox_bottom_bar_height=40, devbox_sketchybar_font=font
            )
        )
        settings = _set_properties(commands)

        assert _flag_properties(commands, "--bar")["height"] == "40"
        assert {settings[window]["background.height"] for window in WINDOWS} == {"34"}
        assert _flag_properties(commands, "--default")["label.font"] == font
        assert {settings[item]["icon.font"] for item in BOTTOM_RIGHT_ITEMS} == {font}

    def test_the_bottom_bar_height_is_independent_of_the_top_bar_height(
        self, lua: str, tmp_path: Path
    ) -> None:
        commands = _commands(
            _bottom_run(
                lua, tmp_path, "personal", devbox_bottom_bar_height=20, devbox_sketchybar_height=60
            )
        )

        assert _flag_properties(commands, "--bar")["height"] == "20"

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_only_the_window_slots_have_a_script_and_it_is_the_hover_outline(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_bottom_run(lua, tmp_path, profile))

        scripted = {
            (item, key)
            for item, props in _set_properties(commands).items()
            for key in props
            if "script" in key or "update_freq" in key
        }

        assert scripted == {(window, "script") for window in WINDOWS}
        assert not [key for key in _flag_properties(commands, "--default") if "script" in key]
        assert not [key for key in _flag_properties(commands, "--bar") if "script" in key]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_window_slots_subscribe_to_hover_only_because_hammerspoon_sets_the_click(
        self, lua: str, tmp_path: Path, profile: str
    ) -> None:
        commands = _commands(_bottom_run(lua, tmp_path, profile))

        assert _subscriptions(commands) == [
            (window, ["mouse.entered", "mouse.exited"]) for window in WINDOWS
        ]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    @pytest.mark.parametrize("sketchybar_rc", [1, 2, 127])
    def test_it_exits_non_zero_when_bottom_bar_fails(
        self, lua: str, tmp_path: Path, profile: str, sketchybar_rc: int
    ) -> None:
        text = _render(BOTTOM_TEMPLATE, profile)

        run = _run_rc(lua, tmp_path, text, sketchybar_rc=sketchybar_rc, binary="bottom_bar")

        assert len(run.calls) == 1
        assert run.returncode != 0

    def test_it_exits_non_zero_when_bottom_bar_is_not_installed(
        self, lua: str, tmp_path: Path
    ) -> None:
        text = _render(BOTTOM_TEMPLATE, "personal")

        run = _run_rc(lua, tmp_path, text, sketchybar_installed=False)

        assert run.calls == []
        assert run.returncode != 0


class TestBottomWindowScript:
    @pytest.fixture
    def script(self, lua: str, tmp_path: Path) -> str:
        commands = _commands(_bottom_run(lua, tmp_path / "rc", "personal"))
        return _item_script(commands, "win.5")

    @pytest.mark.parametrize("name", ["win.1", "win.5", "win.12"])
    @pytest.mark.parametrize(
        ("sender", "colour"), [("mouse.entered", ACCENT), ("mouse.exited", TRANSPARENT)]
    )
    def test_hover_animates_the_border_of_the_hovered_slot_through_the_bar_that_runs_it(
        self, script: str, tmp_path: Path, name: str, sender: str, colour: str
    ) -> None:
        fakes = _Fakes(tmp_path)

        returncode = fakes.run(script, sender=sender, name=name)

        assert returncode == 0
        assert fakes.bar_calls == [
            ["--animate", "tanh", "8", "--set", name, f"background.border_color={colour}"]
        ]

    @pytest.mark.parametrize("sender", ["mouse.scrolled", "mouse.clicked", "forced", ""])
    def test_any_other_event_does_nothing_and_in_particular_a_scroll_does_not_switch_workspaces(
        self, script: str, tmp_path: Path, sender: str
    ) -> None:
        fakes = _Fakes(tmp_path)

        returncode = fakes.run(script, sender=sender, delta="-1")

        assert returncode == 0
        assert (fakes.bar_calls, fakes.rift_calls) == ([], [])


class TestBottomRcAgreement:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_slot_count_in_the_rc_is_the_one_bar_bottom_fills(
        self, lua: str, run_lua: RunLua, tmp_path: Path, profile: str
    ) -> None:
        script = "local b = dofile(DATA.bottom)\nprint(encode(b.WINDOW_SLOTS))"
        slots = cast("int", run_lua(script, {"bottom": str(BOTTOM_LUA)}))
        text = _render(BOTTOM_TEMPLATE, profile)
        declared = [
            n for n, _ in _declared(_commands(_run_rc(lua, tmp_path, text, binary="bottom_bar")))
        ]

        assert re.search(rf"^local WINDOW_SLOTS = {slots}$", text, re.MULTILINE)
        assert [n for n in declared if n.startswith("win.")] == [
            f"win.{n}" for n in range(1, slots + 1)
        ]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_item_the_bottom_feed_sets_is_declared_and_every_declared_item_is_set(
        self, lua: str, run_lua: RunLua, tmp_path: Path, profile: str
    ) -> None:
        script = """
package.path = DATA.root .. "/?.lua"
local system = require("modules.bar_system")
local b = dofile(DATA.bottom)
local args = b.window_args({})
for _, arg in ipairs(system.privacy_args({})) do args[#args + 1] = arg end
for _, arg in ipairs(b.pub_args({ label = "x", level = "ok" })) do args[#args + 1] = arg end
print(encode(args))
"""
        data = {"root": str(HAMMERSPOON), "bottom": str(BOTTOM_LUA)}
        args = cast("list[str]", run_lua(script, data))
        driven = {args[i + 1] for i, arg in enumerate(args) if arg == "--set"}
        declared = {n for n, _ in _declared(_commands(_bottom_run(lua, tmp_path, profile)))}

        assert driven == declared

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_hover_colour_is_the_renderers_accent_and_the_bar_its_background(
        self, lua: str, run_lua: RunLua, tmp_path: Path, profile: str
    ) -> None:
        script = "local render = dofile(DATA.render)\nprint(encode(render.COLOURS))"
        colours = cast("dict[str, str]", run_lua(script, {"render": str(RENDER_LUA)}))
        commands = _commands(_bottom_run(lua, tmp_path, profile))
        hover = _item_script(commands, "win.1")

        assert f"c={colours['accent']} " in hover
        assert _flag_properties(commands, "--bar")["color"] == colours["bg"]
        assert _flag_properties(commands, "--default")["label.color"] == colours["fg"]


def _plist(home: str = HOME) -> Doc:
    env = Environment(
        undefined=StrictUndefined, autoescape=select_autoescape(default_for_string=False)
    )
    text = env.from_string(PLIST_TEMPLATE.read_text(encoding="utf-8")).render(
        ansible_facts={"env": {"HOME": home}}
    )
    return plistlib.loads(text.encode("utf-8"))


class TestBottomBarLaunchAgent:
    def test_it_is_a_valid_plist_that_needs_nothing_but_the_home_directory(self) -> None:
        assert isinstance(_plist(), dict)

    def test_the_label_is_the_service_every_launchctl_task_addresses(self) -> None:
        target = f"gui/{{{{ ansible_facts['user_uid'] }}}}/{AGENT_LABEL}"
        for fragment in ("check the LaunchAgent", "unload the old definition"):
            assert cast("list[str]", _bottom_args(fragment)["argv"])[-1] == target, fragment
        plist_path = str(_bottom_args("install the LaunchAgent")["dest"])

        assert _plist()["Label"] == AGENT_LABEL
        assert plist_path.endswith(f"/{AGENT_LABEL}.plist")
        assert (
            cast("list[str]", _bottom_args("bootstrap the LaunchAgent")["argv"])[-1] == plist_path
        )

    def test_it_runs_the_bottom_bar_symlink_the_tasks_create_and_nothing_else(self) -> None:
        link = str(_bottom_args("link the instance name")["path"])
        rendered = link.replace("{{ devbox_paths.dotfiles_root_dir }}", HOME)

        assert _plist()["ProgramArguments"] == [f"{HOME}/.local/bin/bottom_bar"]
        assert rendered == f"{HOME}/.local/bin/bottom_bar"

    def test_a_home_with_a_space_stays_one_program_path(self) -> None:
        assert _plist("/Users/Test User")["ProgramArguments"] == [
            "/Users/Test User/.local/bin/bottom_bar"
        ]

    def test_the_path_lets_the_rc_and_the_item_scripts_find_bottom_bar_and_lua(self) -> None:
        path = cast("dict[str, str]", _plist()["EnvironmentVariables"])["PATH"].split(":")

        assert path[0] == f"{HOME}/.local/bin"
        assert "/opt/homebrew/bin" in path
        assert {"/usr/bin", "/bin"} <= set(path)
        assert path.index(f"{HOME}/.local/bin") < path.index("/opt/homebrew/bin")

    def test_it_is_kept_running_from_login_in_a_gui_session_only(self) -> None:
        plist = _plist()

        assert plist["RunAtLoad"] is True
        assert plist["KeepAlive"] is True
        assert plist["LimitLoadToSessionType"] == "Aqua"
        assert plist["ProcessType"] == "Interactive"

    def test_a_crash_loop_is_throttled(self) -> None:
        throttle = _plist()["ThrottleInterval"]

        assert isinstance(throttle, int)
        assert throttle >= 5

    def test_stderr_goes_to_a_log_under_the_users_library(self) -> None:
        assert _plist()["StandardErrorPath"] == f"{HOME}/Library/Logs/bottom-bar.log"

    def test_the_locale_is_utf8_because_window_titles_are_not_ascii(self) -> None:
        env = cast("dict[str, str]", _plist()["EnvironmentVariables"])

        assert env["LANG"].endswith(".UTF-8")


def _bottom_context(**overrides: object) -> dict[str, object]:
    return {
        "dev_mode": False,
        "ansible_check_mode": False,
        "devbox_bottom_bar_config": {"changed": False},
        "devbox_bottom_bar_plist": {"changed": False},
        "devbox_bottom_bar_status": {"rc": 0},
        **overrides,
    }


def _ran(**overrides: object) -> list[str]:
    context = _bottom_context(**overrides)
    return [str(task["name"]) for task in _bottom_tasks() if _holds(task, **context)]


def _fragment_ran(fragment: str, **overrides: object) -> bool:
    return any(fragment in name for name in _ran(**overrides))


class TestBottomBarTasks:
    def test_the_config_and_symlink_directories_exist_before_anything_is_written_into_them(
        self,
    ) -> None:
        args = _bottom_args("ensure the config and symlink directories")
        task = _bottom("ensure the config and symlink directories")

        assert args["state"] == "directory"
        assert args["mode"] == "0755"
        assert args["path"] == "{{ devbox_paths.dotfiles_root_dir }}/{{ item }}"
        assert task["loop"] == [".config/bottom_bar", ".local/bin"]

    def test_the_config_lands_executable_as_the_instances_rc_under_the_instance_directory(
        self,
    ) -> None:
        args = _bottom_args("write the config")

        assert args["mode"] == "0755"
        assert args["dest"] == (
            "{{ devbox_paths.dotfiles_root_dir }}/.config/bottom_bar/sketchybarrc"
        )

    def test_the_template_source_exists_under_the_roles_templates(self) -> None:
        src = str(_bottom_args("write the config")["src"])

        assert src == "darwin/.config/bottom_bar/sketchybarrc.j2"
        assert (ROLE / "templates" / src).is_file()
        assert (ROLE / "templates" / src) == BOTTOM_TEMPLATE

    def test_the_plist_source_exists_under_the_roles_templates(self) -> None:
        src = str(_bottom_args("install the LaunchAgent")["src"])

        assert src == "darwin/Library/LaunchAgents/local.bottom-bar.plist.j2"
        assert (ROLE / "templates" / src) == PLIST_TEMPLATE
        assert PLIST_TEMPLATE.is_file()

    def test_the_instance_name_is_a_symlink_to_the_homebrew_sketchybar_binary(self) -> None:
        args = _bottom_args("link the instance name")

        assert args["state"] == "link"
        assert args["src"] == "/opt/homebrew/bin/sketchybar"
        assert args["path"] == "{{ devbox_paths.dotfiles_root_dir }}/.local/bin/bottom_bar"
        assert args["force"] is True

    @pytest.mark.parametrize("dev_mode", [False, True])
    def test_the_symlink_is_created_unconditionally_in_dev_mode_too(
        self, *, dev_mode: bool
    ) -> None:
        assert _conditions(_bottom("link the instance name")) == []
        assert _fragment_ran("link the instance name", dev_mode=dev_mode)

    def test_no_bottom_bar_task_removes_anything(self) -> None:
        states = {
            str(task["name"]): cast("dict[str, object]", task[_module_of(task)]).get("state")
            for task in _bottom_tasks()
        }

        assert "absent" not in states.values()
        assert not [name for name in states if "remove" in name]

    def test_no_bottom_bar_task_depends_on_a_window_manager_choice(self) -> None:
        for task in _bottom_tasks():
            assert "devbox_wm" not in json.dumps(task), task["name"]

    @pytest.mark.parametrize("dev_mode", [False, True])
    def test_the_directories_and_the_config_are_written_in_either_mode(
        self, *, dev_mode: bool
    ) -> None:
        for fragment in ("ensure the config and symlink directories", "write the config"):
            assert _fragment_ran(fragment, dev_mode=dev_mode), fragment

    @pytest.mark.parametrize(
        ("dev_mode", "runs"),
        [
            (False, True),
            ("false", True),
            ("no", True),
            (True, False),
            ("true", False),
            ("True", False),
            ("yes", False),
        ],
    )
    def test_the_agent_status_is_read_outside_dev_mode_only(
        self, *, dev_mode: object, runs: bool
    ) -> None:
        assert _fragment_ran("check the LaunchAgent", dev_mode=dev_mode) is runs

    def test_the_agent_status_check_is_a_read_that_never_changes_or_fails_and_runs_in_check_mode(
        self,
    ) -> None:
        task = _bottom("check the LaunchAgent")

        assert task["changed_when"] is False
        assert task["failed_when"] is False
        assert task["check_mode"] is False
        assert task["register"] == "devbox_bottom_bar_status"
        argv = cast("list[str]", _bottom_args("check the LaunchAgent")["argv"])
        assert argv[:2] == ["/bin/launchctl", "print"]
        assert argv[2] == f"gui/{{{{ ansible_facts['user_uid'] }}}}/{AGENT_LABEL}"

    def test_in_dev_mode_only_the_files_under_the_dotfiles_root_are_touched_and_no_result_is_read(
        self,
    ) -> None:
        context = {"dev_mode": True, "ansible_check_mode": False}

        ran = [str(task["name"]) for task in _bottom_tasks() if _holds(task, **context)]

        assert len(ran) == 3
        for fragment in (
            "ensure the config and symlink directories",
            "write the config",
            "link the instance name",
        ):
            assert [name for name in ran if fragment in name], fragment

    @pytest.mark.parametrize(("dev_mode", "installed"), [(False, True), (True, False)])
    def test_the_plist_is_installed_outside_dev_mode_only(
        self, *, dev_mode: bool, installed: bool
    ) -> None:
        ran = _fragment_ran("install the LaunchAgent", dev_mode=dev_mode)

        assert ran is installed

    @pytest.mark.parametrize(
        "fragment",
        ["ensure the LaunchAgent and log directories", "install the LaunchAgent"],
    )
    def test_the_agent_block_is_gated_on_dev_mode_alone(self, fragment: str) -> None:
        assert _conditions(_bottom(fragment)) == ["not (dev_mode | default(false) | bool)"]

    def test_the_plist_is_written_to_the_launch_agents_directory_readable_but_not_group_writable(
        self,
    ) -> None:
        args = _bottom_args("install the LaunchAgent")

        assert args["dest"] == (
            "{{ ansible_facts['env']['HOME'] }}/Library/LaunchAgents/local.bottom-bar.plist"
        )
        assert args["mode"] == "0644"
        assert _bottom("install the LaunchAgent")["register"] == "devbox_bottom_bar_plist"

    @pytest.mark.parametrize(
        ("dev_mode", "check_mode", "plist_changed", "rc"),
        list(itertools.product([False, True], [False, True], [False, True], [0, 113])),
    )
    def test_a_changed_plist_unloads_the_loaded_agent_before_it_is_bootstrapped_again(
        self, *, dev_mode: bool, check_mode: bool, plist_changed: bool, rc: int
    ) -> None:
        ran = _fragment_ran(
            "unload the old definition",
            dev_mode=dev_mode,
            ansible_check_mode=check_mode,
            devbox_bottom_bar_plist={"changed": plist_changed},
            devbox_bottom_bar_status={"rc": rc},
        )

        assert ran is (not dev_mode and not check_mode and plist_changed and rc == 0)

    @pytest.mark.parametrize(
        ("dev_mode", "check_mode", "plist_changed", "rc"),
        list(itertools.product([False, True], [False, True], [False, True], [0, 113])),
    )
    def test_the_agent_is_bootstrapped_when_its_plist_changed_or_it_is_not_loaded(
        self, *, dev_mode: bool, check_mode: bool, plist_changed: bool, rc: int
    ) -> None:
        ran = _fragment_ran(
            "bootstrap the LaunchAgent",
            dev_mode=dev_mode,
            ansible_check_mode=check_mode,
            devbox_bottom_bar_plist={"changed": plist_changed},
            devbox_bottom_bar_status={"rc": rc},
        )

        assert ran is (not dev_mode and not check_mode and (plist_changed or rc != 0))

    @pytest.mark.parametrize(
        ("dev_mode", "check_mode", "config_changed", "plist_changed", "rc"),
        list(
            itertools.product([False, True], [False, True], [False, True], [False, True], [0, 113])
        ),
    )
    def test_the_bar_is_reloaded_only_for_a_changed_config_on_an_already_running_unchanged_agent(
        self,
        *,
        dev_mode: bool,
        check_mode: bool,
        config_changed: bool,
        plist_changed: bool,
        rc: int,
    ) -> None:
        ran = _fragment_ran(
            "reload the changed config",
            dev_mode=dev_mode,
            ansible_check_mode=check_mode,
            devbox_bottom_bar_config={"changed": config_changed},
            devbox_bottom_bar_plist={"changed": plist_changed},
            devbox_bottom_bar_status={"rc": rc},
        )

        assert ran is (
            not dev_mode and not check_mode and config_changed and not plist_changed and rc == 0
        )

    def test_the_reload_command_is_bottom_bar_reload_not_the_top_bars(self) -> None:
        task = _bottom("reload the changed config")

        assert _bottom_args("reload the changed config")["argv"] == [
            "{{ ansible_facts['env']['HOME'] }}/.local/bin/bottom_bar",
            "--reload",
        ]
        assert task["changed_when"] is True

    def test_the_bootstrap_loads_the_installed_plist_into_the_users_gui_domain(self) -> None:
        argv = cast("list[str]", _bottom_args("bootstrap the LaunchAgent")["argv"])

        assert argv == [
            "/bin/launchctl",
            "bootstrap",
            "gui/{{ ansible_facts['user_uid'] }}",
            "{{ ansible_facts['env']['HOME'] }}/Library/LaunchAgents/local.bottom-bar.plist",
        ]

    def test_the_unload_after_a_plist_change_boots_out_the_agents_service_target(self) -> None:
        assert _bottom_args("unload the old definition")["argv"] == [
            "/bin/launchctl",
            "bootout",
            f"gui/{{{{ ansible_facts['user_uid'] }}}}/{AGENT_LABEL}",
        ]

    def test_that_unload_is_the_only_bootout_so_a_running_agent_is_never_stopped_otherwise(
        self,
    ) -> None:
        bootouts = [
            str(task["name"])
            for task in _bottom_tasks()
            if "bootout" in cast("dict[str, list[str]]", task.get(COMMAND, {})).get("argv", [])
        ]

        assert len(bootouts) == 1
        assert "unload the old definition" in bootouts[0]

    @pytest.mark.parametrize(
        ("context", "expected"),
        [
            pytest.param(
                {
                    "devbox_bottom_bar_config": {"changed": True},
                    "devbox_bottom_bar_plist": {"changed": True},
                    "devbox_bottom_bar_status": {"rc": 113},
                },
                ["install the LaunchAgent", "bootstrap the LaunchAgent"],
                id="first-run",
            ),
            pytest.param({}, ["install the LaunchAgent"], id="nothing-changed"),
            pytest.param(
                {"devbox_bottom_bar_config": {"changed": True}},
                ["install the LaunchAgent", "reload the changed config"],
                id="config-changed-agent-running",
            ),
            pytest.param(
                {
                    "devbox_bottom_bar_config": {"changed": True},
                    "devbox_bottom_bar_plist": {"changed": True},
                },
                [
                    "install the LaunchAgent",
                    "unload the old definition",
                    "bootstrap the LaunchAgent",
                ],
                id="plist-changed-agent-running",
            ),
            pytest.param(
                {"devbox_bottom_bar_status": {"rc": 113}},
                ["install the LaunchAgent", "bootstrap the LaunchAgent"],
                id="agent-stopped-by-hand",
            ),
        ],
    )
    def test_the_agent_steps_that_run_are_these_in_order(
        self, context: dict[str, object], expected: list[str]
    ) -> None:
        agent_steps = (
            "install the LaunchAgent",
            "unload the old definition",
            "bootstrap the LaunchAgent",
            "reload the changed config",
        )

        ran = _ran(**context)

        assert [
            fragment for name in ran for fragment in agent_steps if fragment in name
        ] == expected

    def test_the_launch_agents_and_log_directories_are_ensured_outside_dev_mode_only(self) -> None:
        task = _bottom("ensure the LaunchAgent and log directories")
        args = _bottom_args("ensure the LaunchAgent and log directories")

        assert args["state"] == "directory"
        assert args["mode"] == "0755"
        assert args["path"] == "{{ ansible_facts['env']['HOME'] }}/Library/{{ item }}"
        assert task["loop"] == ["LaunchAgents", "Logs"]
        for dev_mode, runs in [(False, True), (True, False)]:
            ran = _fragment_ran("ensure the LaunchAgent and log directories", dev_mode=dev_mode)
            assert ran is runs, dev_mode

    def test_the_ensured_directories_are_where_the_plist_and_its_log_go(self) -> None:
        ensured = cast("list[str]", _bottom("ensure the LaunchAgent and log directories")["loop"])
        plist_dest = str(_bottom_args("install the LaunchAgent")["dest"])
        log = str(_plist()["StandardErrorPath"])

        assert Path(plist_dest).parent.name in ensured
        assert Path(log).parent.name in ensured
        assert Path(log).parent.parent == Path(HOME) / "Library"

    def test_the_steps_are_ordered_so_each_input_exists_when_it_is_used(self) -> None:
        names = [str(task["name"]) for task in _bottom_tasks()]

        def at(fragment: str, nth: int = 0) -> int:
            return [i for i, name in enumerate(names) if fragment in name][nth]

        assert at("ensure the config and symlink directories") < at("write the config")
        assert at("write the config") < at("link the instance name")
        assert at("link the instance name") < at("check the LaunchAgent")
        assert at("check the LaunchAgent") < at("ensure the LaunchAgent and log directories")
        assert at("ensure the LaunchAgent and log directories") < at("install the LaunchAgent")
        assert at("install the LaunchAgent") < at("unload the old definition")
        assert at("unload the old definition") < at("bootstrap the LaunchAgent")
        assert at("bootstrap the LaunchAgent") < at("reload the changed config")

    def test_the_bottom_bar_tasks_use_the_registered_names_the_conditions_read(self) -> None:
        registers = {str(task["register"]) for task in _bottom_tasks() if "register" in task}
        conditions = " ".join(c for task in _bottom_tasks() for c in _conditions(task))

        assert registers == {
            "devbox_bottom_bar_config",
            "devbox_bottom_bar_status",
            "devbox_bottom_bar_plist",
        }
        for name in registers - {"devbox_bottom_bar_config"}:
            assert name in conditions
        assert "devbox_bottom_bar_config" in conditions
