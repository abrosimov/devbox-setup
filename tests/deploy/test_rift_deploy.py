"""Static contract of the Rift window manager deployment.

Four artefacts have to agree: the pinned release in devbox_packages.rift, the Rift
config template, the local.rift LaunchAgent, and tasks/darwin/configure_window_manager.yml
and the retirement of AeroSpace, which this repository no longer manages. Nothing
here starts a process: templates are rendered under StrictUndefined with Ansible's trim_blocks, task
files are loaded as YAML, and their `when` conditions and `set_fact` expressions are
evaluated in file order against modelled machine states, so a gate that is spelled
differently but behaves the same still passes. A block's rescue is never simulated; it
is checked statically.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import json
import plistlib
import posixpath
import re
import tomllib
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Final, cast

import pytest
import yaml
from jinja2 import Environment, StrictUndefined, select_autoescape

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

REPO_ROOT = Path(__file__).resolve().parents[2]
ROLE = REPO_ROOT / "roles/devbox"
DEFAULTS_DIR = ROLE / "defaults/main"
PROFILES_DIR = REPO_ROOT / "profiles"
WM_TASKS = ROLE / "tasks/darwin/configure_window_manager.yml"
CONFIG_TEMPLATE = ROLE / "templates/darwin/.config/rift/config.toml.j2"
PLIST_TEMPLATE = ROLE / "templates/darwin/Library/LaunchAgents/local.rift.plist.j2"
HANDLERS = ROLE / "handlers/main.yml"
INSTALL_CONFIGS = ROLE / "tasks/install_configs.yml"
APPLY_CONFIGS = ROLE / "tasks/apply_configs.yml"
MAIN_DARWIN = ROLE / "tasks/main_darwin.yml"

PROFILE_NAMES: Final = ("personal", "work")
HOME: Final = "/Users/tester"
USER_UID: Final = 501
SERVICE_LABEL: Final = "local.rift"
INSTALL_BLOCK: Final = "download, verify and install the pinned Rift"
ROLLBACK_BLOCK: Final = "roll back a config Rift rejected"
SWITCH_BLOCK: Final = "Window manager — start Rift"
RETIRE_BLOCK: Final = "Window manager — retire AeroSpace"
AEROSPACE_APP: Final = "/Applications/AeroSpace.app"
AEROSPACE_CONFIG: Final = """\
config-version = 2

# start-at-login = true is what the baseline ships with
start-at-login = true

default-root-container-layout = 'tiles'
"""
NEW_KITTY_WINDOW_BINDING: Final = "Meta + Shift + Enter"
KITTY_EXECUTABLE: Final = "/Applications/kitty.app/Contents/MacOS/kitty"
ZEN_BINDING: Final = "super + Shift + B"
_SIDE: Final = r"(?:l|r|left|right)?"
MODIFIER_FAMILIES: Final = {
    "ctrl": re.compile(rf"{_SIDE}(?:ctrl|control){_SIDE}"),
    "alt": re.compile(rf"{_SIDE}(?:alt|option|opt){_SIDE}"),
    "meta": re.compile(rf"{_SIDE}(?:meta|cmd|command){_SIDE}"),
    "shift": re.compile(rf"{_SIDE}shift{_SIDE}"),
}
JOIN_WINDOW_KEYS: Final = {
    "J": "left",
    "I": "up",
    "L": "right",
    "Comma": "down",
    "S": "left",
    "E": "up",
    "F": "right",
    "C": "down",
}

Doc = dict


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


_DEFAULTS: Final = _role_defaults()
_PIN: Final = _DEFAULTS["devbox_packages"]["rift"]
_WM_TASKS: Final = _task_list(WM_TASKS)
_ASSET_NAME: Final = _PIN["asset"].replace("{version}", _PIN["version"])
_RELEASE_SHA256: Final = hashlib.sha256(b"the archive GitHub reports a digest for").hexdigest()
_RELEASE_ASSET: Final = {
    "name": _ASSET_NAME,
    "browser_download_url": f"https://downloads.example.test/assets/4242/{_ASSET_NAME}",
    "digest": f"sha256:{_RELEASE_SHA256}",
}


def _to_bool(value: object) -> bool:
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1", "on"}
    return bool(value)


def _regex_replace(value: str, pattern: str, replacement: str) -> str:
    return re.sub(pattern, replacement, value)


def _render_env() -> Environment:
    """Ansible's template module: trim_blocks on, trailing newline kept."""
    env = Environment(
        undefined=StrictUndefined,
        trim_blocks=True,
        keep_trailing_newline=True,
        autoescape=select_autoescape(default_for_string=False),
    )
    filters = cast("dict[str, Callable[..., object]]", env.filters)
    filters["dirname"] = posixpath.dirname
    filters["regex_replace"] = _regex_replace
    return env


def _match_test(value: object, pattern: str) -> bool:
    return re.match(pattern, str(value)) is not None


def _skipped_test(result: Doc) -> bool:
    return bool(result.get("skipped"))


def _b64decode_filter(value: str) -> str:
    return base64.b64decode(value).decode("utf-8")


def _logic_env() -> Environment:
    env = _render_env()
    tests = cast("dict[str, Callable[..., object]]", env.tests)
    filters = cast("dict[str, Callable[..., object]]", env.filters)
    tests["match"] = _match_test
    tests["skipped"] = _skipped_test
    filters["bool"] = _to_bool
    filters["b64decode"] = _b64decode_filter
    filters["from_json"] = json.loads
    return env


def _render_config(profile: str = "personal", **overrides: object) -> str:
    template = _render_env().from_string(CONFIG_TEMPLATE.read_text(encoding="utf-8"))
    facts = {"ansible_facts": {"env": {"HOME": HOME}}}
    return template.render(**{**facts, **_profile_vars(profile), **overrides})


def _config(profile: str = "personal", **overrides: object) -> Doc:
    return tomllib.loads(_render_config(profile, **overrides))


def _binding_tables(config: Doc) -> dict[str, Doc]:
    modes = {f"binding_modes.{mode}": table for mode, table in config["binding_modes"].items()}
    return {"keys": config["keys"], **modes}


def _modifiers(binding: str) -> list[str]:
    return [part.strip() for part in binding.split(" + ")][:-1]


def _modifier_family(name: str) -> str | None:
    lowered = name.strip().lower()
    return next(
        (family for family, spelling in MODIFIER_FAMILIES.items() if spelling.fullmatch(lowered)),
        None,
    )


def _super_families(combination: str) -> frozenset[str]:
    families = {_modifier_family(part): part for part in combination.split("+")}

    assert None not in families, f"unrecognised modifier in super = {combination!r}"
    return frozenset(cast("str", family) for family in families)


def _super_collisions(config: Doc) -> list[str]:
    reserved = _super_families(config["modifier_combinations"]["super"])
    return [
        f"[{table}] {binding}"
        for table, bindings in _binding_tables(config).items()
        for binding in bindings
        if reserved & {_modifier_family(m) for m in _modifiers(binding)}
    ]


def _canonical(binding: str) -> tuple[tuple[str, ...], str]:
    parts = [part.strip().lower() for part in binding.split(" + ")]
    return tuple(sorted(parts[:-1])), parts[-1]


def _action_targets(action: object) -> Iterator[str]:
    if isinstance(action, dict):
        if "binding_mode" in action:
            yield action["binding_mode"]
        for value in action.values():
            yield from _action_targets(value)
    elif isinstance(action, list):
        for item in action:
            yield from _action_targets(item)


class TestConfigTemplate:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_renders_and_parses_for_every_profile(self, profile: str) -> None:
        config = _config(profile)

        assert {
            "settings",
            "virtual_workspaces",
            "modifier_combinations",
            "keys",
            "binding_modes",
        } <= set(config)

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_hot_reload_is_off_so_the_playbook_owns_reloading(self, profile: str) -> None:
        assert _config(profile)["settings"]["hot_reload"] is False

    def test_global_workspace_mode_with_nine_workspaces(self) -> None:
        workspaces = _config()["virtual_workspaces"]

        assert workspaces["mode"] == "global"
        assert workspaces["enabled"] is True
        assert workspaces["default_workspace_count"] == 9

    def test_workspace_names_are_one_to_nine(self) -> None:
        names = _config()["virtual_workspaces"]["workspace_names"]

        assert names == [str(n) for n in range(1, 10)]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_workspace_has_exactly_one_master_stack_rule(self, profile: str) -> None:
        rules = _config(profile)["virtual_workspaces"]["workspace_rules"]

        assert [rule["workspace"] for rule in rules] == list(range(9))
        assert {rule["layout"] for rule in rules} == {"master_stack"}
        assert all(set(rule) == {"workspace", "layout", "display"} for rule in rules)

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_rule_display_lists_follow_the_main_and_side_variables(self, profile: str) -> None:
        variables = _profile_vars(profile)
        rules = _config(profile)["virtual_workspaces"]["workspace_rules"]

        assert [rule["display"] for rule in rules[:5]] == [
            variables["devbox_rift_display_main"]
        ] * 5
        assert [rule["display"] for rule in rules[5:]] == [
            variables["devbox_rift_display_side"]
        ] * 4

    def test_display_variables_are_not_swapped_or_shifted_at_the_boundary(self) -> None:
        rules = _config(
            devbox_rift_display_main=["MAIN-A", "MAIN-B"],
            devbox_rift_display_side=["SIDE-A"],
        )["virtual_workspaces"]["workspace_rules"]

        assert [rule["display"] for rule in rules] == [["MAIN-A", "MAIN-B"]] * 5 + [["SIDE-A"]] * 4

    def test_display_names_with_spaces_apostrophes_and_accents_survive(self) -> None:
        names = ["Kirill's Studio Display", "LG UltraFine 5K", "Écran"]
        rules = _config(devbox_rift_display_main=names)["virtual_workspaces"]["workspace_rules"]

        assert rules[0]["display"] == names

    def test_app_activation_never_switches_the_workspace(self) -> None:
        assert _config()["settings"]["auto_switch_workspace_on_activation"] is False

    def test_zen_is_placed_on_the_first_workspace_and_focused(self) -> None:
        rules = _config()["virtual_workspaces"]["app_rules"]

        assert rules[0] == {"app_id": "app.zen-browser.zen", "workspace": 0, "focus": True}

    @pytest.mark.parametrize(
        ("profile", "expected"),
        [
            (
                "personal",
                [
                    {"app_id": "com.anthropic.claudefordesktop", "workspace": 3},
                    {"app_id": "com.openai.codex", "workspace": 4},
                ],
            ),
            (
                "work",
                [
                    {"app_id": "com.anthropic.claudefordesktop", "workspace": 5},
                    {"app_id": "com.openai.codex", "workspace": 6},
                ],
            ),
        ],
    )
    def test_each_profile_pins_the_ai_desktop_apps_without_focus_or_floating(
        self, profile: str, expected: list[Doc]
    ) -> None:
        rules = _config(profile)["virtual_workspaces"]["app_rules"]

        assert rules[1 : 1 + len(expected)] == expected

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_pinned_rules_sit_between_the_zen_rule_and_the_floating_rules(
        self, profile: str
    ) -> None:
        variables = _profile_vars(profile)
        pinned = variables["devbox_rift_app_workspaces"]
        floating_apps = variables["devbox_rift_floating_apps"]
        rules = _config(profile)["virtual_workspaces"]["app_rules"]
        after_pins = 1 + len(pinned)

        assert len(pinned) == 2
        assert rules[0] == {"app_id": "app.zen-browser.zen", "workspace": 0, "focus": True}
        assert [r["app_id"] for r in rules[1:after_pins]] == [p["app_id"] for p in pinned]
        assert [r["app_id"] for r in rules[after_pins : after_pins + len(floating_apps)]] == (
            floating_apps
        )
        assert all(r.get("floating") is True for r in rules[after_pins:])
        assert all("floating" not in r and "focus" not in r for r in rules[1:after_pins])

    @pytest.mark.parametrize(("bar_workspace", "rift_workspace"), [(1, 0), (2, 1), (5, 4), (9, 8)])
    def test_the_bar_workspace_number_is_converted_to_rifts_zero_based_index(
        self, bar_workspace: int, rift_workspace: int
    ) -> None:
        pins = [{"app_id": "app.example", "workspace": bar_workspace}]
        rules = _config(devbox_rift_app_workspaces=pins)["virtual_workspaces"]["app_rules"]

        assert rules[1] == {"app_id": "app.example", "workspace": rift_workspace}

    def test_an_app_id_with_quotes_and_backslashes_survives_rendering(self) -> None:
        app_id = 'com.example."quoted"\\app'
        pins = [{"app_id": app_id, "workspace": 2}]
        rules = _config(devbox_rift_app_workspaces=pins)["virtual_workspaces"]["app_rules"]

        assert rules[1] == {"app_id": app_id, "workspace": 1}

    def test_no_pinned_apps_add_no_rules(self) -> None:
        rules = _config(devbox_rift_app_workspaces=[])["virtual_workspaces"]["app_rules"]

        assert rules[1]["app_id"] == _DEFAULTS["devbox_rift_floating_apps"][0]
        assert len(rules) == (
            1
            + len(_DEFAULTS["devbox_rift_floating_apps"])
            + len(_DEFAULTS["devbox_rift_floating_windows"])
        )

    def test_each_floating_app_gets_one_floating_rule_after_zen(self) -> None:
        rules = _config(devbox_rift_app_workspaces=[])["virtual_workspaces"]["app_rules"]

        assert rules[1:4] == [
            {"app_id": "com.apple.SystemProfiler", "floating": True},
            {"app_id": "com.apple.systempreferences", "floating": True},
            {"app_id": "com.amazonaws.acvc.osx", "floating": True},
        ]
        assert [r["app_id"] for r in rules[1:4]] == _DEFAULTS["devbox_rift_floating_apps"]

    def test_the_zen_settings_window_floats_by_its_exact_title(self) -> None:
        rules = _config(devbox_rift_app_workspaces=[])["virtual_workspaces"]["app_rules"]

        assert rules[4:] == [
            {"app_id": "app.zen-browser.zen", "title_regex": "^Settings$", "floating": True},
        ]
        assert rules[4:] == [
            {**window, "floating": True} for window in _DEFAULTS["devbox_rift_floating_windows"]
        ]

    def test_a_title_regex_with_backslashes_and_quotes_survives_rendering(self) -> None:
        pattern = r'^Settings \(\d+\) "x"$'
        windows = [{"app_id": "app.example", "title_regex": pattern}]
        rules = _config(devbox_rift_floating_windows=windows)["virtual_workspaces"]["app_rules"]

        assert rules[-1] == {"app_id": "app.example", "title_regex": pattern, "floating": True}

    def test_empty_floating_lists_leave_only_the_zen_and_pinned_rules(self) -> None:
        rules = _config(devbox_rift_floating_apps=[], devbox_rift_floating_windows=[])[
            "virtual_workspaces"
        ]["app_rules"]

        assert rules == [
            {"app_id": "app.zen-browser.zen", "workspace": 0, "focus": True},
            {"app_id": "com.anthropic.claudefordesktop", "workspace": 3},
            {"app_id": "com.openai.codex", "workspace": 4},
        ]

    def test_empty_pinned_and_floating_lists_leave_only_the_zen_rule(self) -> None:
        rules = _config(
            devbox_rift_app_workspaces=[],
            devbox_rift_floating_apps=[],
            devbox_rift_floating_windows=[],
        )["virtual_workspaces"]["app_rules"]

        assert rules == [{"app_id": "app.zen-browser.zen", "workspace": 0, "focus": True}]

    def test_super_shift_b_launches_zen_through_open_with_safe_mode_key_disabled(self) -> None:
        keys = _config()["keys"]

        assert keys[ZEN_BINDING] == {
            "exec": ["/usr/bin/open", "--env", "MOZ_DISABLE_SAFE_MODE_KEY=1", "-a", "Zen"]
        }

    def test_the_zen_launcher_hands_the_variable_to_the_app_not_to_open_itself(self) -> None:
        argv = _config()["keys"][ZEN_BINDING]["exec"]

        assert argv[0] == "/usr/bin/open"
        assert argv[argv.index("--env") + 1] == "MOZ_DISABLE_SAFE_MODE_KEY=1"
        assert argv.index("--env") < argv.index("-a")
        assert argv[argv.index("-a") + 1] == "Zen"
        assert "--args" not in argv

    def test_cmd_shift_enter_opens_a_new_kitty_os_window_in_the_single_instance(self) -> None:
        keys = _config()["keys"]

        assert keys[NEW_KITTY_WINDOW_BINDING] == {
            "exec": [KITTY_EXECUTABLE, "--single-instance", "--directory", HOME]
        }

    @pytest.mark.parametrize("home", ["/Users/tester", "/Users/Test User", "/Users/Zoë Müller"])
    def test_cmd_shift_enter_starts_kitty_in_the_rendered_home_as_one_argument(
        self, home: str
    ) -> None:
        argv = _config(ansible_facts={"env": {"HOME": home}})["keys"][NEW_KITTY_WINDOW_BINDING][
            "exec"
        ]

        assert argv[argv.index("--directory") + 1] == home
        assert argv[0] == KITTY_EXECUTABLE
        assert "--single-instance" in argv
        assert len(argv) == 4

    def test_cmd_shift_enter_is_defined_among_the_keys_ahead_of_the_binding_modes(self) -> None:
        text = _render_config()
        header = text.index("[binding_modes.")

        assert text.index(f'"{NEW_KITTY_WINDOW_BINDING}"') < header
        assert all(
            NEW_KITTY_WINDOW_BINDING not in table for table in _config()["binding_modes"].values()
        )

    def test_auto_focus_blacklist_is_not_rendered(self) -> None:
        assert "auto_focus_blacklist" not in _config()["settings"]

    def test_default_super_is_control_plus_option(self) -> None:
        assert _DEFAULTS["devbox_rift_super"] == "Ctrl + Alt"
        assert _config()["modifier_combinations"] == {"super": "Ctrl + Alt"}
        assert _super_families(_DEFAULTS["devbox_rift_super"]) == {"ctrl", "alt"}

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_no_profile_overrides_the_super_modifier(self, profile: str) -> None:
        assert _profile_vars(profile)["devbox_rift_super"] == "Ctrl + Alt"

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_keys_binding_starts_with_super_except_cmd_shift_enter(
        self, profile: str
    ) -> None:
        offenders = [
            binding for binding in _config(profile)["keys"] if _modifiers(binding)[:1] != ["super"]
        ]

        assert offenders == [NEW_KITTY_WINDOW_BINDING]

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_every_binding_mode_is_entered_from_keys_and_exits_to_default(
        self, profile: str
    ) -> None:
        config = _config(profile)
        entered = {t for action in config["keys"].values() for t in _action_targets(action)}

        assert config["binding_modes"]
        for mode, bindings in config["binding_modes"].items():
            exits = [
                b for b, action in bindings.items() if "default" in set(_action_targets(action))
            ]

            assert mode in entered, mode
            assert exits, mode

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_no_binding_repeats_a_modifier_super_already_holds(self, profile: str) -> None:
        assert _super_collisions(_config(profile)) == []

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_no_binding_uses_a_literal_ctrl_or_alt_in_any_spelling(self, profile: str) -> None:
        tables = _binding_tables(_config(profile))

        offenders = [
            f"[{table}] {binding}"
            for table, bindings in tables.items()
            for binding in bindings
            if {"ctrl", "alt"} & {_modifier_family(m) for m in _modifiers(binding)}
        ]

        assert _super_families(_DEFAULTS["devbox_rift_super"]) == {"ctrl", "alt"}
        assert offenders == []

    def test_shift_and_meta_are_the_only_modifiers_the_two_layers_add_to_super(self) -> None:
        keys = _config()["keys"]

        added = {
            family
            for binding in keys
            for part in _modifiers(binding)
            if (family := _modifier_family(part)) is not None
        }

        assert added == {"shift", "meta"}

    @pytest.mark.parametrize(
        "spelling",
        [
            "Ctrl",
            "ctrl",
            "CTRL",
            "Control",
            "CtrlLeft",
            "CtrlRight",
            "LCtrl",
            "RCtrl",
            "LeftCtrl",
            "RightControl",
            "ControlLeft",
            "Alt",
            "alt",
            "ALT",
            "Option",
            "Opt",
            "AltLeft",
            "AltRight",
            "LAlt",
            "RAlt",
            "LeftOption",
            "RightOpt",
            "OptionLeft",
        ],
    )
    def test_a_literal_ctrl_or_alt_next_to_a_ctrl_alt_super_is_detected(
        self, spelling: str
    ) -> None:
        config: Doc = {
            "modifier_combinations": {"super": "Ctrl + Alt"},
            "keys": {f"super + {spelling} + J": {"join_window": "left"}},
            "binding_modes": {},
        }

        assert _super_collisions(config) == [f"[keys] super + {spelling} + J"]

    @pytest.mark.parametrize(
        "spelling", ["Shift", "shift", "LShift", "Meta", "Cmd", "Command", "RightMeta", "LCmd"]
    )
    def test_shift_and_meta_next_to_a_ctrl_alt_super_are_not_collisions(
        self, spelling: str
    ) -> None:
        config: Doc = {
            "modifier_combinations": {"super": "Ctrl + Alt"},
            "keys": {f"super + {spelling} + J": {"join_window": "left"}},
            "binding_modes": {},
        }

        assert _super_collisions(config) == []

    def test_a_ctrl_alt_super_flags_a_binding_holding_only_one_of_the_two(self) -> None:
        config: Doc = {
            "modifier_combinations": {"super": "Ctrl + Alt"},
            "keys": {"super + Ctrl + J": "x", "super + Alt + I": "y", "super + Meta + L": "z"},
            "binding_modes": {},
        }

        assert _super_collisions(config) == ["[keys] super + Ctrl + J", "[keys] super + Alt + I"]

    def test_the_collision_rule_follows_the_super_variable(self) -> None:
        config = _config(devbox_rift_super="Meta + Alt")

        collisions = _super_collisions(config)
        joins = [
            f"[keys] {binding}"
            for binding, action in config["keys"].items()
            if isinstance(action, dict) and "join_window" in action
        ]

        assert len(joins) == 8
        assert sorted(collisions) == sorted([*joins, f"[keys] {NEW_KITTY_WINDOW_BINDING}"])

    @pytest.mark.parametrize("super_", ["Meta + Alt", "Cmd + Alt", "Command + Ctrl", "LCmd + Alt"])
    def test_cmd_shift_enter_collides_with_a_super_that_holds_meta_in_any_spelling(
        self, super_: str
    ) -> None:
        collisions = _super_collisions(_config(devbox_rift_super=super_))

        assert f"[keys] {NEW_KITTY_WINDOW_BINDING}" in collisions

    def test_cmd_shift_enter_does_not_collide_with_the_default_super(self) -> None:
        assert _super_collisions(_config()) == []

    def test_the_collision_rule_follows_the_super_variable_onto_the_move_layer(self) -> None:
        config = _config(devbox_rift_super="Ctrl + Shift")

        collisions = _super_collisions(config)
        shifted = [
            f"[{table}] {binding}"
            for table, bindings in _binding_tables(config).items()
            for binding in bindings
            if "Shift" in binding
        ]

        assert len(shifted) > 8
        assert collisions == shifted

    def test_join_window_is_on_super_meta_for_the_eight_keys(self) -> None:
        keys = _config()["keys"]

        for key, direction in JOIN_WINDOW_KEYS.items():
            assert keys[f"super + Meta + {key}"] == {"join_window": direction}, key

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_join_window_is_bound_only_to_super_meta_and_those_keys(self, profile: str) -> None:
        keys = _config(profile)["keys"]

        joins = {
            binding
            for binding, action in keys.items()
            if isinstance(action, dict) and "join_window" in action
        }

        assert joins == {f"super + Meta + {key}" for key in JOIN_WINDOW_KEYS}
        assert all(_modifiers(binding) == ["super", "Meta"] for binding in joins)

    def test_each_join_key_joins_in_the_direction_it_moves_focus(self) -> None:
        keys = _config()["keys"]

        for key, direction in JOIN_WINDOW_KEYS.items():
            assert keys[f"super + {key}"] == {"move_focus": direction}, key
            assert keys[f"super + Meta + {key}"] == {"join_window": direction}, key

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_move_layer_stays_on_super_shift_in_the_focus_directions(self, profile: str) -> None:
        keys = _config(profile)["keys"]

        moves = {
            binding: action
            for binding, action in keys.items()
            if isinstance(action, dict) and "move_node" in action
        }

        assert moves == {
            f"super + Shift + {key}": {"move_node": direction}
            for key, direction in JOIN_WINDOW_KEYS.items()
        }

    def test_super_is_defined_once_and_nowhere_else_in_the_file(self) -> None:
        text = _render_config()

        assert text.count(_DEFAULTS["devbox_rift_super"]) == 1
        assert len(re.findall(r"^super\s*=", text, flags=re.MULTILINE)) == 1

    def test_a_changed_super_changes_only_the_modifier_definition(self) -> None:
        baseline = _config()
        changed = _config(devbox_rift_super="Ctrl + Alt + Shift")

        assert changed["modifier_combinations"] == {"super": "Ctrl + Alt + Shift"}
        assert {k: v for k, v in changed.items() if k != "modifier_combinations"} == {
            k: v for k, v in baseline.items() if k != "modifier_combinations"
        }
        assert (
            _render_config(devbox_rift_super="Ctrl + Alt + Shift").count("Ctrl + Alt + Shift") == 1
        )

    def test_digits_one_to_nine_switch_to_workspaces_zero_to_eight(self) -> None:
        keys = _config()["keys"]

        for n in range(1, 10):
            assert keys[f"super + {n}"] == {"switch_to_workspace": n - 1}

    def test_shift_digits_move_the_window_to_workspaces_zero_to_eight(self) -> None:
        keys = _config()["keys"]

        for n in range(1, 10):
            assert keys[f"super + Shift + {n}"] == {"move_window_to_workspace": n - 1}

    def test_no_other_key_switches_or_moves_to_a_workspace(self) -> None:
        keys = _config()["keys"]
        actions = [action for action in keys.values() if isinstance(action, dict)]

        switches = [a["switch_to_workspace"] for a in actions if "switch_to_workspace" in a]
        moves = [a["move_window_to_workspace"] for a in actions if "move_window_to_workspace" in a]

        assert sorted(switches) == list(range(9))
        assert sorted(moves) == list(range(9))
        assert not isinstance(keys["super + 0"], dict)

    def test_every_workspace_a_binding_targets_has_a_rule(self) -> None:
        config = _config()
        ruled = {rule["workspace"] for rule in config["virtual_workspaces"]["workspace_rules"]}
        targeted = {
            action[verb]
            for action in config["keys"].values()
            if isinstance(action, dict)
            for verb in ("switch_to_workspace", "move_window_to_workspace")
            if verb in action
        }

        assert targeted <= ruled

    def test_binding_modes_come_after_every_keys_entry(self) -> None:
        text = _render_config()
        header = text.index("[binding_modes.")
        key_lines = [m.start() for m in re.finditer(r'^"super \+ ', text, flags=re.MULTILINE)]

        assert key_lines
        assert max(key_lines) < header

    def test_binding_mode_entries_do_not_leak_into_keys(self) -> None:
        config = _config()
        mode_bindings = {b for table in config["binding_modes"].values() for b in table}

        assert mode_bindings.isdisjoint(config["keys"])
        assert "super + Tab" in config["keys"]
        assert "super + Shift + 9" in config["keys"]
        assert "super + Shift + Semicolon" in config["keys"]

    def test_every_binding_mode_a_key_enters_exists(self) -> None:
        config = _config()
        known = {*config["binding_modes"], "default"}
        targets = {
            target
            for table in _binding_tables(config).values()
            for action in table.values()
            for target in _action_targets(action)
        }

        assert "service" in targets
        assert targets <= known

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_no_two_bindings_in_a_table_are_the_same_chord(self, profile: str) -> None:
        for table, bindings in _binding_tables(_config(profile)).items():
            canonical = [_canonical(b) for b in bindings]

            assert len(canonical) == len(set(canonical)), table

    def test_modifier_combinations_only_defines_super(self) -> None:
        assert set(_config()["modifier_combinations"]) == {"super"}


class TestSketchybarGap:
    @staticmethod
    def _outer(config: Doc) -> Doc:
        outer = config["settings"]["layout"]["gaps"]["outer"]
        assert isinstance(outer, dict)
        return outer

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_outer_top_gap_is_the_bar_height_plus_one(self, profile: str) -> None:
        height = cast("int", _profile_vars(profile)["devbox_sketchybar_height"])

        top = self._outer(_config(profile))["top"]

        assert top == height + 1
        assert isinstance(top, int)
        assert not isinstance(top, bool)

    @pytest.mark.parametrize("height", [0, 24, 40, 100])
    def test_the_gap_follows_the_height_variable(self, height: int) -> None:
        assert self._outer(_config(devbox_sketchybar_height=height))["top"] == height + 1

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_outer_bottom_gap_is_the_bottom_bar_height_plus_one(self, profile: str) -> None:
        height = cast("int", _profile_vars(profile)["devbox_bottom_bar_height"])

        bottom = self._outer(_config(profile))["bottom"]

        assert bottom == height + 1
        assert isinstance(bottom, int)
        assert not isinstance(bottom, bool)

    @pytest.mark.parametrize("height", [0, 16, 24, 40, 100])
    def test_the_bottom_gap_follows_the_bottom_bar_height_variable(self, height: int) -> None:
        assert self._outer(_config(devbox_bottom_bar_height=height))["bottom"] == height + 1

    def test_the_bottom_gap_does_not_follow_the_top_bar_height_nor_the_reverse(self) -> None:
        outer = self._outer(_config(devbox_sketchybar_height=60, devbox_bottom_bar_height=10))

        assert (outer["top"], outer["bottom"]) == (61, 11)

    def test_the_default_bottom_bar_height_is_a_positive_integer(self) -> None:
        height = _profile_vars("personal")["devbox_bottom_bar_height"]

        assert isinstance(height, int)
        assert not isinstance(height, bool)
        assert height > 0

    def test_the_left_and_right_outer_gaps_stay_one_pixel(self) -> None:
        outer = self._outer(_config(devbox_sketchybar_height=60, devbox_bottom_bar_height=50))

        assert {side: outer[side] for side in ("left", "right")} == {"left": 1, "right": 1}

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_bottom_bar_is_by_default_as_tall_as_the_top_bar(self, profile: str) -> None:
        variables = _profile_vars(profile)

        assert variables["devbox_bottom_bar_height"] == variables["devbox_sketchybar_height"]


UUID_A: Final = "0A1B2C3D-4E5F-6A7B-8C9D-0E1F2A3B4C5D"
UUID_B: Final = "FFFFFFFF-0000-1111-2222-333333333333"
BUILTIN_UUIDS: Final = "devbox_rift_builtin_display_uuids"


def _per_display(config: Doc) -> Doc:
    gaps = config["settings"]["layout"]["gaps"]
    assert isinstance(gaps, dict)
    tables = gaps.get("per_display", {})
    assert isinstance(tables, dict)
    return tables


def _int_variable(profile: str, name: str) -> int:
    value = _profile_vars(profile)[name]
    assert isinstance(value, int)
    assert not isinstance(value, bool)
    return value


class TestBuiltinDisplayGap:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_without_the_variable_no_per_display_table_is_rendered(self, profile: str) -> None:
        assert BUILTIN_UUIDS not in _profile_vars(profile)

        rendered = _render_config(profile)

        assert _per_display(tomllib.loads(rendered)) == {}
        assert "per_display" not in rendered

    def test_an_empty_list_renders_exactly_what_the_missing_variable_renders(self) -> None:
        assert _render_config(**{BUILTIN_UUIDS: []}) == _render_config()

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_one_uuid_gets_its_own_outer_gap_table(self, profile: str) -> None:
        top_bar = _int_variable(profile, "devbox_sketchybar_height")
        inset = _int_variable(profile, "devbox_builtin_display_top_inset")
        bottom_bar = _int_variable(profile, "devbox_bottom_bar_height")

        tables = _per_display(_config(profile, **{BUILTIN_UUIDS: [UUID_A]}))

        assert tables == {
            UUID_A: {
                "outer": {
                    "top": max(top_bar + 1 - inset, 1),
                    "left": 1,
                    "bottom": bottom_bar + 1,
                    "right": 1,
                }
            }
        }

    def test_two_uuids_get_two_identical_tables_keyed_by_their_own_uuid(self) -> None:
        config = _config(
            devbox_sketchybar_height=40,
            devbox_builtin_display_top_inset=30,
            devbox_bottom_bar_height=20,
            **{BUILTIN_UUIDS: [UUID_A, UUID_B]},
        )

        tables = _per_display(config)

        expected = {"outer": {"top": 11, "left": 1, "bottom": 21, "right": 1}}
        assert tables == {UUID_A: expected, UUID_B: expected}

    @pytest.mark.parametrize(
        ("bar", "inset", "top"),
        [
            pytest.param(32, 0, 33, id="no-inset-keeps-the-whole-gap"),
            pytest.param(32, 10, 23, id="inset-is-subtracted"),
            pytest.param(32, 31, 2, id="one-pixel-above-the-floor"),
            pytest.param(32, 32, 1, id="inset-leaves-exactly-one"),
            pytest.param(32, 33, 1, id="inset-equals-the-gap-clamps-to-one"),
            pytest.param(32, 34, 1, id="one-beyond-the-gap-clamps-to-one"),
            pytest.param(32, 500, 1, id="far-beyond-clamps-to-one"),
            pytest.param(0, 0, 1, id="no-bar-no-inset"),
            pytest.param(0, 5, 1, id="no-bar-with-inset"),
        ],
    )
    def test_the_top_gap_is_the_bar_gap_less_the_notch_and_never_below_one(
        self, bar: int, inset: int, top: int
    ) -> None:
        config = _config(
            devbox_sketchybar_height=bar,
            devbox_builtin_display_top_inset=inset,
            **{BUILTIN_UUIDS: [UUID_A]},
        )

        value = _per_display(config)[UUID_A]["outer"]["top"]

        assert value == top
        assert isinstance(value, int)
        assert not isinstance(value, bool)

    @pytest.mark.parametrize("height", [0, 16, 32, 100])
    def test_the_bottom_gap_follows_the_bottom_bar_height_not_the_top_bar(
        self, height: int
    ) -> None:
        config = _config(
            devbox_sketchybar_height=7,
            devbox_bottom_bar_height=height,
            **{BUILTIN_UUIDS: [UUID_A]},
        )

        assert _per_display(config)[UUID_A]["outer"]["bottom"] == height + 1

    def test_the_global_gaps_and_every_other_setting_are_unchanged_by_the_override(self) -> None:
        with_override = _config(**{BUILTIN_UUIDS: [UUID_A, UUID_B]})
        gaps = with_override["settings"]["layout"]["gaps"]
        assert set(gaps["per_display"]) == {UUID_A, UUID_B}
        del gaps["per_display"]

        assert with_override == _config()

    def test_the_default_notch_inset_is_a_non_negative_integer(self) -> None:
        assert _int_variable("personal", "devbox_builtin_display_top_inset") >= 0

    def test_with_the_defaults_the_notch_leaves_a_one_pixel_top_gap(self) -> None:
        tables = _per_display(_config(**{BUILTIN_UUIDS: [UUID_A]}))

        assert tables[UUID_A]["outer"]["top"] == 1


@dataclass(frozen=True)
class Machine:
    """What the playbook finds on the host."""

    spaces_ready: bool = True
    current: bool = True
    rift_running: bool = False
    agent_loaded: bool = False
    config_changed: bool = False
    plist_changed: bool = False
    aerospace_toml_exists: bool = True
    aerospace_running: bool = False
    aerospace_login_item_on: bool = False
    aerospace_exits: bool = True
    app_installed: bool = True
    rift_answers_quickly: bool = True
    rift_answers_slowly: bool = True
    rift_answers: bool = True
    aerospace_installed: bool = True
    aerospace_retire_running: bool = False
    aerospace_retire_exits: bool = True
    reload_rc: int = 0
    check_mode: bool = False
    builtin_display_rc: int = 0
    builtin_display_stdout: str = "[]"


@dataclass(frozen=True)
class Step:
    task: Doc
    ran: bool
    ancestors: tuple[str, ...]
    section: str
    failed: bool = False


def _conditions(task: Doc) -> tuple[str, ...]:
    when = task.get("when")
    if when is None:
        return ()
    if isinstance(when, list):
        return tuple(str(item) for item in when)
    return (str(when),)


def _leaves(
    tasks: list[Doc],
    inherited: tuple[str, ...] = (),
    ancestors: tuple[str, ...] = (),
    section: str = "block",
) -> Iterator[tuple[Doc, tuple[str, ...], tuple[str, ...], str]]:
    for task in tasks:
        own = inherited + _conditions(task)
        children = [name for name in ("block", "rescue", "always") if name in task]
        if not children:
            yield task, own, ancestors, section
            continue
        for name in children:
            yield from _leaves(task[name], own, (*ancestors, task["name"]), name)


def _holds(conditions: tuple[str, ...], context: Doc) -> bool:
    env = _logic_env()
    return all(
        bool(env.compile_expression(c, undefined_to_none=False)(**context)) for c in conditions
    )


def _probe(*, found: bool) -> Doc:
    return {"rc": 0 if found else 1, "changed": False}


def _outcome(machine: Machine, register: str) -> Doc:
    backup = (
        {"backup_file": f"{HOME}/.config/rift/config.toml.1~"} if machine.config_changed else {}
    )
    outcomes: dict[str, Doc] = {
        "devbox_rift_brew": {"rc": 1, "stdout": ""},
        "devbox_rift_running": _probe(found=machine.rift_running),
        "devbox_rift_agent": _probe(found=machine.agent_loaded),
        "devbox_wm_session_spaces": {
            "rc": 0,
            "stdout": "true\n" if machine.spaces_ready else "false\n",
            "changed": False,
        },
        "devbox_wm_builtin_displays": {
            "rc": machine.builtin_display_rc,
            "stdout": machine.builtin_display_stdout,
            "changed": False,
        },
        "devbox_rift_config": {"changed": machine.config_changed, **backup},
        "devbox_rift_plist_drift": {"changed": machine.plist_changed},
        "devbox_rift_reload": {
            "rc": machine.reload_rc,
            "changed": True,
            "stderr": "invalid config",
            "stdout": "",
        },
        "devbox_rift_app_before": {"stat": {"exists": machine.app_installed}},
        "devbox_aerospace_toml": {"stat": {"exists": machine.aerospace_toml_exists}},
        "devbox_aerospace_login_off": {"changed": machine.aerospace_login_item_on},
        "devbox_aerospace_running_wm": _probe(found=machine.aerospace_running),
        "devbox_aerospace_exit_wait": _probe(found=not machine.aerospace_exits),
        "devbox_rift_quick": _probe(found=machine.rift_answers_quickly),
        "devbox_rift_alive": _probe(found=machine.rift_answers_slowly),
        "devbox_rift_answers": _probe(found=machine.rift_answers),
        "devbox_aerospace_installed": {"stat": {"exists": machine.aerospace_installed}},
        "devbox_aerospace_running_retire": _probe(found=machine.aerospace_retire_running),
        "devbox_aerospace_exit_retire": _probe(found=not machine.aerospace_retire_exits),
    }
    return outcomes.get(register, {"rc": 0, "changed": False})


def _base_context(machine: Machine) -> Doc:
    return {
        "ansible_check_mode": machine.check_mode,
        "dev_mode": False,
        "item": "any-item",
        "ansible_facts": {
            "os_family": "Darwin",
            "user_uid": USER_UID,
            "env": {"HOME": HOME, "PATH": "/usr/bin"},
        },
        "devbox_paths": {"dotfiles_root_dir": HOME},
        "devbox_packages": {"rift": _PIN},
        "devbox_gh_release_asset": _RELEASE_ASSET,
    }


def _render_fact(expression: str, context: Doc) -> object:
    rendered = _logic_env().from_string(expression).render(**context)
    return {"True": True, "False": False}.get(rendered, rendered)


def _simulate(tasks: list[Doc], machine: Machine) -> list[Step]:
    context = _base_context(machine)
    steps: list[Step] = []
    for task, conditions, ancestors, section in _leaves(tasks):
        ran = section != "rescue" and _holds(conditions, context)
        assertion = task.get("ansible.builtin.assert")
        failed = bool(ran and assertion and not _holds(tuple(assertion["that"]), context))
        steps.append(Step(task, ran, ancestors, section, failed))
        if "register" in task:
            skipped: Doc = {"changed": False, "skipped": True}
            context[task["register"]] = _outcome(machine, task["register"]) if ran else skipped
        facts = task.get("ansible.builtin.set_fact")
        if ran and facts:
            for key, value in facts.items():
                if key == "devbox_rift_is_current":
                    context[key] = machine.current
                elif isinstance(value, str) and "{{" in value:
                    context[key] = _render_fact(value, context)
                else:
                    context[key] = value
    return steps


def _argv(task: Doc) -> list[str]:
    command = task.get("ansible.builtin.command")
    if isinstance(command, dict):
        return [str(arg) for arg in command.get("argv", [])]
    if isinstance(command, str):
        return command.split()
    return []


def _launchctl(verb: str) -> Callable[[Doc], bool]:
    return lambda task: (
        len(_argv(task)) > 1 and _argv(task)[0].endswith("launchctl") and _argv(task)[1] == verb
    )


def _rift_cli(*words: str) -> Callable[[Doc], bool]:
    return lambda task: (
        bool(_argv(task))
        and _argv(task)[0] == "{{ devbox_rift_cli }}"
        and _argv(task)[1:] == list(words)
    )


def _mentions_aerospace(task: Doc) -> bool:
    ignored = {
        "name",
        "when",
        "tags",
        "register",
        "notify",
        "ansible.builtin.assert",
        "ansible.builtin.fail",
        "ansible.builtin.debug",
        "community.general.osx_defaults",
    }
    body = {key: value for key, value in task.items() if key not in ignored}
    return "aerospace" in json.dumps(body).lower()


def _in_block(step: Step, name: str) -> bool:
    return any(name in ancestor for ancestor in step.ancestors)


def _ran(
    steps: list[Step], predicate: Callable[[Doc], bool], *, top_level: bool = False
) -> list[bool]:
    return [
        step.ran for step in steps if predicate(step.task) and not (top_level and step.ancestors)
    ]


def _index(steps: list[Step], predicate: Callable[[Doc], bool]) -> int:
    return next(i for i, step in enumerate(steps) if predicate(step.task))


_BOOTSTRAP: Final = _launchctl("bootstrap")
_KICKSTART: Final = _launchctl("kickstart")
_BOOTOUT: Final = _launchctl("bootout")
_SAVE_AND_EXIT: Final = _rift_cli("execute", "save-and-exit")
_RELOAD: Final = _rift_cli("execute", "config", "reload")
_QUERY: Final = _rift_cli("query", "workspaces")


def _named(fragment: str) -> Callable[[Doc], bool]:
    return lambda task: fragment in task["name"]


def _registers(name: str) -> Callable[[Doc], bool]:
    return lambda task: task.get("register") == name


def _starts_rift(task: Doc) -> bool:
    return any(probe(task) for probe in (_BOOTSTRAP, _KICKSTART, _RELOAD))


def _aerospace_reload(task: Doc) -> bool:
    return bool(_argv(task)) and _argv(task)[0].endswith("/aerospace")


def _opens_aerospace(task: Doc) -> bool:
    return _argv(task)[:1] == ["open"] and "bobko.aerospace" in _argv(task)


def _opens_accessibility_settings(task: Doc) -> bool:
    return _argv(task)[:1] == ["open"] and any(
        arg.startswith("x-apple.systempreferences:") and arg.endswith("Privacy_Accessibility")
        for arg in _argv(task)
    )


def _plist_template(task: Doc) -> Doc | None:
    module = task.get("ansible.builtin.template")
    if isinstance(module, dict) and module.get("dest") == "{{ devbox_rift_plist_path }}":
        return module
    return None


def _writes_plist(task: Doc) -> bool:
    return _plist_template(task) is not None and task.get("check_mode") is not True


def _checks_plist_drift(task: Doc) -> bool:
    return _plist_template(task) is not None and task.get("check_mode") is True


def _removes_plist(task: Doc) -> bool:
    module = task.get("ansible.builtin.file")
    return (
        isinstance(module, dict)
        and module.get("state") == "absent"
        and module.get("path") == "{{ devbox_rift_plist_path }}"
    )


_SESSION_SPACES: Final = _registers("devbox_wm_session_spaces")
_WAITS_FOR_LOGIN: Final = _named("Rift waits for a new login")
_REPORTS_AEROSPACE_WAITING: Final = _named("report that AeroSpace waits for Rift")
_PROBES_RIFT_ANSWER: Final = _registers("devbox_rift_answers")
_CHECKS_AEROSPACE_INSTALLED: Final = _registers("devbox_aerospace_installed")

_SWITCH_STEPS: Final[dict[str, Callable[[Doc], bool]]] = {
    "inspect_toml": _registers("devbox_aerospace_toml"),
    "login_off": lambda task: "ansible.builtin.replace" in task,
    "probe_aerospace": _registers("devbox_aerospace_running_wm"),
    "open_aerospace": _opens_aerospace,
    "reload_aerospace": _aerospace_reload,
    "quit_aerospace": lambda task: (
        _argv(task)[:1] == ["/usr/bin/osascript"]
        and any("bobko.aerospace" in a for a in _argv(task))
    ),
    "wait_aerospace_exit": _registers("devbox_aerospace_exit_wait"),
    "terminate_aerospace": lambda task: _argv(task) == ["pkill", "-x", "AeroSpace"],
    "save_rift": _SAVE_AND_EXIT,
    "wait_rift_exit": _registers("devbox_rift_exit_before_start"),
    "bootout": _BOOTOUT,
    "deploy_plist": _writes_plist,
    "bootstrap": _BOOTSTRAP,
    "kickstart": _KICKSTART,
    "quick_query": _registers("devbox_rift_quick"),
    "open_settings": _opens_accessibility_settings,
    "wait_query": _registers("devbox_rift_alive"),
    "assert_answers": lambda task: "ansible.builtin.assert" in task,
}

_SWITCH_ORDER: Final = [
    "inspect_toml",
    "login_off",
    "probe_aerospace",
    "open_aerospace",
    "reload_aerospace",
    "quit_aerospace",
    "wait_aerospace_exit",
    "terminate_aerospace",
    "save_rift",
    "wait_rift_exit",
    "bootout",
    "deploy_plist",
    "bootstrap",
    "kickstart",
    "quick_query",
    "open_settings",
    "wait_query",
    "assert_answers",
]


def _switch_key(task: Doc) -> str:
    keys = [key for key, probe in _SWITCH_STEPS.items() if probe(task)]
    assert len(keys) == 1, (task["name"], keys)
    return keys[0]


def _switch_block() -> Doc:
    return next(t for t in _WM_TASKS if SWITCH_BLOCK in t["name"])


def _trace(machine: Machine) -> list[str]:
    return [
        _switch_key(step.task)
        for step in _simulate(_WM_TASKS, machine)
        if step.ran and _in_block(step, SWITCH_BLOCK) and step.section == "block"
    ]


def _switch_ran(steps: list[Step]) -> bool:
    return any(step.ran for step in steps if _in_block(step, SWITCH_BLOCK))


_RETIRE_STEPS: Final[dict[str, Callable[[Doc], bool]]] = {
    "probe_running": _registers("devbox_aerospace_running_retire"),
    "quit": lambda task: (
        _argv(task)[:1] == ["/usr/bin/osascript"]
        and any("bobko.aerospace" in a for a in _argv(task))
    ),
    "wait_exit": _registers("devbox_aerospace_exit_retire"),
    "terminate": lambda task: _argv(task) == ["pkill", "-x", "AeroSpace"],
    "uninstall_cask": lambda task: "community.general.homebrew_cask" in task,
    "remove_files": lambda task: "ansible.builtin.file" in task,
    "untap": lambda task: "community.general.homebrew_tap" in task,
}

_RETIRE_ORDER: Final = list(_RETIRE_STEPS)


def _retire_block() -> Doc:
    return next(t for t in _WM_TASKS if t["name"] == RETIRE_BLOCK)


def _retire_key(task: Doc) -> str:
    keys = [key for key, probe in _RETIRE_STEPS.items() if probe(task)]
    assert len(keys) == 1, (task["name"], keys)
    return keys[0]


def _retire_trace(machine: Machine) -> list[str]:
    return [
        _retire_key(step.task)
        for step in _simulate(_WM_TASKS, machine)
        if step.ran and _in_block(step, RETIRE_BLOCK)
    ]


def _retire_ran(steps: list[Step]) -> bool:
    return any(step.ran for step in steps if _in_block(step, RETIRE_BLOCK))


_BUSY_MACHINE: Final = Machine(
    current=False,
    rift_running=True,
    agent_loaded=True,
    config_changed=True,
    plist_changed=True,
    aerospace_running=True,
    aerospace_login_item_on=True,
)
_HEALTHY: Final = Machine(rift_running=True, agent_loaded=True)
_EVERYTHING: Final = Machine(
    rift_running=True,
    agent_loaded=True,
    plist_changed=True,
    aerospace_login_item_on=True,
    aerospace_exits=False,
    rift_answers_quickly=False,
)

_AEROSPACE_STOPPED: Final = ["reload_aerospace", "quit_aerospace", "wait_aerospace_exit"]
_AEROSPACE_SURVEYED: Final = ["inspect_toml", "login_off", "probe_aerospace"]
_RIFT_STARTED: Final = ["deploy_plist", "bootstrap", "kickstart", "quick_query"]


class TestWindowManagerChoice:
    def test_the_probes_find_the_tasks_they_name(self) -> None:
        steps = _simulate(_WM_TASKS, _EVERYTHING)

        assert len(_ran(steps, _BOOTSTRAP)) == 1
        assert len(_ran(steps, _KICKSTART)) == 1
        assert len(_ran(steps, _BOOTOUT)) == 2
        assert len(_ran(steps, _RELOAD)) == 2
        assert len(_ran(steps, _SAVE_AND_EXIT)) == 2
        assert len(_ran(steps, _QUERY)) == 3
        assert len(_ran(steps, _writes_plist)) == 1
        assert len(_ran(steps, _checks_plist_drift)) == 1
        assert len(_ran(steps, _removes_plist)) == 1
        assert len(_ran(steps, _SESSION_SPACES)) == 1
        assert len(_ran(steps, _WAITS_FOR_LOGIN)) == 1
        assert len(_ran(steps, _PROBES_RIFT_ANSWER)) == 1
        assert len(_ran(steps, _CHECKS_AEROSPACE_INSTALLED)) == 1
        assert len(_ran(steps, _REPORTS_AEROSPACE_WAITING)) == 1
        assert len([s for s in steps if _mentions_aerospace(s.task)]) == 19

    def test_the_window_manager_choice_variable_is_gone_everywhere(self) -> None:
        pattern = re.compile(r"\bdevbox_wm\b")
        sources = [
            path
            for root in (
                ROLE / "defaults",
                ROLE / "tasks",
                ROLE / "handlers",
                ROLE / "templates",
                PROFILES_DIR,
            )
            for path in root.rglob("*")
            if path.is_file() and path.suffix in {".yml", ".yaml", ".j2"}
        ]

        assert len(sources) > 10
        assert [str(p) for p in sources if pattern.search(p.read_text(encoding="utf-8"))] == []
        assert "devbox_wm" not in _DEFAULTS

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_no_profile_sets_a_window_manager(self, profile: str) -> None:
        assert "devbox_wm" not in _profile_vars(profile)

    def test_rift_is_installed_when_it_is_not_current(self) -> None:
        steps = _simulate(_WM_TASKS, Machine(current=False))
        download = next(s for s in steps if "ansible.builtin.get_url" in s.task)

        assert download.ran

    def test_the_rift_config_is_written(self) -> None:
        steps = _simulate(_WM_TASKS, Machine())

        written = [
            s.task["register"]
            for s in steps
            if s.ran and "ansible.builtin.template" in s.task and _plist_template(s.task) is None
        ]

        assert written == ["devbox_rift_config"]

    def test_config_template_keeps_a_backup_for_the_rollback(self) -> None:
        task = next(
            t
            for t, *_ in _leaves(_WM_TASKS)
            if "ansible.builtin.template" in t and "config.toml" in str(t)
        )

        assert task["ansible.builtin.template"]["backup"] is True
        assert task["register"] == "devbox_rift_config"

    def test_the_include_runs_after_apply_configs_and_never_in_dev_mode(self) -> None:
        tasks = _task_list(MAIN_DARWIN)
        names = [t.get("name") for t in tasks]
        include = next(
            t
            for t in tasks
            if t.get("ansible.builtin.include_tasks") == "darwin/configure_window_manager.yml"
        )
        env = _logic_env()
        conditions = _conditions(include)

        assert names.index(include["name"]) == names.index("Apply configs") + 1
        assert not all(env.compile_expression(c)(dev_mode=True) for c in conditions)
        assert all(env.compile_expression(c)(dev_mode=False) for c in conditions)
        assert {"wm", "rift"} <= set(include["tags"])


_FIND_BUILTIN: Final = _registers("devbox_wm_builtin_displays")
_WRITE_CONFIG: Final = _registers("devbox_rift_config")


def _remembers_builtin(task: Doc) -> bool:
    return BUILTIN_UUIDS in task.get("ansible.builtin.set_fact", {})


def _builtin_display_fact(rc: int, stdout: str) -> list[str]:
    task = next(t for t, *_ in _leaves(_WM_TASKS) if _remembers_builtin(t))
    expression = task["ansible.builtin.set_fact"][BUILTIN_UUIDS].strip()
    assert expression.startswith("{{")
    assert expression.endswith("}}")
    context = {"devbox_wm_builtin_displays": {"rc": rc, "stdout": stdout, "stderr": ""}}
    compiled = _logic_env().compile_expression(expression[2:-2], undefined_to_none=False)
    result = compiled(**context)
    assert isinstance(result, list)
    return result


class TestBuiltinDisplayDiscovery:
    @staticmethod
    def _probe_task() -> Doc:
        return next(t for t, *_ in _leaves(_WM_TASKS) if _FIND_BUILTIN(t))

    def test_the_script_runs_with_the_playbook_python_and_a_cache_in_the_state_directory(
        self,
    ) -> None:
        argv = _argv(self._probe_task())
        context = {
            "ansible_playbook_python": "/opt/ansible/bin/python",
            "role_path": str(ROLE),
            "ansible_facts": {"env": {"HOME": HOME}},
        }

        rendered = [_render_env().from_string(arg).render(**context) for arg in argv]

        assert rendered[0] == "/opt/ansible/bin/python"
        assert Path(rendered[1]).resolve() == REPO_ROOT / "scripts/builtin-display-uuids.py"
        assert Path(rendered[1]).resolve().is_file()
        assert rendered[2:] == ["--cache", f"{HOME}/.local/state/devbox/builtin-display-uuids.json"]

    def test_a_failing_probe_neither_fails_nor_reports_a_change_and_runs_in_check_mode(
        self,
    ) -> None:
        task = self._probe_task()

        assert task["failed_when"] is False
        assert task["changed_when"] is False
        assert task["check_mode"] is False

    @pytest.mark.parametrize(
        "machine",
        [
            pytest.param(Machine(), id="plain"),
            pytest.param(Machine(check_mode=True), id="check-mode"),
            pytest.param(Machine(spaces_ready=False), id="no-separate-spaces"),
            pytest.param(Machine(builtin_display_rc=1, builtin_display_stdout=""), id="failed"),
        ],
    )
    def test_the_probe_and_the_fact_run_on_every_machine_state(self, machine: Machine) -> None:
        steps = _simulate(_WM_TASKS, machine)

        assert _ran(steps, _FIND_BUILTIN) == [True]
        assert _ran(steps, _remembers_builtin) == [True]

    def test_the_probe_and_the_fact_come_before_the_config_is_written(self) -> None:
        steps = _simulate(_WM_TASKS, Machine())

        probe = _index(steps, _FIND_BUILTIN)
        remember = _index(steps, _remembers_builtin)
        write = _index(steps, _WRITE_CONFIG)

        assert probe < remember < write

    def test_both_tasks_carry_the_tags_of_the_config_they_feed(self) -> None:
        tasks = [t for t, *_ in _leaves(_WM_TASKS) if _FIND_BUILTIN(t) or _remembers_builtin(t)]
        config = next(t for t, *_ in _leaves(_WM_TASKS) if _WRITE_CONFIG(t))

        assert len(tasks) == 2
        assert all(set(config["tags"]) <= set(task["tags"]) for task in tasks)

    @pytest.mark.parametrize(
        ("stdout", "uuids"),
        [
            pytest.param("[]\n", [], id="none-found"),
            pytest.param(f'["{UUID_A}"]\n', [UUID_A], id="one"),
            pytest.param(f'["{UUID_A}", "{UUID_B}"]\n', [UUID_A, UUID_B], id="two"),
        ],
    )
    def test_a_successful_probe_becomes_the_list_it_printed(
        self, stdout: str, uuids: list[str]
    ) -> None:
        assert _builtin_display_fact(0, stdout) == uuids

    @pytest.mark.parametrize("rc", [1, 2, 126, 127, -9])
    @pytest.mark.parametrize(
        "stdout", ["", f'["{UUID_A}"]\n', "not json"], ids=["empty", "valid-json", "garbage"]
    )
    def test_a_failed_probe_leaves_the_override_out_whatever_it_printed(
        self, rc: int, stdout: str
    ) -> None:
        assert _builtin_display_fact(rc, stdout) == []

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_remembered_list_renders_into_the_rift_config(self, profile: str) -> None:
        found = _builtin_display_fact(0, f'["{UUID_A}"]\n')
        missing = _builtin_display_fact(1, "")

        assert set(_per_display(_config(profile, **{BUILTIN_UUIDS: found}))) == {UUID_A}
        assert _per_display(_config(profile, **{BUILTIN_UUIDS: missing})) == {}


class TestRiftIsStoppedOnlyByItsOwnInstallAndStart:
    def test_no_top_level_task_stops_rift_or_removes_its_agent(self) -> None:
        top_level = [task for task in _WM_TASKS if "block" not in task]

        assert [t["name"] for t in top_level if _SAVE_AND_EXIT(t)] == []
        assert [t["name"] for t in top_level if _BOOTOUT(t)] == []
        assert [t["name"] for t in top_level if _removes_plist(t)] == []

    @pytest.mark.parametrize(
        "machine",
        [
            _HEALTHY,
            replace(_HEALTHY, config_changed=True),
            replace(_HEALTHY, aerospace_installed=False),
        ],
        ids=["healthy", "healthy-config-changed", "healthy-no-aerospace"],
    )
    def test_a_healthy_rift_is_neither_saved_nor_booted_out_nor_unregistered(
        self, machine: Machine
    ) -> None:
        steps = _simulate(_WM_TASKS, machine)

        assert not any(s.ran for s in steps if _SAVE_AND_EXIT(s.task) or _BOOTOUT(s.task))
        assert not any(s.ran for s in steps if _removes_plist(s.task))

    @pytest.mark.parametrize("machine", [_BUSY_MACHINE, _EVERYTHING, Machine()])
    def test_only_the_install_and_start_blocks_touch_the_agent_or_a_running_rift(
        self, machine: Machine
    ) -> None:
        steps = _simulate(_WM_TASKS, machine)

        touching = [
            s
            for s in steps
            if s.ran and (_SAVE_AND_EXIT(s.task) or _BOOTOUT(s.task) or _removes_plist(s.task))
        ]

        assert all(_in_block(s, SWITCH_BLOCK) or _in_block(s, INSTALL_BLOCK) for s in touching), [
            s.task["name"] for s in touching
        ]


class TestSessionWithoutSeparateSpaces:
    _MACHINES: Final = [
        pytest.param(Machine(spaces_ready=False, rift_answers=False), id="fresh"),
        pytest.param(replace(_BUSY_MACHINE, spaces_ready=False, rift_answers=False), id="busy"),
        pytest.param(
            Machine(spaces_ready=False, rift_running=True, agent_loaded=True, rift_answers=False),
            id="healthy-looking",
        ),
        pytest.param(
            Machine(spaces_ready=False, check_mode=True, rift_answers=False), id="check-mode"
        ),
    ]

    @pytest.mark.parametrize("machine", _MACHINES)
    def test_rift_is_not_started_and_aerospace_is_left_installed_and_running(
        self, machine: Machine
    ) -> None:
        steps = _simulate(_WM_TASKS, machine)

        assert not _switch_ran(steps)
        assert not _retire_ran(steps)
        assert [s.task["name"] for s in steps if s.ran and _starts_rift(s.task)] == []

    @pytest.mark.parametrize("machine", _MACHINES)
    def test_the_agent_plist_is_not_written(self, machine: Machine) -> None:
        steps = _simulate(_WM_TASKS, machine)

        assert _ran(steps, _writes_plist) == [False]

    @pytest.mark.parametrize("machine", _MACHINES)
    def test_the_run_warns_that_a_new_login_is_needed(self, machine: Machine) -> None:
        steps = _simulate(_WM_TASKS, machine)
        warning = next(s.task for s in steps if _WAITS_FOR_LOGIN(s.task))
        message = " ".join(warning["ansible.builtin.debug"]["msg"].split())

        assert _ran(steps, _WAITS_FOR_LOGIN) == [True]
        assert message.startswith("WARNING: Rift was not switched on.")
        assert "log out and back in" in message
        assert message.endswith("Re-run the playbook after the new login.")
        assert "AeroSpace" not in message

    @pytest.mark.parametrize("machine", [Machine(), replace(_BUSY_MACHINE)], ids=["fresh", "busy"])
    def test_no_warning_when_the_session_is_ready(self, machine: Machine) -> None:
        assert _ran(_simulate(_WM_TASKS, machine), _WAITS_FOR_LOGIN) == [False]

    def test_the_session_is_read_not_the_stored_default(self) -> None:
        probe = next(t for t, *_ in _leaves(_WM_TASKS) if _SESSION_SPACES(t))

        context = {"ansible_playbook_python": "/py/python3", "role_path": str(ROLE)}
        rendered = [_render_env().from_string(arg).render(**context) for arg in _argv(probe)]

        assert len(rendered) == 2
        assert rendered[0] == "/py/python3"
        assert Path(rendered[1]).resolve() == REPO_ROOT / "scripts/session-separate-spaces.py"
        assert Path(rendered[1]).is_file()
        assert "osascript" not in " ".join(_argv(probe))
        assert "screensHaveSeparateSpaces" not in " ".join(_argv(probe))
        assert probe["check_mode"] is False
        assert probe["changed_when"] is False
        assert probe["failed_when"] is False
        assert _conditions(probe) == ()

    @pytest.mark.parametrize("check_mode", [False, True])
    def test_the_session_is_always_read_even_in_check_mode(self, *, check_mode: bool) -> None:
        steps = _simulate(_WM_TASKS, Machine(check_mode=check_mode))

        assert _ran(steps, _SESSION_SPACES) == [True]

    @pytest.mark.parametrize(
        ("stdout", "ready"),
        [
            ("true\n", True),
            ("true", True),
            (" true \n", True),
            ("false\n", False),
            ("", False),
            ("1", False),
            ("True", False),
            ("truefalse", False),
        ],
        ids=["newline", "bare", "padded", "false", "empty", "one", "capitalised", "concatenated"],
    )
    def test_only_the_word_true_counts_as_separate_spaces(
        self, stdout: str, *, ready: bool
    ) -> None:
        context = {"devbox_wm_session_spaces": {"stdout": stdout, "rc": 0}}

        assert _evaluate_fact("devbox_wm_spaces_ready", context) is ready

    def test_a_failed_or_skipped_read_counts_as_not_ready(self) -> None:
        failed = {"devbox_wm_session_spaces": {"rc": 1, "stderr": "boom"}}
        skipped = {"devbox_wm_session_spaces": {"changed": False, "skipped": True}}

        assert _evaluate_fact("devbox_wm_spaces_ready", failed) is False
        assert _evaluate_fact("devbox_wm_spaces_ready", skipped) is False


def _evaluate_fact(name: str, context: Doc) -> bool:
    task = next(t for t in _WM_TASKS if name in t.get("ansible.builtin.set_fact", {}))
    expression = task["ansible.builtin.set_fact"][name]
    return _to_bool(_logic_env().from_string(expression).render(**context))


class TestSwitchDecision:
    @pytest.mark.parametrize(
        ("running", "agent", "replaced", "drift"),
        list(itertools.product([True, False], repeat=4)),
    )
    def test_rift_is_healthy_only_when_running_loaded_current_and_unchanged(
        self, *, running: bool, agent: bool, replaced: bool, drift: bool
    ) -> None:
        context: Doc = {
            "devbox_rift_running": _probe(found=running),
            "devbox_rift_agent": _probe(found=agent),
            "devbox_rift_plist_drift": {"changed": drift},
        }
        if replaced:
            context["devbox_rift_replaced"] = True

        healthy = running and agent and not replaced and not drift

        assert _evaluate_fact("devbox_rift_healthy", context) is healthy

    def test_a_skipped_drift_check_and_an_unset_replaced_flag_do_not_block_health(self) -> None:
        context: Doc = {
            "devbox_rift_running": _probe(found=True),
            "devbox_rift_agent": _probe(found=True),
            "devbox_rift_plist_drift": {"changed": False, "skipped": True},
        }

        assert _evaluate_fact("devbox_rift_healthy", context) is True

    @pytest.mark.parametrize(
        ("ready", "healthy"), list(itertools.product([True, False], [True, False]))
    )
    def test_the_switch_needs_a_ready_session_and_an_unhealthy_rift(
        self, *, ready: bool, healthy: bool
    ) -> None:
        context: Doc = {"devbox_wm_spaces_ready": ready, "devbox_rift_healthy": healthy}

        assert _evaluate_fact("devbox_rift_switch", context) is (ready and not healthy)

    def test_the_decision_runs_after_the_drift_check_and_before_the_switch(self) -> None:
        names = [t["name"] for t in _WM_TASKS]
        drift = next(i for i, t in enumerate(_WM_TASKS) if _checks_plist_drift(t))
        agent = names.index("Window manager — check the Rift LaunchAgent")
        health = next(i for i, n in enumerate(names) if "decide what Rift needs" in n)
        switch = next(i for i, n in enumerate(names) if "decide whether to switch" in n)
        block = next(i for i, n in enumerate(names) if SWITCH_BLOCK in n)

        assert agent < drift < health < switch < block

    def test_the_decision_ignores_whether_aerospace_is_installed_or_answering(self) -> None:
        task = next(
            t for t in _WM_TASKS if "devbox_rift_switch" in t.get("ansible.builtin.set_fact", {})
        )

        assert "aerospace" not in json.dumps(task).lower()


class TestHealthyRift:
    def test_a_healthy_rift_is_not_switched_or_disturbed(self) -> None:
        steps = _simulate(_WM_TASKS, _HEALTHY)

        assert not _switch_ran(steps)
        assert not any(s.ran for s in steps if _starts_rift(s.task))
        assert _ran(steps, _BOOTOUT) == [False, False]
        assert _ran(steps, _SAVE_AND_EXIT) == [False, False]
        assert _ran(steps, _writes_plist) == [False]

    def test_a_changed_config_is_reloaded_only_in_a_healthy_rift(self) -> None:
        healthy = _simulate(_WM_TASKS, replace(_HEALTHY, config_changed=True))
        unchanged = _simulate(_WM_TASKS, _HEALTHY)
        stopped = _simulate(_WM_TASKS, Machine(config_changed=True))
        hand_started = _simulate(_WM_TASKS, Machine(rift_running=True, config_changed=True))

        assert _ran(healthy, _RELOAD)[0] is True
        assert _ran(unchanged, _RELOAD)[0] is False
        assert _ran(stopped, _RELOAD)[0] is False
        assert _ran(hand_started, _RELOAD)[0] is False

    def test_a_config_changed_while_rift_was_replaced_is_not_reloaded_into_the_new_instance(
        self,
    ) -> None:
        steps = _simulate(
            _WM_TASKS,
            Machine(current=False, rift_running=True, agent_loaded=True, config_changed=True),
        )

        assert _ran(steps, _RELOAD)[0] is False
        assert _ran(steps, _KICKSTART) == [True]

    def test_a_config_changed_with_an_outdated_plist_is_left_to_the_switch(self) -> None:
        steps = _simulate(
            _WM_TASKS,
            replace(_HEALTHY, config_changed=True, plist_changed=True),
        )

        assert _ran(steps, _RELOAD)[0] is False
        assert _ran(steps, _KICKSTART) == [True]

    def test_the_reload_is_skipped_in_check_mode(self) -> None:
        machine = replace(_HEALTHY, config_changed=True, check_mode=True)

        assert _ran(_simulate(_WM_TASKS, machine), _RELOAD)[0] is False

    def test_a_rejected_config_is_rolled_back_reloaded_and_fails_the_run(self) -> None:
        machine = replace(_HEALTHY, config_changed=True, reload_rc=1)
        steps = _simulate(_WM_TASKS, machine)
        rollback = [s for s in steps if _in_block(s, ROLLBACK_BLOCK)]

        assert [s.ran for s in rollback] == [True, True, True]
        copy = rollback[0].task["ansible.builtin.copy"]
        assert copy["src"] == "{{ devbox_rift_config.backup_file }}"
        assert copy["dest"] == "{{ devbox_rift_conf_dir }}/config.toml"
        assert _RELOAD(rollback[1].task)
        assert "ansible.builtin.fail" in rollback[2].task

    def test_an_accepted_config_does_not_trigger_the_rollback(self) -> None:
        machine = replace(_HEALTHY, config_changed=True, reload_rc=0)
        steps = _simulate(_WM_TASKS, machine)

        assert not any(s.ran for s in steps if _in_block(s, ROLLBACK_BLOCK))

    def test_no_rollback_when_no_reload_ran(self) -> None:
        steps = _simulate(_WM_TASKS, Machine(rift_running=False, config_changed=True, reload_rc=1))

        assert not any(s.ran for s in steps if _in_block(s, ROLLBACK_BLOCK))


class TestSwitchToRift:
    def test_the_switch_steps_are_those_the_probes_know_in_the_stated_order(self) -> None:
        block = _switch_block()["block"]

        assert [_switch_key(task) for task in block] == _SWITCH_ORDER
        assert list(_SWITCH_STEPS) == _SWITCH_ORDER

    def test_every_step_runs_in_the_stated_order_when_nothing_is_skippable(self) -> None:
        assert _trace(_EVERYTHING) == _SWITCH_ORDER

    @pytest.mark.parametrize(
        ("machine", "expected"),
        [
            pytest.param(
                Machine(current=False, plist_changed=True),
                [*_AEROSPACE_SURVEYED, "wait_rift_exit", *_RIFT_STARTED, "assert_answers"],
                id="fresh-machine",
            ),
            pytest.param(
                Machine(aerospace_running=True, aerospace_login_item_on=True),
                [
                    *_AEROSPACE_SURVEYED,
                    *_AEROSPACE_STOPPED,
                    "wait_rift_exit",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="aerospace-running-login-item-edited",
            ),
            pytest.param(
                Machine(aerospace_running=True),
                [
                    *_AEROSPACE_SURVEYED,
                    *_AEROSPACE_STOPPED,
                    "wait_rift_exit",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="aerospace-running-login-item-already-off",
            ),
            pytest.param(
                Machine(aerospace_running=True, aerospace_exits=False),
                [
                    *_AEROSPACE_SURVEYED,
                    *_AEROSPACE_STOPPED,
                    "terminate_aerospace",
                    "wait_rift_exit",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="aerospace-does-not-quit",
            ),
            pytest.param(
                Machine(aerospace_login_item_on=True),
                [
                    *_AEROSPACE_SURVEYED,
                    "open_aerospace",
                    *_AEROSPACE_STOPPED,
                    "wait_rift_exit",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="aerospace-idle-login-item-edited",
            ),
            pytest.param(
                Machine(),
                [*_AEROSPACE_SURVEYED, "wait_rift_exit", *_RIFT_STARTED, "assert_answers"],
                id="aerospace-idle-login-item-off",
            ),
            pytest.param(
                Machine(aerospace_toml_exists=False, aerospace_running=True),
                [
                    "inspect_toml",
                    "probe_aerospace",
                    *_AEROSPACE_STOPPED,
                    "wait_rift_exit",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="no-aerospace-config-aerospace-running",
            ),
            pytest.param(
                Machine(aerospace_toml_exists=False, aerospace_login_item_on=True),
                [
                    "inspect_toml",
                    "probe_aerospace",
                    "wait_rift_exit",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="no-aerospace-config-aerospace-idle",
            ),
            pytest.param(
                Machine(rift_running=True, agent_loaded=False),
                [
                    *_AEROSPACE_SURVEYED,
                    "save_rift",
                    "wait_rift_exit",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="hand-started-rift",
            ),
            pytest.param(
                Machine(rift_running=True, agent_loaded=True, plist_changed=True),
                [
                    *_AEROSPACE_SURVEYED,
                    "save_rift",
                    "wait_rift_exit",
                    "bootout",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="outdated-plist",
            ),
            pytest.param(
                Machine(current=False, rift_running=True, agent_loaded=True),
                [
                    *_AEROSPACE_SURVEYED,
                    "wait_rift_exit",
                    "bootout",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="rift-replaced-this-run",
            ),
            pytest.param(
                Machine(rift_running=False, agent_loaded=True),
                [
                    *_AEROSPACE_SURVEYED,
                    "wait_rift_exit",
                    "bootout",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="agent-loaded-rift-gone",
            ),
            pytest.param(
                _BUSY_MACHINE,
                [
                    *_AEROSPACE_SURVEYED,
                    *_AEROSPACE_STOPPED,
                    "wait_rift_exit",
                    "bootout",
                    *_RIFT_STARTED,
                    "assert_answers",
                ],
                id="busy-machine",
            ),
        ],
    )
    def test_each_step_runs_only_for_the_state_it_answers(
        self, machine: Machine, expected: list[str]
    ) -> None:
        assert _trace(machine) == expected

    def test_the_semantic_order_of_the_switch(self) -> None:
        order = _SWITCH_ORDER

        assert (
            order.index("login_off")
            < order.index("reload_aerospace")
            < order.index("quit_aerospace")
            < order.index("terminate_aerospace")
            < order.index("deploy_plist")
            < order.index("bootstrap")
            < order.index("kickstart")
            < order.index("quick_query")
            < order.index("assert_answers")
        )
        assert (
            order.index("save_rift")
            < order.index("wait_rift_exit")
            < order.index("bootout")
            < order.index("deploy_plist")
        )
        assert order.index("quick_query") < order.index("open_settings") < order.index("wait_query")
        assert order.index("open_aerospace") < order.index("reload_aerospace")

    def test_the_login_item_is_switched_off_before_aerospace_is_asked_to_reload(self) -> None:
        steps = _simulate(_WM_TASKS, Machine(aerospace_login_item_on=True))

        assert _index(steps, lambda t: "ansible.builtin.replace" in t) < _index(
            steps, _aerospace_reload
        )

    def test_aerospace_is_stopped_before_rift_starts(self) -> None:
        steps = _simulate(_WM_TASKS, Machine(aerospace_running=True, aerospace_exits=False))
        pkill = _index(steps, _SWITCH_STEPS["terminate_aerospace"])
        osascript = _index(steps, _SWITCH_STEPS["quit_aerospace"])
        reload_config = _index(steps, _aerospace_reload)

        assert reload_config < osascript < pkill
        assert pkill < _index(steps, _BOOTSTRAP)
        assert pkill < _index(steps, _KICKSTART)

    def test_the_aerospace_reload_waits_for_an_answer(self) -> None:
        reload_task = next(t for t, *_ in _leaves(_switch_block()["block"]) if _aerospace_reload(t))

        assert reload_task["until"] == "devbox_aerospace_reload.rc == 0"
        assert reload_task["retries"] >= 1

    def test_a_rift_still_running_is_saved_only_when_it_was_not_just_replaced(self) -> None:
        save = next(t for t in _switch_block()["block"] if _SAVE_AND_EXIT(t))
        running = {"devbox_rift_running": {"rc": 0}}

        assert _holds(_conditions(save), {**running, "devbox_rift_replaced": False})
        assert not _holds(_conditions(save), {**running, "devbox_rift_replaced": True})
        assert not _holds(
            _conditions(save), {"devbox_rift_running": {"rc": 1}, "devbox_rift_replaced": False}
        )

    def test_the_agent_is_booted_out_only_when_loaded(self) -> None:
        bootout = next(t for t in _switch_block()["block"] if _BOOTOUT(t))

        assert _argv(bootout)[2] == "{{ devbox_rift_service }}"
        assert _holds(_conditions(bootout), {"devbox_rift_agent": {"rc": 0}})
        assert not _holds(_conditions(bootout), {"devbox_rift_agent": {"rc": 113}})
        assert bootout["failed_when"] is False

    def test_kickstart_never_kills_a_running_rift(self) -> None:
        kickstart = next(t for t in _switch_block()["block"] if _KICKSTART(t))

        assert "-k" not in _argv(kickstart)

    def test_a_rift_that_answers_at_once_does_not_open_the_settings_or_wait(self) -> None:
        steps = _simulate(_WM_TASKS, Machine(rift_answers_quickly=True))
        final = [s for s in steps if _in_block(s, SWITCH_BLOCK) and s.section == "block"][-1]

        assert _ran(steps, _opens_accessibility_settings) == [False]
        assert _ran(steps, _registers("devbox_rift_alive")) == [False]
        assert final.ran
        assert not final.failed

    def test_a_rift_that_answers_after_the_grant_opens_the_settings_and_waits(self) -> None:
        steps = _simulate(_WM_TASKS, Machine(rift_answers_quickly=False, rift_answers_slowly=True))

        final = [s for s in steps if _in_block(s, SWITCH_BLOCK) and s.section == "block"][-1]

        assert _ran(steps, _opens_accessibility_settings) == [True]
        assert _ran(steps, _registers("devbox_rift_alive")) == [True]
        assert final.ran
        assert not final.failed

    def test_a_rift_that_never_answers_fails_the_switch_so_the_rescue_runs(self) -> None:
        steps = _simulate(_WM_TASKS, Machine(rift_answers_quickly=False, rift_answers_slowly=False))
        final = [s for s in steps if _in_block(s, SWITCH_BLOCK) and s.section == "block"][-1]

        assert _ran(steps, _opens_accessibility_settings) == [True]
        assert "ansible.builtin.assert" in final.task
        assert final.failed

    def test_the_quick_and_the_long_wait_ask_rift_the_same_question(self) -> None:
        quick = next(t for t in _switch_block()["block"] if _registers("devbox_rift_quick")(t))
        alive = next(t for t in _switch_block()["block"] if _registers("devbox_rift_alive")(t))

        assert _argv(quick) == _argv(alive) == ["{{ devbox_rift_cli }}", "query", "workspaces"]
        assert quick["failed_when"] is False
        assert alive["failed_when"] is False
        assert quick["retries"] * quick["delay"] < 10
        assert alive["retries"] * alive["delay"] == 40
        assert alive["until"] == "devbox_rift_alive.rc == 0"
        assert _conditions(alive) == ("devbox_rift_quick.rc != 0",)

    def test_the_settings_page_is_the_accessibility_pane_and_opens_only_after_a_slow_answer(
        self,
    ) -> None:
        settings = next(t for t in _switch_block()["block"] if _opens_accessibility_settings(t))

        assert _argv(settings)[1] == (
            "x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility"
        )
        assert settings["failed_when"] is False
        assert _conditions(settings) == ("devbox_rift_quick.rc != 0",)

    def test_the_final_assertion_accepts_either_answer(self) -> None:
        final = _switch_block()["block"][-1]
        that = tuple(final["ansible.builtin.assert"]["that"])

        assert _holds(that, {"devbox_rift_quick": {"rc": 0}})
        assert _holds(that, {"devbox_rift_quick": {"rc": 1}, "devbox_rift_alive": {"rc": 0}})
        assert not _holds(that, {"devbox_rift_quick": {"rc": 1}, "devbox_rift_alive": {"rc": 1}})

    @pytest.mark.parametrize(
        "machine",
        [_BUSY_MACHINE, _EVERYTHING, Machine(), Machine(rift_answers_quickly=False)],
        ids=["busy", "everything", "fresh", "slow"],
    )
    def test_check_mode_runs_no_part_of_the_switch_or_the_install(self, machine: Machine) -> None:
        steps = _simulate(_WM_TASKS, replace(machine, check_mode=True))

        assert not _switch_ran(steps)
        assert not any(s.ran for s in steps if _in_block(s, INSTALL_BLOCK) and s.section == "block")
        assert not any(s.ran for s in steps if _KICKSTART(s.task) or _RELOAD(s.task))
        assert _ran(steps, _writes_plist) == [False]

    def test_the_login_item_edit_flips_start_at_login_in_a_deployed_aerospace_config(self) -> None:
        edit = _forward_edit()
        source = AEROSPACE_CONFIG

        result = re.sub(edit["regexp"], edit["replace"], source, flags=re.MULTILINE)
        changed = [
            after
            for before, after in zip(source.splitlines(), result.splitlines(), strict=True)
            if before != after
        ]

        assert len(re.findall(edit["regexp"], source, flags=re.MULTILINE)) == 1
        assert changed == ["start-at-login = false"]
        assert edit["path"].endswith("/.config/aerospace/aerospace.toml")

    @pytest.mark.parametrize(
        "line", ["start-at-login = false", "# start-at-login = true", "other-key = true"]
    )
    def test_the_login_item_edit_leaves_other_lines_alone(self, line: str) -> None:
        edit = _forward_edit()

        assert re.sub(edit["regexp"], edit["replace"], line, flags=re.MULTILINE) == line


def _forward_edit() -> Doc:
    task = next(t for t in _switch_block()["block"] if "ansible.builtin.replace" in t)
    return task["ansible.builtin.replace"]


def _rescue() -> list[Doc]:
    return _switch_block()["rescue"]


def _checks_aerospace_app(task: Doc) -> bool:
    stat = task.get("ansible.builtin.stat")
    return isinstance(stat, dict) and stat.get("path") == AEROSPACE_APP


class TestSwitchRescue:
    def test_the_rescue_undoes_the_switch_in_order(self) -> None:
        rescue = _rescue()
        kinds = [
            "bootout"
            if _BOOTOUT(t)
            else "remove_plist"
            if _removes_plist(t)
            else "pkill_rift"
            if _argv(t) == ["pkill", "-x", "rift"]
            else "check_app"
            if _checks_aerospace_app(t)
            else "restore_login"
            if "ansible.builtin.replace" in t
            else "open_aerospace"
            if _opens_aerospace(t)
            else "reload_aerospace"
            if _aerospace_reload(t)
            else "warn"
            if "ansible.builtin.debug" in t
            else "?"
            for t in rescue
        ]

        assert kinds == [
            "bootout",
            "remove_plist",
            "pkill_rift",
            "check_app",
            "restore_login",
            "open_aerospace",
            "reload_aerospace",
            "warn",
        ]

    def test_the_rescue_does_not_stop_on_a_failed_undo_step(self) -> None:
        by_kind = {
            "bootout": next(t for t in _rescue() if _BOOTOUT(t)),
            "pkill": next(t for t in _rescue() if _argv(t) == ["pkill", "-x", "rift"]),
            "reload": next(t for t in _rescue() if _aerospace_reload(t)),
        }

        assert {kind: task["failed_when"] for kind, task in by_kind.items()} == {
            "bootout": False,
            "pkill": False,
            "reload": False,
        }

    def test_the_plist_is_removed_and_the_agent_booted_out_by_service_name(self) -> None:
        bootout = next(t for t in _rescue() if _BOOTOUT(t))
        remove = next(t for t in _rescue() if _removes_plist(t))

        assert _argv(bootout)[2] == "{{ devbox_rift_service }}"
        assert _conditions(bootout) == ()
        assert _conditions(remove) == ()

    def test_aerospace_is_asked_until_it_answers_and_the_result_is_kept_for_the_warning(
        self,
    ) -> None:
        reload_task = next(t for t in _rescue() if _aerospace_reload(t))

        assert reload_task["register"] == "devbox_aerospace_back"
        assert reload_task["until"] == "devbox_aerospace_back.rc == 0"
        assert reload_task["retries"] >= 1

    @pytest.mark.parametrize(
        ("app", "toml", "restores"),
        [(True, True, True), (True, False, False), (False, True, False), (False, False, False)],
        ids=["both", "app-only", "config-only", "neither"],
    )
    def test_the_login_item_is_restored_only_when_the_app_and_the_config_exist(
        self, *, app: bool, toml: bool, restores: bool
    ) -> None:
        restore = next(t for t in _rescue() if "ansible.builtin.replace" in t)
        context: Doc = {
            "devbox_aerospace_app": {"stat": {"exists": app}},
            "devbox_aerospace_toml": {"stat": {"exists": toml}},
        }

        assert _holds(_conditions(restore), context) is restores

    def test_the_app_is_checked_unconditionally_and_before_any_aerospace_step(self) -> None:
        rescue = _rescue()
        check = next(t for t in rescue if _checks_aerospace_app(t))
        first_use = next(
            i
            for i, t in enumerate(rescue)
            if "devbox_aerospace_app" in json.dumps(t.get("when", ""))
        )

        assert _conditions(check) == ()
        assert check["register"] == "devbox_aerospace_app"
        assert rescue.index(check) < first_use

    @pytest.mark.parametrize("exists", [True, False])
    def test_aerospace_is_started_and_asked_only_when_the_app_is_installed(
        self, *, exists: bool
    ) -> None:
        context: Doc = {"devbox_aerospace_app": {"stat": {"exists": exists}}}
        start = next(t for t in _rescue() if _opens_aerospace(t))
        confirm = next(t for t in _rescue() if _aerospace_reload(t))

        assert _holds(_conditions(start), context) is exists
        assert _holds(_conditions(confirm), context) is exists

    def test_the_agent_and_rift_are_undone_whether_or_not_aerospace_is_installed(self) -> None:
        for task in _rescue():
            if _BOOTOUT(task) or _removes_plist(task) or _argv(task) == ["pkill", "-x", "rift"]:
                assert _conditions(task) == (), task["name"]

    def test_the_restore_regexp_undoes_the_forward_edit_on_exactly_one_line(self) -> None:
        forward = _forward_edit()
        restore = next(t for t in _rescue() if "ansible.builtin.replace" in t)[
            "ansible.builtin.replace"
        ]
        source = AEROSPACE_CONFIG

        edited = re.sub(forward["regexp"], forward["replace"], source, flags=re.MULTILINE)
        restored = re.sub(restore["regexp"], restore["replace"], edited, flags=re.MULTILINE)
        changed = [
            after
            for before, after in zip(edited.splitlines(), restored.splitlines(), strict=True)
            if before != after
        ]

        assert len(re.findall(restore["regexp"], edited, flags=re.MULTILINE)) == 1
        assert changed == ["start-at-login = true"]
        assert restored == source
        assert restore["path"] == forward["path"]

    @pytest.mark.parametrize(
        "line", ["start-at-login = true", "# start-at-login = false", "other-key = false"]
    )
    def test_the_restore_regexp_leaves_other_lines_alone(self, line: str) -> None:
        restore = next(t for t in _rescue() if "ansible.builtin.replace" in t)[
            "ansible.builtin.replace"
        ]

        assert re.sub(restore["regexp"], restore["replace"], line, flags=re.MULTILINE) == line

    @staticmethod
    def _warning(app: Doc, back: Doc) -> str:
        warning = next(t for t in _rescue() if "ansible.builtin.debug" in t)
        return " ".join(
            _logic_env()
            .from_string(warning["ansible.builtin.debug"]["msg"])
            .render(
                devbox_aerospace_app=app,
                devbox_aerospace_back=back,
                devbox_rift_app=f"{HOME}/Applications/Rift.app",
            )
            .split()
        )

    @pytest.mark.parametrize(
        ("back", "expected"),
        [
            pytest.param(
                {"rc": 0},
                "WARNING: Rift did not start, so AeroSpace is the window manager again "
                "until it does.",
                id="answers",
            ),
            pytest.param(
                {"rc": 1},
                "WARNING: Rift did not start, and AeroSpace did not answer either: "
                "start it with `open -a AeroSpace`.",
                id="silent",
            ),
        ],
    )
    def test_the_warning_says_what_runs_instead_when_aerospace_is_installed(
        self, back: Doc, expected: str
    ) -> None:
        message = self._warning({"stat": {"exists": True}}, back)

        assert message.startswith(expected)
        assert message.count("AeroSpace") == expected.count("AeroSpace")

    def test_the_warning_does_not_mention_aerospace_when_it_is_not_installed(self) -> None:
        skipped = {"changed": False, "skipped": True}

        message = self._warning({"stat": {"exists": False}}, skipped)

        assert message.startswith("WARNING: Rift did not start.")
        assert "AeroSpace" not in message

    @pytest.mark.parametrize(
        ("app", "back"),
        [
            ({"stat": {"exists": True}}, {"rc": 0}),
            ({"stat": {"exists": True}}, {"rc": 1}),
            ({"stat": {"exists": False}}, {"changed": False, "skipped": True}),
        ],
        ids=["answers", "silent", "not-installed"],
    )
    def test_every_warning_names_the_accessibility_grant_and_the_rift_app(
        self, app: Doc, back: Doc
    ) -> None:
        message = self._warning(app, back)

        assert "Accessibility" in message
        assert f"{HOME}/Applications/Rift.app" in message
        assert "~/Library/Logs/rift.log" in message

    def test_the_rescue_ends_the_run_normally_with_the_warning(self) -> None:
        last = _rescue()[-1]

        assert "ansible.builtin.debug" in last
        assert not any("ansible.builtin.fail" in t for t in _rescue())


class TestPlistOwnership:
    def test_the_plist_is_written_only_inside_the_switch_block(self) -> None:
        writers = [
            (ancestors, section)
            for task, _, ancestors, section in _leaves(_WM_TASKS)
            if _writes_plist(task)
        ]

        assert len(writers) == 1
        assert writers[0][1] == "block"
        assert SWITCH_BLOCK in writers[0][0][0]

    def test_nothing_else_creates_or_edits_the_plist_file(self) -> None:
        other_modules = (
            "ansible.builtin.copy",
            "ansible.builtin.lineinfile",
            "ansible.builtin.blockinfile",
            "ansible.builtin.replace",
            "ansible.builtin.file",
        )
        offenders = [
            task["name"]
            for task, *_ in _leaves(_WM_TASKS)
            for module in other_modules
            if module in task
            and "{{ devbox_rift_plist_path }}" in json.dumps(task[module])
            and not _removes_plist(task)
        ]

        assert offenders == []

    def test_the_drift_check_renders_the_switchs_template_without_writing(self) -> None:
        leaves = [task for task, *_ in _leaves(_WM_TASKS)]
        drift = next(t for t in leaves if _checks_plist_drift(t))
        deploy = next(t for t in leaves if _writes_plist(t))

        assert drift["ansible.builtin.template"] == deploy["ansible.builtin.template"]
        assert drift["check_mode"] is True
        assert "check_mode" not in deploy
        assert drift["register"] == "devbox_rift_plist_drift"
        assert _conditions(drift) == ()

    def test_the_drift_check_always_runs_even_in_check_mode(self) -> None:
        assert _ran(_simulate(_WM_TASKS, Machine()), _checks_plist_drift) == [True]
        assert _ran(_simulate(_WM_TASKS, Machine(check_mode=True)), _checks_plist_drift) == [True]

    @pytest.mark.parametrize(
        ("machine", "redeployed"),
        [
            (replace(_HEALTHY, plist_changed=True), True),
            (_HEALTHY, False),
            (Machine(plist_changed=True), True),
            (replace(_HEALTHY, plist_changed=True, spaces_ready=False), False),
        ],
        ids=["drift", "unchanged", "fresh", "drift-without-spaces"],
    )
    def test_a_changed_plist_triggers_a_redeploy_only_where_the_switch_runs(
        self, machine: Machine, *, redeployed: bool
    ) -> None:
        assert _ran(_simulate(_WM_TASKS, machine), _writes_plist) == [redeployed]


def _aerospace_tasks(path: Path) -> list[tuple[Doc, tuple[str, ...]]]:
    return [
        (task, conditions)
        for task, conditions, *_ in _leaves(_task_list(path))
        if _mentions_aerospace(task)
    ]


class TestAerospaceIsNoLongerDeployedOrLaunched:
    @pytest.mark.parametrize("path", [INSTALL_CONFIGS, APPLY_CONFIGS])
    def test_no_task_syncs_bootstraps_or_launches_it(self, path: Path) -> None:
        assert [task["name"] for task, _ in _aerospace_tasks(path)] == []

    def test_the_only_aerospace_tasks_left_are_the_ones_that_start_rift_or_retire_it(self) -> None:
        names = [
            task["name"]
            for task, _, ancestors, _section in _leaves(_WM_TASKS)
            if _mentions_aerospace(task)
            and not any(SWITCH_BLOCK in a or RETIRE_BLOCK in a for a in ancestors)
        ]

        assert names == ["Window manager — check whether AeroSpace is installed"]


class TestRetireAeroSpace:
    def test_the_section_comes_last_after_the_rift_start_and_its_rescue(self) -> None:
        names = [t["name"] for t in _WM_TASKS]
        start = names.index(_switch_block()["name"])
        tail = names[names.index(RETIRE_BLOCK) - 2 :]

        assert tail == [
            "Window manager — check that Rift answers before retiring AeroSpace",
            "Window manager — check whether AeroSpace is installed",
            RETIRE_BLOCK,
            "Window manager — report that AeroSpace waits for Rift",
        ]
        assert names.index(tail[0]) > start

    def test_the_block_steps_are_those_the_probes_know_in_the_stated_order(self) -> None:
        assert [_retire_key(task) for task in _retire_block()["block"]] == _RETIRE_ORDER

    def test_the_block_has_no_rescue_so_a_failed_step_fails_the_run(self) -> None:
        assert set(_retire_block()) == {"name", "when", "tags", "block"}

    def test_the_rift_probe_asks_the_cli_for_workspaces_and_never_fails_or_changes(self) -> None:
        probe = next(t for t in _WM_TASKS if _PROBES_RIFT_ANSWER(t))

        assert _argv(probe) == ["{{ devbox_rift_cli }}", "query", "workspaces"]
        assert probe["failed_when"] is False
        assert probe["changed_when"] is False
        assert probe["check_mode"] is False
        assert _conditions(probe) == ()

    def test_the_installed_check_looks_at_the_application_bundle(self) -> None:
        check = next(t for t in _WM_TASKS if _CHECKS_AEROSPACE_INSTALLED(t))

        assert check["ansible.builtin.stat"]["path"] == AEROSPACE_APP
        assert _conditions(check) == ()

    @pytest.mark.parametrize(
        ("rift_answers", "check_mode", "retires"),
        [(True, False, True), (True, True, False), (False, False, False), (False, True, False)],
        ids=["answers", "answers-in-check-mode", "silent", "silent-in-check-mode"],
    )
    def test_it_runs_only_when_rift_answers_and_not_in_check_mode(
        self, *, rift_answers: bool, check_mode: bool, retires: bool
    ) -> None:
        machine = Machine(rift_answers=rift_answers, check_mode=check_mode)

        assert _retire_ran(_simulate(_WM_TASKS, machine)) is retires

    @pytest.mark.parametrize("check_mode", [False, True])
    def test_the_probe_and_the_installed_check_run_in_every_mode(self, *, check_mode: bool) -> None:
        steps = _simulate(_WM_TASKS, Machine(check_mode=check_mode))

        assert _ran(steps, _PROBES_RIFT_ANSWER) == [True]
        assert _ran(steps, _CHECKS_AEROSPACE_INSTALLED) == [True]

    @pytest.mark.parametrize(
        "machine",
        [
            pytest.param(_HEALTHY, id="healthy-rift-nothing-started"),
            pytest.param(Machine(), id="rift-started-this-run"),
            pytest.param(Machine(aerospace_installed=False), id="not-installed"),
        ],
    )
    def test_it_does_not_depend_on_whether_rift_was_started_in_this_run(
        self, machine: Machine
    ) -> None:
        assert _retire_ran(_simulate(_WM_TASKS, machine))

    def test_a_rift_that_never_answers_leaves_aerospace_installed_and_untouched(self) -> None:
        machine = Machine(
            rift_answers_quickly=False,
            rift_answers_slowly=False,
            rift_answers=False,
            aerospace_retire_running=True,
        )
        assert not _retire_ran(_simulate(_WM_TASKS, machine))

    @pytest.mark.parametrize(
        ("machine", "expected"),
        [
            pytest.param(
                Machine(aerospace_retire_running=True),
                ["probe_running", "quit", "wait_exit", "uninstall_cask", "remove_files", "untap"],
                id="running-and-quits",
            ),
            pytest.param(
                Machine(aerospace_retire_running=True, aerospace_retire_exits=False),
                [
                    "probe_running",
                    "quit",
                    "wait_exit",
                    "terminate",
                    "uninstall_cask",
                    "remove_files",
                    "untap",
                ],
                id="running-and-does-not-quit",
            ),
            pytest.param(
                Machine(),
                ["probe_running", "uninstall_cask", "remove_files", "untap"],
                id="installed-not-running",
            ),
            pytest.param(
                Machine(aerospace_installed=False),
                ["probe_running", "uninstall_cask", "remove_files", "untap"],
                id="app-bundle-gone-cask-still-recorded",
            ),
            pytest.param(
                Machine(aerospace_installed=False, aerospace_retire_running=True),
                ["probe_running", "quit", "wait_exit", "uninstall_cask", "remove_files", "untap"],
                id="running-without-the-app-bundle",
            ),
        ],
    )
    def test_each_step_runs_only_for_the_state_it_answers(
        self, machine: Machine, expected: list[str]
    ) -> None:
        assert _retire_trace(machine) == expected

    def test_the_semantic_order_quit_then_wait_then_terminate_then_uninstall_then_untap(
        self,
    ) -> None:
        order = _RETIRE_ORDER

        assert (
            order.index("probe_running")
            < order.index("quit")
            < order.index("wait_exit")
            < order.index("terminate")
            < order.index("uninstall_cask")
            < order.index("remove_files")
            < order.index("untap")
        )

    def test_it_is_quit_through_its_bundle_identifier_so_its_hidden_windows_come_back(self) -> None:
        quit_task = next(t for t in _retire_block()["block"] if _RETIRE_STEPS["quit"](t))

        assert _argv(quit_task) == [
            "/usr/bin/osascript",
            "-e",
            'tell application id "bobko.aerospace" to quit',
        ]
        assert quit_task["failed_when"] is False
        assert _conditions(quit_task) == ("devbox_aerospace_running_retire.rc == 0",)

    def test_the_exit_is_polled_by_process_name_and_never_fails_the_run(self) -> None:
        wait = next(t for t in _retire_block()["block"] if _RETIRE_STEPS["wait_exit"](t))

        assert _argv(wait) == ["pgrep", "-x", "AeroSpace"]
        assert wait["until"] == "devbox_aerospace_exit_retire.rc != 0"
        assert wait["retries"] == 10
        assert wait["delay"] == 1
        assert wait["failed_when"] is False
        assert wait["changed_when"] is False
        assert _conditions(wait) == ("devbox_aerospace_running_retire.rc == 0",)

    @pytest.mark.parametrize(
        ("wait_result", "terminates"),
        [
            ({"rc": 0}, True),
            ({"rc": 1}, False),
            ({"skipped": True, "changed": False}, False),
        ],
        ids=["still-running", "exited", "wait-skipped"],
    )
    def test_it_is_terminated_only_when_the_wait_saw_it_still_running(
        self, wait_result: Doc, *, terminates: bool
    ) -> None:
        terminate = next(t for t in _retire_block()["block"] if _RETIRE_STEPS["terminate"](t))

        assert (
            _holds(_conditions(terminate), {"devbox_aerospace_exit_retire": wait_result})
            is terminates
        )
        assert terminate["failed_when"] is False

    def test_the_cask_removal_is_unconditional_inside_the_block_and_runs_before_the_untap(
        self,
    ) -> None:
        block = _retire_block()["block"]
        cask = next(t for t in block if _RETIRE_STEPS["uninstall_cask"](t))
        tap = next(t for t in block if _RETIRE_STEPS["untap"](t))

        assert cask["community.general.homebrew_cask"] == {"name": "aerospace", "state": "absent"}
        assert _conditions(cask) == ()
        assert cask["environment"]["PATH"].startswith("/opt/homebrew/bin:")
        assert block.index(cask) < block.index(tap)

    @pytest.mark.parametrize("installed", [True, False])
    @pytest.mark.parametrize("running", [True, False])
    def test_the_cask_is_removed_whether_or_not_the_app_bundle_exists(
        self, *, installed: bool, running: bool
    ) -> None:
        machine = Machine(aerospace_installed=installed, aerospace_retire_running=running)

        trace = _retire_trace(machine)

        assert "uninstall_cask" in trace
        assert trace.index("uninstall_cask") < trace.index("untap")

    def test_the_config_and_the_layout_engines_state_are_removed_and_nothing_wider(self) -> None:
        removal = next(t for t in _retire_block()["block"] if _RETIRE_STEPS["remove_files"](t))
        context: Doc = {
            "devbox_paths": {"dotfiles_root_dir": "/dotfiles"},
            "ansible_facts": {"env": {"HOME": HOME}},
        }
        paths = [_render_env().from_string(item).render(**context) for item in removal["loop"]]

        assert removal["ansible.builtin.file"] == {"path": "{{ item }}", "state": "absent"}
        assert paths == ["/dotfiles/.config/aerospace", f"{HOME}/.local/state/aerospace-layouts"]
        assert _conditions(removal) == ()

    def test_the_tap_is_removed_unconditionally(self) -> None:
        tap = next(t for t in _retire_block()["block"] if _RETIRE_STEPS["untap"](t))

        assert tap["community.general.homebrew_tap"] == {
            "name": "nikitabobko/tap",
            "state": "absent",
        }
        assert tap["environment"]["PATH"].startswith("/opt/homebrew/bin:")
        assert _conditions(tap) == ()

    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_no_brew_list_installs_the_tap_or_the_cask_the_retirement_removes(
        self, profile: str
    ) -> None:
        listed = [
            item
            for key, value in _profile_vars(profile).items()
            if "brew" in key and isinstance(value, list)
            for item in value
            if isinstance(item, str)
        ]

        assert "FelixKratz/formulae" in listed
        assert not [item for item in listed if "nikitabobko" in item or "aerospace" in item.lower()]

    @pytest.mark.parametrize(
        ("rift_answers", "installed", "reported"),
        [(False, True, True), (False, False, False), (True, True, False), (True, False, False)],
        ids=["waiting", "nothing-to-wait-for", "retired-this-run", "never-installed"],
    )
    def test_the_waiting_message_shows_only_when_rift_is_silent_and_aerospace_installed(
        self, *, rift_answers: bool, installed: bool, reported: bool
    ) -> None:
        machine = Machine(rift_answers=rift_answers, aerospace_installed=installed)

        steps = _simulate(_WM_TASKS, machine)

        assert _ran(steps, _REPORTS_AEROSPACE_WAITING) == [reported]

    def test_the_waiting_message_says_why_and_when_it_goes(self) -> None:
        task = next(t for t in _WM_TASKS if _REPORTS_AEROSPACE_WAITING(t))
        message = " ".join(task["ansible.builtin.debug"]["msg"].split())

        assert message == (
            "AeroSpace was not removed, because Rift does not answer yet. "
            "The first run after Rift starts removes it."
        )

    def test_the_waiting_message_is_not_gated_on_check_mode(self) -> None:
        machine = Machine(rift_answers=False, check_mode=True)

        assert _ran(_simulate(_WM_TASKS, machine), _REPORTS_AEROSPACE_WAITING) == [True]

    def test_the_retirement_follows_the_start_so_the_login_item_is_unregistered_first(self) -> None:
        steps = _simulate(_WM_TASKS, Machine(aerospace_login_item_on=True))
        unregister = _index(steps, _aerospace_reload)
        first_retire = next(i for i, s in enumerate(steps) if _in_block(s, RETIRE_BLOCK))

        assert unregister < first_retire


_FACT_TASKS: Final = [
    t for t in _WM_TASKS if "ansible.builtin.set_fact" in t and "resolve" in t["name"]
]


def _facts(home: str = HOME) -> dict[str, str]:
    env = _render_env()
    context: Doc = {
        "ansible_facts": {"env": {"HOME": home, "PATH": "/usr/bin"}, "user_uid": USER_UID},
        "devbox_packages": {"rift": _PIN},
        "devbox_gh_release_asset": _RELEASE_ASSET,
    }
    facts: dict[str, str] = {}
    for task in _FACT_TASKS:
        for key, expression in task["ansible.builtin.set_fact"].items():
            facts[key] = env.from_string(expression).render(**context, **facts)
    return facts


def _render_plist(**overrides: object) -> Doc:
    context: Doc = {
        "ansible_facts": {"env": {"HOME": HOME}},
        "devbox_rift_app": _facts()["devbox_rift_app"],
        **overrides,
    }
    text = _render_env().from_string(PLIST_TEMPLATE.read_text(encoding="utf-8")).render(**context)
    return plistlib.loads(text.encode("utf-8"))


class TestLaunchAgent:
    def test_the_label_is_the_service_the_tasks_address(self) -> None:
        facts = _facts()

        assert _render_plist()["Label"] == SERVICE_LABEL
        assert facts["devbox_rift_service"] == f"gui/{USER_UID}/{SERVICE_LABEL}"
        assert (
            facts["devbox_rift_plist_path"] == f"{HOME}/Library/LaunchAgents/{SERVICE_LABEL}.plist"
        )

    def test_it_runs_the_installed_bundle_with_restore_and_nothing_else(self) -> None:
        assert _render_plist()["ProgramArguments"] == [
            f"{HOME}/Applications/Rift.app/Contents/MacOS/rift",
            "--restore",
        ]

    def test_the_program_path_is_the_one_the_installer_checks_for(self) -> None:
        inspect = next(t for t in _WM_TASKS if "inspect the installed Rift" in t["name"])
        rendered = [_render_env().from_string(item).render(**_facts()) for item in inspect["loop"]]

        assert _render_plist()["ProgramArguments"][0] in rendered

    def test_only_a_crash_is_restarted(self) -> None:
        plist = _render_plist()

        assert plist["RunAtLoad"] is True
        assert plist["KeepAlive"] == {"Crashed": True}

    def test_both_streams_go_to_the_log_the_playbook_names(self) -> None:
        plist = _render_plist()
        log = f"{HOME}/Library/Logs/rift.log"

        assert plist["StandardOutPath"] == log
        assert plist["StandardErrorPath"] == log

    def test_the_path_lets_exec_bindings_find_user_and_homebrew_tools(self) -> None:
        path = _render_plist()["EnvironmentVariables"]["PATH"].split(":")

        assert path[0] == f"{HOME}/.local/bin"
        assert "/opt/homebrew/bin" in path

    def test_it_loads_only_in_a_gui_session(self) -> None:
        assert _render_plist()["LimitLoadToSessionType"] == "Aqua"

    def test_a_home_with_a_space_stays_one_program_path(self) -> None:
        app = "/Users/Test User/Applications/Rift.app"
        plist = _render_plist(
            devbox_rift_app=app, ansible_facts={"env": {"HOME": "/Users/Test User"}}
        )

        assert plist["ProgramArguments"] == [f"{app}/Contents/MacOS/rift", "--restore"]
        assert plist["StandardOutPath"] == "/Users/Test User/Library/Logs/rift.log"

    def test_every_directory_the_deployment_writes_into_is_created_first(self) -> None:
        facts = _facts()
        env = _render_env()
        directories = {
            env.from_string(item).render(**facts)
            for task, *_ in _leaves(_WM_TASKS)
            if task.get("ansible.builtin.file", {}).get("state") == "directory"
            for item in task["loop"]
        }
        written = [
            Path(facts["devbox_rift_app"]).parent,
            Path(facts["devbox_rift_cli"]).parent,
            Path(facts["devbox_rift_marker"]).parent,
            Path(facts["devbox_rift_conf_dir"]),
            Path(facts["devbox_rift_plist_path"]).parent,
            Path(_render_plist()["StandardOutPath"]).parent,
        ]

        assert {str(p) for p in written} <= directories


class TestPinAndInstaller:
    def test_the_pin_has_exactly_the_documented_fields(self) -> None:
        assert set(_PIN) == {"repository", "version", "asset"}

    def test_no_task_reads_a_digest_from_the_pin(self) -> None:
        assert "rift.sha256" not in json.dumps(_WM_TASKS)

    def test_repository_is_owner_slash_name_and_version_is_a_release_number(self) -> None:
        assert re.fullmatch(r"[\w.-]+/[\w.-]+", _PIN["repository"])
        assert re.fullmatch(r"\d+\.\d+\.\d+", _PIN["version"])

    def test_asset_template_carries_the_version_placeholder_once(self) -> None:
        assert _PIN["asset"].count("{version}") == 1

    def test_the_resolved_asset_is_a_plain_file_name(self) -> None:
        name = _facts()["devbox_rift_asset_name"]

        assert name == _PIN["asset"].replace("{version}", _PIN["version"])
        assert re.fullmatch(r"[A-Za-z0-9._-]+", name)
        assert "{" not in name
        assert _PIN["version"] in name

    def test_the_download_url_is_the_looked_up_asset_url_over_https(self) -> None:
        url = _facts()["devbox_rift_url"]

        assert url == _RELEASE_ASSET["browser_download_url"]
        assert url.startswith("https://")

    def test_the_sha256_is_the_looked_up_digest_without_its_algorithm_prefix(self) -> None:
        assert _facts()["devbox_rift_sha256"] == _RELEASE_SHA256

    @staticmethod
    def _lookup() -> Doc:
        return next(t for t in _WM_TASKS if "ansible.builtin.include_tasks" in t)

    def test_the_lookup_asks_for_the_pinned_tag_and_the_resolved_asset_name(self) -> None:
        facts = _facts()
        env = _render_env()
        context: Doc = {"devbox_packages": {"rift": _PIN}, **facts}

        rendered = {
            key: env.from_string(value).render(**context)
            for key, value in self._lookup()["vars"].items()
        }

        assert rendered == {
            "devbox_gh_release_repository": _PIN["repository"],
            "devbox_gh_release_tag": f"v{_PIN['version']}",
            "devbox_gh_release_asset_name": facts["devbox_rift_asset_name"],
        }

    def test_the_lookup_includes_the_shared_resolver_under_the_tags_the_install_runs_under(
        self,
    ) -> None:
        lookup = self._lookup()
        included = lookup["ansible.builtin.include_tasks"]

        assert included["file"] == "{{ role_path }}/tasks/darwin/resolve_github_release_asset.yml"
        assert set(lookup["tags"]) == {"wm", "rift"}
        assert set(included["apply"]["tags"]) == {"wm", "rift"}

    def test_the_facts_follow_the_lookup_and_precede_every_use_of_the_url_and_digest(self) -> None:
        names = [str(t["name"]) for t in _WM_TASKS]
        paths = names.index(next(n for n in names if "resolve Rift paths" in n))
        lookup = names.index(self._lookup()["name"])
        users = [
            i
            for i, t in enumerate(_WM_TASKS)
            if re.search(r"devbox_rift_(url|sha256)\b", json.dumps(t))
        ]

        assert paths < lookup < users[0]
        assert "ansible.builtin.set_fact" in _WM_TASKS[users[0]]

    def test_the_paths_resolve_under_home(self) -> None:
        facts = _facts()

        assert facts["devbox_rift_app"] == f"{HOME}/Applications/Rift.app"
        assert facts["devbox_rift_cli"] == f"{HOME}/.local/bin/rift-cli"
        assert facts["devbox_rift_conf_dir"] == f"{HOME}/.config/rift"
        assert facts["devbox_rift_marker"] == f"{HOME}/.local/share/rift/.release-digest"

    @staticmethod
    def _pin_guard() -> list[str]:
        task = next(t for t in _WM_TASKS if "malformed Rift pin" in t["name"])
        return task["ansible.builtin.assert"]["that"]

    @staticmethod
    def _install_block() -> Doc:
        return next(t for t in _WM_TASKS if INSTALL_BLOCK in t["name"])

    def test_a_well_formed_pin_passes_the_pin_assertion(self) -> None:
        env = _logic_env()
        context: Doc = {
            "devbox_packages": {"rift": _PIN},
            "devbox_rift_asset_name": _facts()["devbox_rift_asset_name"],
        }

        assert all(env.compile_expression(expr)(**context) for expr in self._pin_guard())

    @pytest.mark.parametrize(
        "asset",
        [
            "",
            "../rift.tar.gz",
            "dir/rift.tar.gz",
            "rift tar.gz",
            "rift.tar.gz;rm",
            "https://x/rift.tar.gz",
            "rift.tar.gz\n",
        ],
        ids=[
            "empty",
            "parent",
            "subdirectory",
            "space",
            "shell-metachar",
            "url",
            "trailing-newline",
        ],
    )
    def test_an_asset_that_is_not_a_plain_file_name_is_refused(self, asset: str) -> None:
        env = _logic_env()
        context: Doc = {"devbox_packages": {"rift": _PIN}, "devbox_rift_asset_name": asset}

        assert not all(env.compile_expression(expr)(**context) for expr in self._pin_guard())

    def test_the_download_checks_the_looked_up_sha256_of_the_looked_up_url(self) -> None:
        download = next(
            t for t in self._install_block()["block"] if "ansible.builtin.get_url" in t
        )["ansible.builtin.get_url"]
        context: Doc = {"devbox_packages": {"rift": _PIN}, **_facts()}
        env = _render_env()

        assert env.from_string(download["checksum"]).render(**context) == (
            f"sha256:{_RELEASE_SHA256}"
        )
        assert (
            env.from_string(download["url"]).render(**context)
            == (_RELEASE_ASSET["browser_download_url"])
        )
        assert download.get("validate_certs", True) is True
        assert download["dest"].startswith("{{ devbox_rift_staging.path }}/")

    def test_the_download_happens_before_anything_is_unpacked_or_replaced(self) -> None:
        block = self._install_block()["block"]
        modules = [
            next(key for key in task if key.startswith("ansible.builtin.")) for task in block
        ]
        unpack = next(
            i for i, task in enumerate(block) if _argv(task)[:2] == ["/usr/bin/tar", "-xzf"]
        )
        first_replace = next(
            i
            for i, task in enumerate(block)
            if _argv(task)[:1] in (["/usr/bin/ditto"], ["/bin/mv"])
        )

        assert modules.index("ansible.builtin.get_url") < unpack < first_replace

    @pytest.mark.parametrize(("app_installed", "aside_ran"), [(True, True), (False, False)])
    def test_a_first_install_has_no_bundle_to_move_aside_but_still_places_the_new_one(
        self, *, app_installed: bool, aside_ran: bool
    ) -> None:
        steps = _simulate(_WM_TASKS, Machine(current=False, app_installed=app_installed))
        aside = [s.ran for s in steps if _argv(s.task)[-1:] == ["{{ devbox_rift_app }}.old"]]
        place = [
            s.ran for s in steps if _argv(s.task)[:2] == ["/bin/mv", "{{ devbox_rift_app }}.new"]
        ]

        assert aside == [aside_ran]
        assert place == [True]

    def test_the_archive_is_unpacked_with_the_system_tar_from_staging_into_staging(self) -> None:
        block = self._install_block()["block"]
        argv = next(_argv(t) for t in block if _argv(t)[:2] == ["/usr/bin/tar", "-xzf"])
        download = next(t for t in block if "ansible.builtin.get_url" in t)[
            "ansible.builtin.get_url"
        ]

        assert argv[2] == download["dest"]
        assert argv[3:] == ["-C", "{{ devbox_rift_staging.path }}"]
        assert not any("ansible.builtin.unarchive" in t for t in block)

    def test_the_installed_bundle_is_inspected_before_it_is_moved_aside_and_only_then_moved(
        self,
    ) -> None:
        block = self._install_block()["block"]
        inspect = next(
            i for i, t in enumerate(block) if t.get("register") == "devbox_rift_app_before"
        )
        aside = next(
            i
            for i, t in enumerate(block)
            if _argv(t)[:3] == ["/bin/mv", "{{ devbox_rift_app }}", "{{ devbox_rift_app }}.old"]
        )
        conditions = _conditions(block[aside])

        assert inspect < aside
        assert block[inspect]["ansible.builtin.stat"]["path"] == "{{ devbox_rift_app }}"
        assert _holds(conditions, {"devbox_rift_app_before": {"stat": {"exists": True}}})
        assert not _holds(conditions, {"devbox_rift_app_before": {"stat": {"exists": False}}})

    def test_a_running_rift_is_saved_and_has_exited_before_the_bundle_moves(self) -> None:
        block = self._install_block()["block"]
        first_move = next(i for i, t in enumerate(block) if _argv(t)[:1] == ["/bin/mv"])
        save = next(i for i, t in enumerate(block) if _SAVE_AND_EXIT(t))
        wait = next(i for i, t in enumerate(block) if _argv(t)[:2] == ["pgrep", "-x"])

        assert save < wait < first_move

    def test_the_release_digest_is_recorded_last_so_a_failed_install_is_retried(self) -> None:
        block = self._install_block()["block"]
        marker = next(
            i
            for i, t in enumerate(block)
            if t.get("ansible.builtin.copy", {}).get("dest") == "{{ devbox_rift_marker }}"
        )
        cli = next(
            i
            for i, t in enumerate(block)
            if t.get("ansible.builtin.copy", {}).get("dest") == "{{ devbox_rift_cli }}"
        )
        in_place = next(
            i
            for i, t in enumerate(block)
            if _argv(t)[:2] == ["/bin/mv", "{{ devbox_rift_app }}.new"]
        )

        assert in_place < cli < marker
        assert not any("ansible.builtin.copy" in t for t in block[marker + 1 :])

    def test_the_marker_holds_the_bare_looked_up_digest(self) -> None:
        block = self._install_block()["block"]
        marker = next(
            t
            for t in block
            if t.get("ansible.builtin.copy", {}).get("dest") == "{{ devbox_rift_marker }}"
        )

        content = (
            _render_env().from_string(marker["ansible.builtin.copy"]["content"]).render(**_facts())
        )

        assert content == f"{_RELEASE_SHA256}\n"

    def test_a_failed_install_puts_the_previous_bundle_back_and_fails_the_run(self) -> None:
        rescue = self._install_block()["rescue"]
        inspect = next(t for t in rescue if t.get("register") == "devbox_rift_rescue_bundles")
        restore = next(t for t in rescue if _argv(t)[:1] == ["/bin/mv"])
        paths = [
            _render_env().from_string(item).render(devbox_rift_app="/a/Rift.app")
            for item in inspect["loop"]
        ]

        assert paths == ["/a/Rift.app.old", "/a/Rift.app"]
        assert rescue.index(inspect) < rescue.index(restore)
        assert _argv(restore) == ["/bin/mv", "{{ devbox_rift_app }}.old", "{{ devbox_rift_app }}"]
        assert "ansible.builtin.fail" in rescue[-1]

    @pytest.mark.parametrize(
        ("old_exists", "app_exists", "restores"),
        [(True, False, True), (True, True, False), (False, False, False), (False, True, False)],
        ids=["old-only", "both", "neither", "app-only"],
    )
    def test_the_previous_bundle_is_restored_only_when_it_exists_and_the_app_is_missing(
        self, *, old_exists: bool, app_exists: bool, restores: bool
    ) -> None:
        rescue = self._install_block()["rescue"]
        restore = next(t for t in rescue if _argv(t)[:1] == ["/bin/mv"])
        context: Doc = {
            "devbox_rift_rescue_bundles": {
                "results": [{"stat": {"exists": old_exists}}, {"stat": {"exists": app_exists}}]
            }
        }

        assert _holds(_conditions(restore), context) is restores

    def test_staging_and_the_half_copied_bundle_are_removed_on_every_path(self) -> None:
        removal = self._install_block()["always"][0]

        assert removal["ansible.builtin.file"] == {"path": "{{ item }}", "state": "absent"}
        assert any("devbox_rift_staging.path" in item for item in removal["loop"])
        assert "{{ devbox_rift_app }}.new" in removal["loop"]
        assert removal["when"] == "item | length > 0"

    def test_the_staging_removal_survives_a_staging_directory_that_was_never_made(self) -> None:
        loop = self._install_block()["always"][0]["loop"]

        rendered = [
            _logic_env()
            .from_string(item)
            .render(devbox_rift_staging={}, devbox_rift_app="/a/Rift.app")
            for item in loop
        ]

        assert sorted(rendered) == ["", "/a/Rift.app.new"]

    @pytest.mark.parametrize(
        ("installed", "marker", "expected"),
        [
            ((True, True), _RELEASE_SHA256 + "\n", "True"),
            ((True, True), _RELEASE_SHA256, "True"),
            ((True, True), "0" * 64 + "\n", "False"),
            ((True, True), _RELEASE_SHA256.upper() + "\n", "False"),
            ((True, True), _RELEASE_SHA256[:-1] + "\n", "False"),
            ((True, True), f"sha256:{_RELEASE_SHA256}\n", "False"),
            ((True, True), "", "False"),
            ((True, False), _RELEASE_SHA256 + "\n", "False"),
            ((False, True), _RELEASE_SHA256 + "\n", "False"),
            ((False, False), _RELEASE_SHA256 + "\n", "False"),
        ],
        ids=[
            "current",
            "no-newline",
            "other-digest",
            "uppercase",
            "truncated",
            "algorithm-prefixed",
            "empty-marker",
            "cli-missing",
            "app-missing",
            "both-missing",
        ],
    )
    def test_the_pinned_rift_counts_as_installed_only_with_both_files_and_the_digest(
        self, installed: tuple[bool, bool], marker: str, expected: str
    ) -> None:
        decide = next(t for t in _WM_TASKS if "decide whether" in t["name"])
        expression = decide["ansible.builtin.set_fact"]["devbox_rift_is_current"]
        context: Doc = {
            "devbox_rift_sha256": _RELEASE_SHA256,
            "devbox_rift_installed_files": {
                "results": [{"stat": {"exists": flag}} for flag in installed]
            },
            "devbox_rift_marker_content": {"content": base64.b64encode(marker.encode()).decode()},
        }

        assert _logic_env().from_string(expression).render(**context) == expected

    def test_a_missing_marker_file_counts_as_not_installed(self) -> None:
        decide = next(t for t in _WM_TASKS if "decide whether" in t["name"])
        expression = decide["ansible.builtin.set_fact"]["devbox_rift_is_current"]
        context: Doc = {
            "devbox_rift_sha256": _RELEASE_SHA256,
            "devbox_rift_installed_files": {"results": [{"stat": {"exists": True}}] * 2},
            "devbox_rift_marker_content": {"failed": True, "msg": "file not found"},
        }

        assert _logic_env().from_string(expression).render(**context) == "False"

    def test_the_install_block_is_skipped_for_a_current_install_and_in_check_mode(self) -> None:
        def block_ran(machine: Machine) -> bool:
            steps = _simulate(_WM_TASKS, machine)
            return any(s.ran for s in steps if _in_block(s, INSTALL_BLOCK) and s.section == "block")

        assert block_ran(Machine(current=False)) is True
        assert block_ran(Machine(current=True)) is False
        assert block_ran(Machine(current=False, check_mode=True)) is False

    def test_a_homebrew_rift_stops_the_run(self) -> None:
        refuse = next(t for t in _WM_TASKS if "alongside a Homebrew Rift" in t["name"])

        assert "ansible.builtin.fail" in refuse
        assert _holds(_conditions(refuse), {"devbox_rift_brew": {"rc": 0}})
        assert not _holds(_conditions(refuse), {"devbox_rift_brew": {"rc": 1}})


class TestSpacesSetting:
    @staticmethod
    def _task() -> Doc:
        return next(t for t in _WM_TASKS if "community.general.osx_defaults" in t)

    def test_rift_always_wants_separate_spaces_so_spans_displays_is_the_literal_false(self) -> None:
        value = self._task()["community.general.osx_defaults"]["value"]

        assert value is False

    def test_the_setting_is_the_spaces_domain_key(self) -> None:
        defaults = self._task()["community.general.osx_defaults"]

        assert (defaults["domain"], defaults["key"], defaults["type"]) == (
            "com.apple.spaces",
            "spans-displays",
            "bool",
        )

    def test_a_change_notifies_a_handler_that_exists_and_says_rift_needs_the_setting(self) -> None:
        handler = next(h for h in _task_list(HANDLERS) if h["name"] == self._task()["notify"])

        message = " ".join(
            _logic_env().from_string(handler["ansible.builtin.debug"]["msg"]).render().split()
        )

        assert "changed (Rift needs it on)" in message
        assert message.endswith("Log out and back in for it to take effect.")
        assert "devbox_wm" not in message
