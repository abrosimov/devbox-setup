"""Behaviour of the Hammerspoon keys help: Rift bindings and the frontmost app's menu shortcuts.

keys_help_model is plain Lua with no hs.* calls, so it runs under the `lua` interpreters that
tests/deploy/conftest.py finds: Rift config text goes in, the model and the HTML page come out as
JSON. keys_help is the hs side; it runs against the fake `hs` of lua/keys_help_hs.lua, which
records what the module asked Hammerspoon to do, answers getMenuItems only when a step says so and
keeps one fake clock. The pure app-menu part is tested in test_keys_help_menus_lua.py. The real Rift
config template is rendered the way test_rift_deploy.py renders it, so a binding added there has
to appear on the sheet.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Final, Protocol

import pytest
import yaml
from jinja2 import Environment, StrictUndefined, select_autoescape

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None
type Doc = dict[str, JsonValue]
type Rows = list[tuple[str, str]]
type Sheet = list[tuple[str, Rows]]


class RunLua(Protocol):
    def __call__(self, script: str, data: JsonValue = None, /) -> JsonValue: ...


ROOT: Final = Path(__file__).resolve().parents[2]
ROLE: Final = ROOT / "roles/devbox"
HAMMERSPOON: Final = ROLE / "files/.hammerspoon"
MODEL: Final = str(HAMMERSPOON / "modules/keys_help_model.lua")
CONFIG_TEMPLATE: Final = ROLE / "templates/darwin/.config/rift/config.toml.j2"
DEFAULTS_DIR: Final = ROLE / "defaults/main"
PROFILES_DIR: Final = ROOT / "profiles"
PROFILE_NAMES: Final = ("personal", "work")

EXTERNAL_REFERENCE: Final = re.compile(
    r"https?:|src=|href=|url\(|@import|<link|<script|<img|<iframe"
)

ELLIPSIS: Final = "\u2026"
EM_DASH: Final = "\u2014"
ENTER: Final = "\u21a9"
TAB: Final = "\u21e5"
BACKSPACE: Final = "\u232b"
DELETE: Final = "\u2326"
LEFT: Final = "\u2190"
UP: Final = "\u2191"
RIGHT: Final = "\u2192"
DOWN: Final = "\u2193"

SERVICE_TITLE: Final = f"Mode: service {EM_DASH} entered with Super + Shift + ;"
DEFAULT_SHEET: Final[Sheet] = [
    (
        "Focus",
        [
            ("Super + J / S", "focus left"),
            ("Super + I / E", "focus up"),
            ("Super + L / F", "focus right"),
            ("Super + , / C", "focus down"),
        ],
    ),
    (
        "Move windows",
        [
            ("Super + Shift + J / S", "move window left"),
            ("Super + Shift + I / E", "move window up"),
            ("Super + Shift + L / F", "move window right"),
            ("Super + Shift + , / C", "move window down"),
        ],
    ),
    (
        "Join windows",
        [
            ("Super + Cmd + J / S", "join window left"),
            ("Super + Cmd + I / E", "join window up"),
            ("Super + Cmd + L / F", "join window right"),
            ("Super + Cmd + , / C", "join window down"),
        ],
    ),
    (
        "Master-stack",
        [
            (f"Super + {ENTER}", "promote to master"),
            ("Super + Shift + -", "master count -1"),
            ("Super + Shift + =", "master count +1"),
        ],
    ),
    (
        "Windows",
        [
            ("Super + Z", "toggle fullscreen"),
            ("Super + T", "toggle floating"),
            ("Super + -", "shrink window"),
            ("Super + =", "grow window"),
            ("Super + 0", "balance"),
        ],
    ),
    (
        "Workspaces",
        [
            (f"Super + 1{ELLIPSIS}9", f"switch to workspace 1{ELLIPSIS}9"),
            (f"Super + Shift + 1{ELLIPSIS}9", f"move window to workspace 1{ELLIPSIS}9"),
            (f"Super + {TAB}", "switch to last workspace"),
            (f"Super + Shift + {TAB}", "move workspace to right display"),
        ],
    ),
    ("Modes", [("Super + Shift + ;", "enter service mode")]),
    (
        "Launchers",
        [
            ("Super + Shift + B", "launch Zen"),
            (f"Cmd + Shift + {ENTER}", "launch kitty"),
        ],
    ),
    (
        SERVICE_TITLE,
        [
            ("Esc", "reload config then leave mode"),
            ("F", "toggle floating then leave mode"),
        ],
    ),
]


def _doc(value: JsonValue) -> Doc:
    assert isinstance(value, dict), value
    return value


def _items(value: JsonValue) -> list[JsonValue]:
    assert isinstance(value, list), value
    return value


def _text(value: JsonValue) -> str:
    assert isinstance(value, str), value
    return value


def _mapping(path: Path) -> Doc:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def _render_rift(profile: str = "personal", **overrides: JsonValue) -> str:
    variables: Doc = {}
    for path in sorted(DEFAULTS_DIR.glob("*.yml")):
        variables.update(_mapping(path))
    variables.update(_mapping(PROFILES_DIR / f"{profile}.yml"))
    env = Environment(
        undefined=StrictUndefined,
        trim_blocks=True,
        keep_trailing_newline=True,
        autoescape=select_autoescape(default_for_string=False),
    )
    template = env.from_string(CONFIG_TEMPLATE.read_text(encoding="utf-8"))
    facts: Doc = {"ansible_facts": {"env": {"HOME": "/Users/tester"}}}
    return template.render(**{**facts, **variables, **overrides})


def _eval(run_lua: RunLua, expression: str, **data: JsonValue) -> JsonValue:
    script = f"local m = dofile(DATA.model)\nprint(encode({expression}))"
    return run_lua(script, {"model": MODEL, **data})


def _parse(run_lua: RunLua, text: JsonValue) -> JsonValue:
    return _eval(run_lua, "m.parse_value(DATA.text)", text=text)


def _build(run_lua: RunLua, text: JsonValue) -> Doc:
    return _doc(_eval(run_lua, "m.build(DATA.text)", text=text))


def _groups(model: Doc) -> list[Doc]:
    return [_doc(group) for group in _items(model["groups"])]


def _sheet_of(model: Doc) -> Sheet:
    sheet: Sheet = []
    for group in _groups(model):
        rows = [
            (_text(_doc(row)["key_text"]), _text(_doc(row)["action"]))
            for row in _items(group["rows"])
        ]
        sheet.append((_text(group["title"]), rows))
    return sheet


def _sheet(run_lua: RunLua, text: JsonValue) -> Sheet:
    return _sheet_of(_build(run_lua, text))


def _join(lines: list[str]) -> str:
    return "\n".join(lines)


def _keys(*lines: str) -> str:
    return _join(["[keys]", *lines]) + "\n"


def _rows(run_lua: RunLua, *lines: str) -> Rows:
    sheet = _sheet(run_lua, _keys(*lines))
    assert len(sheet) == 1, sheet
    return sheet[0][1]


def _titles(run_lua: RunLua, text: str) -> list[str]:
    return [title for title, _ in _sheet(run_lua, text)]


def _key_column(rows: Rows) -> str:
    return "".join(key for key, _ in rows)


def _digit_lines(
    digits: list[int], args: list[int], name: str = "switch_to_workspace", prefix: str = "super"
) -> list[str]:
    return [
        f'"{prefix} + {digit}" = {{ {name} = {arg} }}'
        for digit, arg in zip(digits, args, strict=True)
    ]


def _html(run_lua: RunLua, model_expression: str, **data: JsonValue) -> str:
    return _text(_eval(run_lua, f"m.html({model_expression})", **data))


def _html_of(run_lua: RunLua, text: str) -> str:
    return _html(run_lua, "m.build(DATA.text)", text=text)


def _describe(run_lua: RunLua, action: str) -> JsonValue:
    return _eval(run_lua, "m.describe(m.parse_value(DATA.text))", text=action)


class TestParseValue:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ('"abc"', "abc"),
            ('""', ""),
            (r'"say \"hi\""', 'say "hi"'),
            (r'"back\\slash"', "back\\slash"),
            (r'"tab\there"', "tab\there"),
            (r'"line\nbreak"', "line\nbreak"),
            (r'"\u00e9"', "\u00e9"),
            (r'"\u00E9"', "\u00e9"),
            (r'"\U0001F600"', "\U0001f600"),
            ('"a # not a comment"', "a # not a comment"),
            (r"'C:\path\n'", r"C:\path\n"),
            ("'it is \"quoted\"'", 'it is "quoted"'),
            ('  "padded"', "padded"),
        ],
    )
    def test_strings(self, run_lua: RunLua, text: str, expected: str) -> None:
        assert _parse(run_lua, text) == expected

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("0", 0),
            ("42", 42),
            ("-5", -5),
            ("+3", 3),
            ("1_000", 1000),
            ("-1_000_000", -1_000_000),
            ("0.6", 0.6),
            ("-0.5", -0.5),
            ("1_0.5", 10.5),
        ],
    )
    def test_numbers(self, run_lua: RunLua, text: str, expected: float) -> None:
        assert _parse(run_lua, text) == expected

    @pytest.mark.parametrize(("text", "expected"), [("true", True), ("false", False)])
    def test_booleans(self, run_lua: RunLua, text: str, *, expected: bool) -> None:
        assert _parse(run_lua, text) is expected

    @pytest.mark.parametrize("word", ["default", "snake_case", "kebab-case", "Mixed9"])
    def test_a_bare_word_is_a_string(self, run_lua: RunLua, word: str) -> None:
        assert _parse(run_lua, word) == word

    def test_an_inline_table_keeps_its_keys_in_source_order(self, run_lua: RunLua) -> None:
        value = _doc(_parse(run_lua, '{ z = 1, a = "x", m = true }'))

        assert value["kind"] == "table"
        assert value["keys"] == ["z", "a", "m"]
        assert value["values"] == {"z": 1, "a": "x", "m": True}

    def test_quoted_keys_may_hold_spaces(self, run_lua: RunLua) -> None:
        value = _doc(_parse(run_lua, "{ \"a b\" = 1, 'c d' = 2 }"))

        assert value["keys"] == ["a b", "c d"]
        assert value["values"] == {"a b": 1, "c d": 2}

    def test_a_repeated_key_is_listed_once_and_the_last_value_wins(self, run_lua: RunLua) -> None:
        value = _doc(_parse(run_lua, "{ a = 1, a = 2 }"))

        assert value["keys"] == ["a"]
        assert value["values"] == {"a": 2}

    @pytest.mark.parametrize("text", ["{}", "{  }"])
    def test_an_empty_inline_table_has_no_keys(self, run_lua: RunLua, text: str) -> None:
        value = _doc(_parse(run_lua, text))

        assert value["kind"] == "table"
        assert value["keys"] == []

    @pytest.mark.parametrize("text", ["[]", "[  ]"])
    def test_an_empty_array_has_no_items(self, run_lua: RunLua, text: str) -> None:
        value = _doc(_parse(run_lua, text))

        assert value["kind"] == "array"
        assert value["items"] == []

    def test_an_array_may_mix_strings_tables_and_arrays(self, run_lua: RunLua) -> None:
        value = _doc(_parse(run_lua, '[ "a", { x = 1 }, [1, 2], 3, true ]'))

        assert value["kind"] == "array"
        items = _items(value["items"])
        assert items[0] == "a"
        assert _doc(items[1])["values"] == {"x": 1}
        assert _doc(items[2])["items"] == [1, 2]
        assert items[3:] == [3, True]

    def test_an_array_may_end_with_a_comma(self, run_lua: RunLua) -> None:
        value = _doc(_parse(run_lua, '["a", "b",]'))

        assert value["items"] == ["a", "b"]

    def test_tables_nest_inside_tables(self, run_lua: RunLua) -> None:
        value = _doc(_parse(run_lua, "{ outer = { inner = [1] } }"))

        outer = _doc(_doc(value["values"])["outer"])
        assert outer["keys"] == ["inner"]

    @pytest.mark.parametrize(
        "text",
        [
            '"abc',
            "'abc",
            '"abc\\',
            r'"bad \x escape"',
            r'"\u12"',
            r'"\u12G4"',
            "{ a = 1",
            "{ a = 1,",
            "{ a }",
            "{ a = }",
            "{ = 1 }",
            '{ a = "x }',
            "{ a = 1 b = 2 }",
            "[1, 2",
            "[1 2]",
            "[,]",
            '["a", ',
            "",
            "   ",
            "#",
            "=",
            "@",
        ],
    )
    def test_a_value_that_does_not_parse_is_nil(self, run_lua: RunLua, text: str) -> None:
        assert _parse(run_lua, text) is None

    def test_a_value_that_is_not_text_is_nil(self, run_lua: RunLua) -> None:
        assert _parse(run_lua, 42) is None
        assert _parse(run_lua, None) is None

    @pytest.mark.parametrize("opener", ["[", "{ a = "])
    def test_absurd_nesting_is_nil_and_never_raises(self, run_lua: RunLua, opener: str) -> None:
        assert _parse(run_lua, opener * 100_000) is None


class TestKeyDisplay:
    @pytest.mark.parametrize(
        ("key", "tokens"),
        [
            ("super + J", ["Super", "J"]),
            ("super+J", ["Super", "J"]),
            ("  super   +   J  ", ["Super", "J"]),
            ("SUPER + comma", ["Super", ","]),
            ("super + j", ["Super", "J"]),
            ("super + 7", ["Super", "7"]),
            ("Meta + Shift + Enter", ["Cmd", "Shift", ENTER]),
            ("Alt + Tab", ["Opt", TAB]),
            ("Option + Command + Control", ["Opt", "Cmd", "Ctrl"]),
            ("ctrl + Escape", ["Ctrl", "Esc"]),
            ("cmd + Return", ["Cmd", ENTER]),
            ("super + Comma", ["Super", ","]),
            ("super + Minus", ["Super", "-"]),
            ("super + Equal", ["Super", "="]),
            ("super + Semicolon", ["Super", ";"]),
            ("super + Slash", ["Super", "/"]),
            ("super + Period", ["Super", "."]),
            ("super + Backslash", ["Super", "\\"]),
            ("super + Quote", ["Super", "'"]),
            ("super + Grave", ["Super", "`"]),
            ("super + LeftBracket", ["Super", "["]),
            ("super + RightBracket", ["Super", "]"]),
            ("super + Space", ["Super", "Space"]),
            ("super + Backspace", ["Super", BACKSPACE]),
            ("super + Delete", ["Super", DELETE]),
            ("super + Left", ["Super", LEFT]),
            ("super + Up", ["Super", UP]),
            ("super + Right", ["Super", RIGHT]),
            ("super + Down", ["Super", DOWN]),
            ("super + F5", ["Super", "F5"]),
            ("super + PageUp", ["Super", "PageUp"]),
            ("Escape", ["Esc"]),
            ("F", ["F"]),
            ("", []),
        ],
    )
    def test_each_part_of_a_key_reads_as_its_glyph(
        self, run_lua: RunLua, key: str, tokens: list[str]
    ) -> None:
        assert _eval(run_lua, "m.key_tokens(DATA.key)", key=key) == tokens

    @pytest.mark.parametrize(
        ("key", "tokens"),
        [
            ("+", ["+"]),
            ("super + +", ["Super", "+"]),
            ("super + Shift + +", ["Super", "Shift", "+"]),
        ],
    )
    def test_a_plus_key_survives_the_split_on_plus(
        self, run_lua: RunLua, key: str, tokens: list[str]
    ) -> None:
        assert _eval(run_lua, "m.key_tokens(DATA.key)", key=key) == tokens

    def test_a_missing_key_has_no_tokens(self, run_lua: RunLua) -> None:
        assert _eval(run_lua, "m.key_tokens(nil)") == []
        assert _eval(run_lua, "m.display_key(nil)") == ""

    @pytest.mark.parametrize(
        ("key", "text"),
        [
            ("super + Shift + Comma", "Super + Shift + ,"),
            ("Meta + Shift + Enter", f"Cmd + Shift + {ENTER}"),
            ("super + +", "Super + +"),
            ("", ""),
        ],
    )
    def test_the_display_joins_the_glyphs_with_plus(
        self, run_lua: RunLua, key: str, text: str
    ) -> None:
        assert _eval(run_lua, "m.display_key(DATA.key)", key=key) == text

    @pytest.mark.parametrize(
        ("text", "shown"),
        [
            ("Ctrl + Alt", "Ctrl + Opt"),
            ("Meta + Shift", "Cmd + Shift"),
            ("Option", "Opt"),
            ("ctrl+alt+shift", "Ctrl + Opt + Shift"),
        ],
    )
    def test_the_super_combination_is_shown_with_mac_names(
        self, run_lua: RunLua, text: str, shown: str
    ) -> None:
        assert _eval(run_lua, "m.display_modifiers(DATA.text)", text=text) == shown

    @pytest.mark.parametrize("text", ["", "   ", 42, None])
    def test_an_empty_or_non_text_super_has_no_display(
        self, run_lua: RunLua, text: JsonValue
    ) -> None:
        assert _eval(run_lua, "m.display_modifiers(DATA.text)", text=text) is None


class TestHotkeyModifiers:
    @pytest.mark.parametrize(
        ("text", "modifiers"),
        [
            ("Ctrl + Alt", ["ctrl", "alt"]),
            ("Alt + Ctrl", ["alt", "ctrl"]),
            ("Ctrl+Alt", ["ctrl", "alt"]),
            ("CTRL + alt", ["ctrl", "alt"]),
            ("Control + Option", ["ctrl", "alt"]),
            ("Ctrl + Opt", ["ctrl", "alt"]),
            ("Cmd", ["cmd"]),
            ("Meta", ["cmd"]),
            ("Command", ["cmd"]),
            ("Cmd + Shift", ["cmd", "shift"]),
            ("Shift", ["shift"]),
        ],
    )
    def test_each_name_is_an_hs_hotkey_modifier(
        self, run_lua: RunLua, text: str, modifiers: list[str]
    ) -> None:
        assert _eval(run_lua, "m.hotkey_modifiers(DATA.text)", text=text) == modifiers

    @pytest.mark.parametrize(
        ("text", "modifiers"),
        [
            ("Ctrl + Ctrl + Alt", ["ctrl", "alt"]),
            ("Cmd + Meta + Command", ["cmd"]),
            ("Alt + Ctrl + Option + control", ["alt", "ctrl"]),
        ],
    )
    def test_a_modifier_named_twice_is_listed_once_in_first_seen_order(
        self, run_lua: RunLua, text: str, modifiers: list[str]
    ) -> None:
        assert _eval(run_lua, "m.hotkey_modifiers(DATA.text)", text=text) == modifiers

    @pytest.mark.parametrize(
        "text",
        ["", "   ", "+", "+ +", "Ctrl + Banana", "Super", "Ctrl + Super", "Fn", 42, None],
    )
    def test_nothing_usable_gives_nil(self, run_lua: RunLua, text: JsonValue) -> None:
        assert _eval(run_lua, "m.hotkey_modifiers(DATA.text)", text=text) is None


class TestDescribe:
    @pytest.mark.parametrize(
        ("action", "text"),
        [
            ('{ move_focus = "left" }', "focus left"),
            ('{ move_node = "up" }', "move window up"),
            ('{ join_window = "down" }', "join window down"),
            ('{ resize_window_grow = "smart" }', "grow window"),
            ('{ resize_window_shrink = "smart" }', "shrink window"),
            ('"toggle_window_floating"', "toggle floating"),
            ('"promote_to_master"', "promote to master"),
            ('"balance"', "balance"),
        ],
    )
    def test_the_actions_the_config_uses_have_a_phrase(
        self, run_lua: RunLua, action: str, text: str
    ) -> None:
        assert _describe(run_lua, action) == text

    @pytest.mark.parametrize(
        ("action", "text"),
        [
            ("{ switch_to_workspace = 0 }", "switch to workspace 1"),
            ("{ switch_to_workspace = 8 }", "switch to workspace 9"),
            ("{ move_window_to_workspace = 0 }", "move window to workspace 1"),
            ("{ move_window_to_workspace = 8 }", "move window to workspace 9"),
            ('{ switch_to_workspace = "prev" }', "switch to workspace prev"),
        ],
    )
    def test_workspaces_are_numbered_from_one_as_the_bar_shows_them(
        self, run_lua: RunLua, action: str, text: str
    ) -> None:
        assert _describe(run_lua, action) == text

    @pytest.mark.parametrize(
        ("action", "text"),
        [
            ('{ exec = ["/usr/bin/open", "-a", "Zen"] }', "launch Zen"),
            ('{ exec = ["/usr/bin/open", "--env", "A=1", "-a", "Zen"] }', "launch Zen"),
            ('{ exec = ["open", "-a", "First", "-a", "Second"] }', "launch First"),
            ('{ exec = ["/Applications/kitty.app/Contents/MacOS/kitty", "--x"] }', "launch kitty"),
            ('{ exec = ["kitty"] }', "launch kitty"),
            ('{ exec = ["open", "-a"] }', "launch open"),
            ('{ exec = "/usr/local/bin/foo --bar" }', "launch foo"),
            ('{ exec = "  /bin/ls" }', "launch ls"),
            ('{ exec = "foo" }', "launch foo"),
            ("{ exec = [] }", "launch ?"),
            ("{ exec = 5 }", "launch ?"),
        ],
    )
    def test_a_launcher_names_the_app_it_starts(
        self, run_lua: RunLua, action: str, text: str
    ) -> None:
        assert _describe(run_lua, action) == text

    @pytest.mark.parametrize(
        ("action", "text"),
        [
            ('{ binding_mode = "default" }', "leave mode"),
            ('{ binding_mode = "service" }', "enter service mode"),
            ('{ binding_mode = "my-mode" }', "enter my-mode mode"),
        ],
    )
    def test_binding_modes_read_as_entering_or_leaving(
        self, run_lua: RunLua, action: str, text: str
    ) -> None:
        assert _describe(run_lua, action) == text

    @pytest.mark.parametrize(
        ("action", "text"),
        [
            ("{ adjust_master_count = { delta = -1 } }", "master count -1"),
            ("{ adjust_master_count = { delta = 1 } }", "master count +1"),
            ("{ adjust_master_count = { delta = 3 } }", "master count +3"),
            ("{ adjust_master_count = { delta = 0 } }", "master count 0"),
            ("{ adjust_master_count = { other = 1 } }", "adjust master count other 1"),
            ("{ adjust_master_count = 2 }", "adjust master count 2"),
        ],
    )
    def test_the_master_count_delta_carries_its_sign(
        self, run_lua: RunLua, action: str, text: str
    ) -> None:
        assert _describe(run_lua, action) == text

    @pytest.mark.parametrize(
        ("action", "text"),
        [
            (
                '{ move_workspace_to_display = { selector = "right", wrap_around = true } }',
                "move workspace to right display",
            ),
            (
                '{ move_workspace_to_display = { selector = "left" } }',
                "move workspace to left display",
            ),
            ("{ move_workspace_to_display = { index = 2 } }", "move workspace to display index 2"),
            ('{ move_workspace_to_display = "next" }', "move workspace to display next"),
        ],
    )
    def test_moving_a_workspace_to_a_display_names_the_selector(
        self, run_lua: RunLua, action: str, text: str
    ) -> None:
        assert _describe(run_lua, action) == text

    @pytest.mark.parametrize(
        ("action", "text"),
        [
            ('"reload_config"', "reload config"),
            ('{ some_action = "arg" }', "some action arg"),
            ("{ some_action = 3 }", "some action 3"),
            ("{ some_action = true }", "some action on"),
            ("{ some_action = false }", "some action off"),
            ('{ some_action = ["a", "b"] }', "some action a, b"),
            ("{ some_action = { x = 1, y = true, z = false } }", "some action x 1, y"),
            ("{}", ""),
        ],
    )
    def test_an_unknown_action_reads_as_its_name_and_argument(
        self, run_lua: RunLua, action: str, text: str
    ) -> None:
        assert _describe(run_lua, action) == text

    @pytest.mark.parametrize(
        ("action", "text"),
        [
            ('["reload_config", { binding_mode = "default" }]', "reload config then leave mode"),
            ('[{ move_focus = "left" }, "balance"]', "focus left then balance"),
            ('["a_b", ["c_d", "e_f"]]', "a b then c d then e f"),
            ('["only"]', "only"),
        ],
    )
    def test_an_array_of_actions_reads_as_a_sequence(
        self, run_lua: RunLua, action: str, text: str
    ) -> None:
        assert _describe(run_lua, action) == text

    def test_a_value_that_failed_to_parse_reads_as_a_question_mark(self, run_lua: RunLua) -> None:
        assert _eval(run_lua, "m.describe(nil)") == "?"


class TestRealRiftConfig:
    @pytest.mark.parametrize("profile", PROFILE_NAMES)
    def test_the_sheet_shows_every_group_in_order_with_its_keys_and_actions(
        self, run_lua: RunLua, profile: str
    ) -> None:
        assert _sheet(run_lua, _render_rift(profile)) == DEFAULT_SHEET

    def test_the_default_super_is_read_from_the_config_and_shown_with_mac_names(
        self, run_lua: RunLua
    ) -> None:
        model = _build(run_lua, _render_rift())

        assert model["super"] == "Ctrl + Alt"
        assert model["super_display"] == "Ctrl + Opt"

    def test_another_super_changes_the_header_but_not_the_bindings(self, run_lua: RunLua) -> None:
        model = _build(run_lua, _render_rift(devbox_rift_super="Cmd + Alt"))

        assert model["super"] == "Cmd + Alt"
        assert model["super_display"] == "Cmd + Opt"
        assert _sheet_of(model) == DEFAULT_SHEET

    def test_only_the_service_group_is_a_mode(self, run_lua: RunLua) -> None:
        modes = [group.get("mode") for group in _groups(_build(run_lua, _render_rift()))]

        assert modes == [None] * 8 + ["service"]

    def test_the_page_carries_the_super_header_and_every_title(self, run_lua: RunLua) -> None:
        page = _html_of(run_lua, _render_rift())

        assert "Super = Ctrl + Opt" in page
        for title, _ in DEFAULT_SHEET:
            assert f"<h2>{title}</h2>" in page


class TestTolerance:
    def test_garbage_lines_are_skipped_and_the_bindings_around_them_are_kept(
        self, run_lua: RunLua
    ) -> None:
        text = _join(
            [
                "@@@ not toml at all",
                "[keys]",
                "this is garbage",
                '"super + J" = { move_focus = "left" }',
                "= = =",
                '"super + K" = { move_focus = "down"',
                '"no equals sign"',
                '"super + L" = { move_focus = "right" }',
                '"super + M" = ',
                "",
            ]
        )

        assert _sheet(run_lua, text) == [
            ("Focus", [("Super + J", "focus left"), ("Super + L", "focus right")])
        ]

    def test_multi_line_arrays_in_other_sections_do_not_disturb_the_keys(
        self, run_lua: RunLua
    ) -> None:
        text = _join(
            [
                "[virtual_workspaces]",
                "workspace_rules = [",
                '  { workspace = 0, layout = "master_stack", display = ["a", "b"] },',
                '  { workspace = 1, layout = "master_stack" },',
                "]",
                "app_rules = [",
                '  { app_id = "x", workspace = 0 },',
                "]",
                "[keys]",
                '"super + J" = { move_focus = "left" }',
            ]
        )

        assert _sheet(run_lua, text) == [("Focus", [("Super + J", "focus left")])]

    def test_a_multi_line_array_value_in_keys_drops_that_binding_and_keeps_the_next(
        self, run_lua: RunLua
    ) -> None:
        text = _keys(
            '"super + X" = [',
            '  "balance",',
            '  { binding_mode = "default" },',
            "]",
            '"super + J" = { move_focus = "left" }',
        )

        assert _sheet(run_lua, text) == [("Focus", [("Super + J", "focus left")])]

    def test_unknown_sections_contribute_nothing(self, run_lua: RunLua) -> None:
        text = _join(
            [
                "[settings]",
                '"super + Q" = { move_focus = "left" }',
                'super = "Cmd"',
                '[settings.layout."some-uuid".outer]',
                '"super + W" = { move_focus = "up" }',
                "[keys]",
                '"super + J" = { move_focus = "left" }',
                "[something_else]",
                '"super + E" = { move_focus = "right" }',
            ]
        )

        model = _build(run_lua, text)

        assert _sheet_of(model) == [("Focus", [("Super + J", "focus left")])]
        assert model.get("super") is None

    def test_bindings_before_any_section_are_ignored(self, run_lua: RunLua) -> None:
        text = '"super + Q" = { move_focus = "left" }\n' + _keys('"super + J" = "balance"')

        assert _sheet(run_lua, text) == [("Windows", [("Super + J", "balance")])]

    def test_a_section_header_may_carry_a_comment(self, run_lua: RunLua) -> None:
        text = '[keys] # all of them\n"super + J" = { move_focus = "left" }\n'

        assert _sheet(run_lua, text) == [("Focus", [("Super + J", "focus left")])]

    def test_a_trailing_comment_after_a_binding_is_ignored(self, run_lua: RunLua) -> None:
        text = _keys(
            '"super + J" = { move_focus = "left" } # left, like vi',
            '"super + K" = "balance" # and a second one',
        )

        assert _sheet(run_lua, text) == [
            ("Focus", [("Super + J", "focus left"), ("Super + K", "balance")])
        ]

    def test_windows_line_endings_read_like_unix_ones(self, run_lua: RunLua) -> None:
        text = (
            '[modifier_combinations]\r\nsuper = "Ctrl + Alt"\r\n\r\n'
            "[keys]\r\n# Focus: x\r\n"
            '"super + J" = { move_focus = "left" }\r\n'
            '"super + K" = { move_focus = "down" }\r\n\r\n'
            '"super + Z" = "toggle_fullscreen"\r\n'
        )

        model = _build(run_lua, text)

        assert model["super"] == "Ctrl + Alt"
        assert _sheet_of(model) == [
            ("Focus", [("Super + J", "focus left"), ("Super + K", "focus down")]),
            ("Windows", [("Super + Z", "toggle fullscreen")]),
        ]

    def test_a_binding_without_a_final_newline_is_kept(self, run_lua: RunLua) -> None:
        assert _sheet(run_lua, '[keys]\n"super + J" = "balance"') == [
            ("Windows", [("Super + J", "balance")])
        ]

    def test_a_pathological_nesting_on_one_line_costs_only_that_binding(
        self, run_lua: RunLua
    ) -> None:
        text = _keys('"super + X" = ' + "[" * 100_000, '"super + J" = { move_focus = "left" }')

        assert _sheet(run_lua, text) == [("Focus", [("Super + J", "focus left")])]

    @pytest.mark.parametrize("text", ["[keys]\n", "[keys]\n\n# only a comment\n", ""])
    def test_keys_with_no_bindings_have_no_groups(self, run_lua: RunLua, text: str) -> None:
        model = _build(run_lua, text)

        assert model["groups"] == []
        assert model.get("error") is None

    @pytest.mark.parametrize("text", [42, None, True])
    def test_text_that_is_not_a_string_gives_the_error_model(
        self, run_lua: RunLua, text: JsonValue
    ) -> None:
        model = _build(run_lua, text)

        assert "could not be read" in _text(model["error"])
        assert model["groups"] == []

    def test_a_super_that_is_not_a_string_is_ignored(self, run_lua: RunLua) -> None:
        text = "[modifier_combinations]\nsuper = 5\n" + _keys('"super + J" = "balance"')

        assert _build(run_lua, text).get("super") is None

    def test_the_super_is_found_even_when_it_comes_after_the_keys(self, run_lua: RunLua) -> None:
        text = _keys('"super + J" = "balance"') + '[modifier_combinations]\nsuper = "Meta + Alt"\n'

        assert _build(run_lua, text)["super_display"] == "Cmd + Opt"


class TestSectionHeaders:
    def test_an_array_of_tables_header_ends_the_keys_section(self, run_lua: RunLua) -> None:
        text = _keys(
            '"super + J" = { move_focus = "left" }',
            "[[something]]",
            '"super + K" = { move_focus = "down" }',
        )

        assert _sheet(run_lua, text) == [("Focus", [("Super + J", "focus left")])]

    def test_a_mode_header_with_parentheses_starts_its_own_mode(self, run_lua: RunLua) -> None:
        text = _join(
            [
                "[binding_modes.service]",
                '"F" = "toggle_window_floating"',
                '[binding_modes."Mode (1)"]',
                '"G" = "balance"',
            ]
        )

        assert _sheet(run_lua, text) == [
            ("Mode: service", [("F", "toggle floating")]),
            ("Mode: Mode (1)", [("G", "balance")]),
        ]

    def test_a_header_with_a_non_ascii_name_ends_the_previous_section(
        self, run_lua: RunLua
    ) -> None:
        text = _join(
            [
                "[binding_modes.service]",
                '"F" = "toggle_window_floating"',
                '[binding_modes."caf\u00e9"]',
                '"G" = "balance"',
            ]
        )

        assert _sheet(run_lua, text) == [
            ("Mode: service", [("F", "toggle floating")]),
            ("Mode: caf\u00e9", [("G", "balance")]),
        ]


class TestGroupTitles:
    @pytest.mark.parametrize(
        ("comment", "title"),
        [
            ("# Focus: two spatial clusters, j/i/l", "Focus"),
            ("# Master-stack.", "Master-stack"),
            ("# Super holds Option. And more words", "Super holds Option"),
            ("#Focus", "Focus"),
            ("## Heading", "Heading"),
            ("#    padded   ", "padded"),
            ("# " + "A" * 32, "A" * 32),
            ("# " + "A" * 31 + ": and prose after the colon that is long", "A" * 31),
        ],
    )
    def test_the_first_line_of_the_comment_above_a_group_names_it_up_to_a_colon_or_period(
        self, run_lua: RunLua, comment: str, title: str
    ) -> None:
        text = _keys(comment, '"super + J" = { move_focus = "left" }')

        assert _titles(run_lua, text) == [title]

    @pytest.mark.parametrize(
        "comment",
        [
            "# " + "A" * 33,
            "# This sentence is prose rather than a title because it is long",
            "#",
            "# : starts with the separator",
            "# . nothing before the period",
        ],
    )
    def test_a_comment_that_is_prose_or_empty_falls_back_to_the_title_of_the_action(
        self, run_lua: RunLua, comment: str
    ) -> None:
        text = _keys(comment, '"super + J" = { move_focus = "left" }')

        assert _titles(run_lua, text) == ["Focus"]

    def test_only_the_first_line_of_the_comment_block_can_name_the_group(
        self, run_lua: RunLua
    ) -> None:
        text = _keys(
            "# A prose line that is far too long to be a title for anything at all",
            "# Windows: but this line is not the first one",
            '"super + J" = { move_focus = "left" }',
        )

        assert _titles(run_lua, text) == ["Focus"]

    def test_a_comment_inside_a_group_does_not_retitle_or_split_it(self, run_lua: RunLua) -> None:
        text = _keys(
            "# Focus: first",
            '"super + J" = { move_focus = "left" }',
            "# Elsewhere: second",
            '"super + K" = { move_focus = "down" }',
        )

        assert _sheet(run_lua, text) == [
            ("Focus", [("Super + J", "focus left"), ("Super + K", "focus down")])
        ]

    def test_a_blank_line_between_a_comment_and_its_bindings_drops_the_title(
        self, run_lua: RunLua
    ) -> None:
        text = _keys("# Launchers", "", '"super + J" = { move_focus = "left" }')

        assert _titles(run_lua, text) == ["Focus"]

    def test_a_section_header_between_a_comment_and_its_bindings_drops_the_title(
        self, run_lua: RunLua
    ) -> None:
        text = '# Launchers\n[keys]\n"super + J" = { move_focus = "left" }\n'

        assert _titles(run_lua, text) == ["Focus"]

    def test_the_comment_right_under_a_section_header_names_the_first_group(
        self, run_lua: RunLua
    ) -> None:
        assert _titles(run_lua, _keys("# Mine", '"super + J" = "balance"')) == ["Mine"]

    def test_a_blank_line_starts_a_new_group_with_its_own_title(self, run_lua: RunLua) -> None:
        text = _keys(
            '"super + J" = { move_focus = "left" }',
            "",
            '"super + K" = { move_node = "down" }',
        )

        assert _titles(run_lua, text) == ["Focus", "Move windows"]

    def test_adjacent_groups_with_the_same_title_merge_into_one(self, run_lua: RunLua) -> None:
        text = _keys(
            "# Focus",
            '"super + J" = { move_focus = "left" }',
            "",
            "# Focus",
            '"super + K" = { move_focus = "down" }',
            "",
            '"super + L" = { move_focus = "right" }',
        )

        assert _sheet(run_lua, text) == [
            (
                "Focus",
                [
                    ("Super + J", "focus left"),
                    ("Super + K", "focus down"),
                    ("Super + L", "focus right"),
                ],
            )
        ]

    def test_a_named_group_merges_with_a_neighbour_whose_derived_title_matches(
        self, run_lua: RunLua
    ) -> None:
        text = _keys(
            "# Windows",
            '"super + T" = "toggle_window_floating"',
            "",
            '"super + G" = { resize_window_grow = "smart" }',
        )

        assert _sheet(run_lua, text) == [
            ("Windows", [("Super + T", "toggle floating"), ("Super + G", "grow window")])
        ]

    def test_groups_with_the_same_title_that_are_not_adjacent_stay_apart(
        self, run_lua: RunLua
    ) -> None:
        text = _keys(
            '"super + J" = { move_focus = "left" }',
            "",
            '"super + M" = { move_node = "left" }',
            "",
            '"super + K" = { move_focus = "down" }',
        )

        assert _titles(run_lua, text) == ["Focus", "Move windows", "Focus"]

    @pytest.mark.parametrize(
        ("action", "title"),
        [
            ('"promote_to_master"', "Master-stack"),
            ("{ adjust_master_count = { delta = 1 } }", "Master-stack"),
            ('"toggle_fullscreen"', "Windows"),
            ('"balance"', "Windows"),
            ('"switch_to_last_workspace"', "Workspaces"),
            ('{ move_workspace_to_display = "next" }', "Workspaces"),
            ('{ binding_mode = "x" }', "Modes"),
            ('{ exec = "foo" }', "Launchers"),
            ('["reload_config", { move_focus = "left" }]', "Reload config"),
            ("{ foo_bar = 1 }", "Foo bar"),
            ("{}", "Other"),
        ],
    )
    def test_without_a_comment_the_first_action_gives_the_title(
        self, run_lua: RunLua, action: str, title: str
    ) -> None:
        assert _titles(run_lua, _keys(f'"super + J" = {action}')) == [title]


class TestRows:
    def test_one_binding_is_one_row(self, run_lua: RunLua) -> None:
        assert _rows(run_lua, '"super + A" = "balance"') == [("Super + A", "balance")]

    def test_keys_with_the_same_action_and_modifiers_share_a_row(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            '"super + A" = "balance"',
            '"super + B" = "balance"',
            '"super + C" = "balance"',
        )

        assert rows == [("Super + A / B / C", "balance")]

    def test_the_same_action_written_two_ways_is_one_row(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            '"super + A" = "toggle_window_floating"',
            '"super + B" = { toggle_window_floating = 1 }',
        )

        assert rows == [("Super + A / B", "toggle floating")]

    def test_keys_with_differing_modifiers_keep_their_full_combinations(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(run_lua, '"super + A" = "balance"', '"Meta + B" = "balance"')

        assert rows == [("Super + A / Cmd + B", "balance")]

    def test_a_third_key_with_other_modifiers_unshares_the_prefix_of_all_three(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(
            run_lua,
            '"super + A" = "balance"',
            '"super + B" = "balance"',
            '"Meta + C" = "balance"',
        )

        assert rows == [("Super + A / Super + B / Cmd + C", "balance")]

    def test_a_shifted_variant_is_a_different_prefix(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, '"super + A" = "balance"', '"super + Shift + A" = "balance"')

        assert rows == [("Super + A / Super + Shift + A", "balance")]

    def test_rows_follow_the_first_appearance_of_their_action(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            '"super + A" = "balance"',
            '"super + B" = "toggle_fullscreen"',
            '"super + C" = "balance"',
        )

        assert rows == [("Super + A / C", "balance"), ("Super + B", "toggle fullscreen")]

    def test_actions_that_differ_only_in_their_argument_are_not_merged(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(
            run_lua,
            '"super + A" = { move_focus = "left" }',
            '"super + B" = { move_focus = "right" }',
        )

        assert rows == [("Super + A", "focus left"), ("Super + B", "focus right")]

    def test_nine_consecutive_workspace_digits_collapse_to_one_row(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *_digit_lines(list(range(1, 10)), list(range(9))))

        assert rows == [(f"Super + 1{ELLIPSIS}9", f"switch to workspace 1{ELLIPSIS}9")]

    def test_three_digits_are_enough_to_collapse(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *_digit_lines([1, 2, 3], [0, 1, 2]))

        assert rows == [(f"Super + 1{ELLIPSIS}3", f"switch to workspace 1{ELLIPSIS}3")]

    def test_a_run_of_two_stays_separate(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *_digit_lines([1, 2], [0, 1]))

        assert rows == [
            ("Super + 1", "switch to workspace 1"),
            ("Super + 2", "switch to workspace 2"),
        ]

    def test_a_single_digit_binding_is_not_a_run(self, run_lua: RunLua) -> None:
        assert _rows(run_lua, *_digit_lines([5], [4])) == [("Super + 5", "switch to workspace 5")]

    def test_a_gap_in_the_digits_splits_the_run_in_two(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *_digit_lines([1, 2, 3, 5, 6, 7], [0, 1, 2, 4, 5, 6]))

        assert rows == [
            (f"Super + 1{ELLIPSIS}3", f"switch to workspace 1{ELLIPSIS}3"),
            (f"Super + 5{ELLIPSIS}7", f"switch to workspace 5{ELLIPSIS}7"),
        ]

    def test_a_gap_in_the_arguments_splits_the_run_even_when_the_digits_are_consecutive(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(run_lua, *_digit_lines([1, 2, 3, 4, 5], [0, 1, 5, 6, 7]))

        assert rows == [
            ("Super + 1", "switch to workspace 1"),
            ("Super + 2", "switch to workspace 2"),
            (f"Super + 3{ELLIPSIS}5", f"switch to workspace 6{ELLIPSIS}8"),
        ]

    def test_a_run_may_start_at_any_digit(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *_digit_lines([4, 5, 6], [3, 4, 5]))

        assert rows == [(f"Super + 4{ELLIPSIS}6", f"switch to workspace 4{ELLIPSIS}6")]

    def test_another_binding_in_between_breaks_the_run(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            *_digit_lines([1, 2], [0, 1]),
            '"super + Z" = "toggle_fullscreen"',
            *_digit_lines([3, 4], [2, 3]),
        )

        assert ELLIPSIS not in _key_column(rows)
        assert len(rows) == 5

    def test_a_different_action_name_ends_the_run(self, run_lua: RunLua) -> None:
        lines = [
            *_digit_lines([1, 2], [0, 1]),
            *_digit_lines([3, 4, 5], [2, 3, 4], name="move_window_to_workspace"),
        ]

        assert _rows(run_lua, *lines) == [
            ("Super + 1", "switch to workspace 1"),
            ("Super + 2", "switch to workspace 2"),
            (f"Super + 3{ELLIPSIS}5", f"move window to workspace 3{ELLIPSIS}5"),
        ]

    def test_a_different_modifier_prefix_ends_the_run(self, run_lua: RunLua) -> None:
        lines = [*_digit_lines([1, 2], [0, 1]), '"Meta + 3" = { switch_to_workspace = 2 }']

        rows = _rows(run_lua, *lines)

        assert ELLIPSIS not in _key_column(rows)
        assert len(rows) == 3

    def test_descending_digits_are_not_a_run(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *_digit_lines([3, 2, 1], [2, 1, 0]))

        assert ELLIPSIS not in _key_column(rows)
        assert len(rows) == 3

    def test_the_shift_prefix_stays_in_front_of_the_collapsed_digits(self, run_lua: RunLua) -> None:
        lines = _digit_lines(
            [1, 2, 3], [0, 1, 2], name="move_window_to_workspace", prefix="super + Shift"
        )

        assert _rows(run_lua, *lines) == [
            (f"Super + Shift + 1{ELLIPSIS}3", f"move window to workspace 1{ELLIPSIS}3")
        ]

    def test_super_zero_balance_stays_out_of_the_workspace_run(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua, *_digit_lines(list(range(1, 10)), list(range(9))), '"super + 0" = "balance"'
        )

        assert rows == [
            (f"Super + 1{ELLIPSIS}9", f"switch to workspace 1{ELLIPSIS}9"),
            ("Super + 0", "balance"),
        ]

    def test_zero_after_nine_does_not_continue_the_run(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            *_digit_lines(list(range(1, 10)), list(range(9))),
            '"super + 0" = { switch_to_workspace = 9 }',
        )

        assert rows == [
            (f"Super + 1{ELLIPSIS}9", f"switch to workspace 1{ELLIPSIS}9"),
            ("Super + 0", "switch to workspace 10"),
        ]

    def test_a_digit_key_whose_action_is_an_array_is_not_collapsed(self, run_lua: RunLua) -> None:
        lines = [f'"super + {n}" = [{{ switch_to_workspace = {n - 1} }}]' for n in (1, 2, 3)]

        rows = _rows(run_lua, *lines)

        assert len(rows) == 3
        assert ELLIPSIS not in _key_column(rows)

    def test_any_numeric_action_collapses_with_its_own_numbers(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *_digit_lines([1, 2, 3], [10, 11, 12], name="foo_bar"))

        assert rows == [(f"Super + 1{ELLIPSIS}3", f"foo bar 10{ELLIPSIS}12")]

    def test_keys_without_modifiers_collapse_too(self, run_lua: RunLua) -> None:
        text = (
            "[binding_modes.m]\n"
            '"1" = { switch_to_workspace = 0 }\n'
            '"2" = { switch_to_workspace = 1 }\n'
            '"3" = { switch_to_workspace = 2 }\n'
        )

        assert _sheet(run_lua, text) == [
            ("Mode: m", [(f"1{ELLIPSIS}3", f"switch to workspace 1{ELLIPSIS}3")])
        ]

    def test_digit_bindings_split_by_a_blank_line_collapse_once_their_groups_merge(
        self, run_lua: RunLua
    ) -> None:
        text = _keys(*_digit_lines([1, 2], [0, 1]), "", *_digit_lines([3], [2]))

        assert _sheet(run_lua, text) == [
            ("Workspaces", [(f"Super + 1{ELLIPSIS}3", f"switch to workspace 1{ELLIPSIS}3")])
        ]


class TestModes:
    def test_a_mode_is_titled_with_every_key_that_enters_it_including_inside_an_array(
        self, run_lua: RunLua
    ) -> None:
        text = _join(
            [
                "[keys]",
                '"super + Shift + Semicolon" = { binding_mode = "service" }',
                '"super + Shift + R" = ["reload_config", { binding_mode = "service" }]',
                '"super + Shift + X" = { binding_mode = "other" }',
                "[binding_modes.service]",
                '"Escape" = { binding_mode = "default" }',
            ]
        )

        assert _titles(run_lua, text)[-1] == (
            f"Mode: service {EM_DASH} entered with Super + Shift + ; / Super + Shift + R"
        )

    def test_a_mode_that_nothing_enters_is_titled_with_its_name_alone(
        self, run_lua: RunLua
    ) -> None:
        text = _keys('"super + A" = { binding_mode = "other" }') + (
            '[binding_modes.lonely]\n"F" = "balance"\n'
        )

        assert _titles(run_lua, text)[-1] == "Mode: lonely"

    def test_quoted_mode_names_lose_their_quotes_and_keep_their_spaces(
        self, run_lua: RunLua
    ) -> None:
        text = _join(
            [
                "[keys]",
                '"super + A" = { binding_mode = "my mode" }',
                '[binding_modes."my mode"]',
                '"F" = "balance"',
                "[binding_modes.'single']",
                '"G" = "balance"',
            ]
        )

        assert _titles(run_lua, text)[1:] == [
            f"Mode: my mode {EM_DASH} entered with Super + A",
            "Mode: single",
        ]

    def test_mode_keys_are_shown_without_super(self, run_lua: RunLua) -> None:
        text = (
            '[binding_modes.m]\n"Escape" = { binding_mode = "default" }\n'
            '"j" = { move_focus = "down" }\n'
        )

        assert _sheet(run_lua, text) == [("Mode: m", [("Esc", "leave mode"), ("J", "focus down")])]

    def test_the_mode_field_of_a_mode_group_is_its_name_and_a_keys_group_has_none(
        self, run_lua: RunLua
    ) -> None:
        text = _keys('"super + A" = "balance"') + '[binding_modes.m]\n"F" = "balance"\n'

        assert [group.get("mode") for group in _groups(_build(run_lua, text))] == [None, "m"]

    def test_a_comment_above_a_mode_binding_does_not_rename_the_mode(self, run_lua: RunLua) -> None:
        text = '[binding_modes.m]\n# Custom: x\n"F" = "balance"\n'

        assert _titles(run_lua, text) == ["Mode: m"]

    def test_groups_of_one_mode_separated_by_a_blank_line_merge(self, run_lua: RunLua) -> None:
        text = '[binding_modes.m]\n"F" = "balance"\n\n"G" = "toggle_fullscreen"\n'

        assert _sheet(run_lua, text) == [
            ("Mode: m", [("F", "balance"), ("G", "toggle fullscreen")])
        ]

    def test_two_modes_are_two_groups_in_file_order(self, run_lua: RunLua) -> None:
        text = '[binding_modes.b]\n"F" = "balance"\n[binding_modes.a]\n"G" = "balance"\n'

        assert _titles(run_lua, text) == ["Mode: b", "Mode: a"]


class TestHtml:
    def test_the_page_is_a_complete_document_with_the_keys_and_the_font(
        self, run_lua: RunLua
    ) -> None:
        page = _html_of(run_lua, _keys('"super + J" = { move_focus = "left" }'))

        assert page.startswith("<!DOCTYPE html>")
        assert '<meta charset="utf-8">' in page
        assert "<title>Rift keys</title>" in page
        assert "Esc to close" in page
        assert '<td class="key">Super + J</td><td class="action">focus left</td>' in page
        assert "<main>" in page

    def test_the_font_is_the_family_of_the_bar_font(self, run_lua: RunLua) -> None:
        family = _text(_mapping(DEFAULTS_DIR / "core.yml")["devbox_sketchybar_font"])
        font = _eval(run_lua, "m.FONT")

        assert font == family.split(":")[0]
        assert f"'{font}'" in _html_of(run_lua, _keys('"super + J" = "balance"'))

    def test_the_super_header_shows_the_configured_combination(self, run_lua: RunLua) -> None:
        text = '[modifier_combinations]\nsuper = "Ctrl + Alt"\n' + _keys('"super + J" = "balance"')

        assert "Super = Ctrl + Opt" in _html_of(run_lua, text)

    def test_without_a_super_there_is_no_header_for_it(self, run_lua: RunLua) -> None:
        assert "Super =" not in _html_of(run_lua, _keys('"super + J" = "balance"'))

    def test_mode_groups_get_the_mode_class(self, run_lua: RunLua) -> None:
        text = _keys('"super + A" = "balance"') + '[binding_modes.m]\n"F" = "balance"\n'

        page = _html_of(run_lua, text)

        assert page.count('<section class="mode">') == 1
        assert page.count("<section>") == 1

    def test_titles_keys_and_actions_are_escaped(self, run_lua: RunLua) -> None:
        text = _keys(
            "# <script>alert(1)</script>",
            '"super + <" = { exec = "<img src=x onerror=1>" }',
            '"super + &" = { foo = "\\"quoted\\" & \'single\'" }',
        )

        page = _html_of(run_lua, text)

        assert "<h2>&lt;script&gt;alert(1)&lt;/script&gt;</h2>" in page
        assert '<td class="key">Super + &lt;</td>' in page
        assert '<td class="action">launch &lt;img</td>' in page
        assert "foo &quot;quoted&quot; &amp; &#39;single&#39;" in page
        assert "<script" not in page
        assert "<img" not in page

    def test_the_super_header_is_escaped(self, run_lua: RunLua) -> None:
        text = '[modifier_combinations]\nsuper = "<b>x</b>"\n' + _keys('"super + J" = "balance"')

        page = _html_of(run_lua, text)

        assert "Super = &lt;b&gt;x&lt;/b&gt;" in page
        assert "<b>" not in page

    @pytest.mark.parametrize(
        ("raw", "escaped"),
        [
            ('<a href="x">&\'', "&lt;a href=&quot;x&quot;&gt;&amp;&#39;"),
            ("&amp;", "&amp;amp;"),
            ("plain", "plain"),
            ("", ""),
        ],
    )
    def test_escape_replaces_each_special_character_once(
        self, run_lua: RunLua, raw: str, escaped: str
    ) -> None:
        assert _eval(run_lua, "m.escape(DATA.raw)", raw=raw) == escaped

    def test_the_page_loads_nothing_from_outside(self, run_lua: RunLua) -> None:
        pages = [
            _html_of(run_lua, _render_rift()),
            _html(run_lua, "m.error_model(DATA.message)", message="x"),
            _html(run_lua, "nil"),
        ]

        for page in pages:
            assert not EXTERNAL_REFERENCE.search(page)

    def test_the_error_model_shows_its_message_and_no_sheet(self, run_lua: RunLua) -> None:
        page = _html(run_lua, "m.error_model(DATA.message)", message="Cannot read <the> config")

        assert '<p class="error">Cannot read &lt;the&gt; config</p>' in page
        assert "<main>" not in page
        assert "<section" not in page
        assert "Esc to close" in page

    def test_the_error_model_is_an_error_with_no_groups(self, run_lua: RunLua) -> None:
        model = _doc(_eval(run_lua, "m.error_model(DATA.message)", message="boom"))

        assert model["error"] == "boom"
        assert model["groups"] == []

    @pytest.mark.parametrize("text", ["", "[keys]\n"])
    def test_a_model_without_groups_says_there_are_no_bindings(
        self, run_lua: RunLua, text: str
    ) -> None:
        page = _html_of(run_lua, text)

        assert "has no key bindings" in page
        assert "<main>" not in page

    @pytest.mark.parametrize("model", ["nil", "'text'", "42"])
    def test_a_model_that_is_not_a_table_shows_the_fallback_message(
        self, run_lua: RunLua, model: str
    ) -> None:
        page = _html(run_lua, model)

        assert "No keys to show." in page
        assert "<main>" not in page

    def test_a_model_without_a_groups_field_has_no_bindings(self, run_lua: RunLua) -> None:
        assert "has no key bindings" in _html(run_lua, "{}")

    @pytest.mark.parametrize(
        "model",
        ["m.build(DATA.text)", "m.error_model('boom')", "nil", "'text'", "{}", "{ groups = {} }"],
    )
    def test_the_html_of_a_model_is_the_rift_keys_page_around_its_body(
        self, run_lua: RunLua, model: str
    ) -> None:
        text = _render_rift()
        page = _html(run_lua, model, text=text)
        body = _text(_eval(run_lua, f"m.body({model})", text=text))

        assert page == _text(_eval(run_lua, f"m.page('Rift keys', m.body({model}))", text=text))
        assert page.endswith(f"</style></head><body>{body}</body></html>\n")
        assert "<title>Rift keys</title>" in page

    def test_the_body_is_a_fragment_without_the_document_around_it(self, run_lua: RunLua) -> None:
        body = _text(_eval(run_lua, "m.body(m.build(DATA.text))", text=_render_rift()))

        assert body.startswith("<header><h1>Rift keys</h1>")
        assert "Esc to close" in body
        assert body.endswith("</main>")
        for document_part in ("<!DOCTYPE", "<html", "<title", "<style", "<body"):
            assert document_part not in body

    def test_the_page_escapes_its_title_and_takes_its_body_as_it_is(self, run_lua: RunLua) -> None:
        page = _text(
            _eval(run_lua, "m.page(DATA.title, DATA.body)", title="<b>&'\"x", body="<p>kept</p>")
        )

        assert page.startswith("<!DOCTYPE html>\n")
        assert "<title>&lt;b&gt;&amp;&#39;&quot;x</title>" in page
        assert "<b>&" not in page
        assert page.endswith("<body><p>kept</p></body></html>\n")
        assert not EXTERNAL_REFERENCE.search(page)

    def test_the_style_covers_the_note_and_the_header_of_the_app_part(
        self, run_lua: RunLua
    ) -> None:
        page = _text(_eval(run_lua, "m.page('t', '')"))

        assert ".note{" in page
        assert "main+header" in page

    def test_the_page_for_a_text_that_was_not_a_string_says_it_could_not_be_read(
        self, run_lua: RunLua
    ) -> None:
        assert "could not be read" in _html(run_lua, "m.build(42)")


HS_SCRIPT: Final = (Path(__file__).resolve().parent / "lua/keys_help_hs.lua").read_text(
    encoding="utf-8"
)

MAIN_FRAME: Final[Doc] = {"x": 0, "y": 0, "w": 1000, "h": 800}
OTHER_FRAME: Final[Doc] = {"x": 2000, "y": 100, "w": 1600, "h": 900}
START: Final[Doc] = {"op": "start"}
TOGGLE: Final[Doc] = {"op": "toggle"}
ESCAPE: Final[Doc] = {"op": "escape"}
STOP: Final[Doc] = {"op": "stop"}
RELOAD: Final[Doc] = {"op": "reload"}
FALLBACK_MODIFIERS: Final = ["ctrl", "alt"]
MAIN_UUID: Final = "UUID-MAIN-DISPLAY"
OTHER_UUID: Final = "UUID-OTHER-DISPLAY"

CLOCK: Final = 1_000_000
REFRESH_SECONDS: Final = 600
GLYPHS: Final[list[JsonValue]] = [[36, "↩"], [100, LEFT]]
KEYS_DIR: Final = Path(".local/state/hammerspoon/keys-help")


def _drive(
    run_lua: RunLua,
    home: Path,
    steps: list[Doc],
    *,
    config: str | None = None,
    focused: bool = False,
    task: str | None = None,
    kitty: str | None = None,
    usercontent: bool = True,
    uuid_raises: bool = False,
    navigation: bool = False,
) -> Doc:
    (home / ".config/rift").mkdir(parents=True, exist_ok=True)
    if config is not None:
        (home / ".config/rift/config.toml").write_text(config, encoding="utf-8")
    if kitty is not None:
        (home / ".config/kitty").mkdir(parents=True, exist_ok=True)
        (home / ".config/kitty/kitty.conf").write_text(kitty, encoding="utf-8")
    data: Doc = {
        "root": str(HAMMERSPOON),
        "home": str(home),
        "steps": list(steps),
        "focused": focused,
        "main_frame": MAIN_FRAME,
        "other_frame": OTHER_FRAME,
        "main_uuid": MAIN_UUID,
        "other_uuid": OTHER_UUID,
        "uuid_raises": uuid_raises,
        "task_start": task,
        "no_usercontent": not usercontent,
        "navigation_callback": navigation,
        "clock": CLOCK,
        "glyphs": GLYPHS,
    }
    return _doc(run_lua(HS_SCRIPT, data))


def _write(text: str) -> Doc:
    return {"op": "write", "text": text}


def _view(result: Doc, index: int = 0) -> Doc:
    return _doc(_items(result["views"])[index])


def _snap(result: Doc, index: int) -> Doc:
    return _doc(_items(result["snaps"])[index])


def _state(snap: Doc, name: str) -> Doc:
    return _doc(snap[name])


def _hotkey(result: Doc, key: str) -> Doc:
    matching = [
        hotkey
        for hotkey in (_doc(item) for item in _items(result["hotkeys"]))
        if hotkey["key"] == key
    ]
    assert matching, f"no hotkey bound to {key!r}"
    return matching[-1]


def _printed(result: Doc) -> list[str]:
    return [_text(line) for line in _items(result["printed"])]


EDITOR_ID: Final = "com.example.Editor"
BROWSER_ID: Final = "com.example.Browser"
EDITOR_VERSION: Final = "1.0 (100)"
EDITOR: Final[Doc] = {
    "bundle_id": EDITOR_ID,
    "name": "Editor",
    "path": "/Applications/Editor.app",
    "info": {"CFBundleShortVersionString": "1.0", "CFBundleVersion": "100"},
}
BROWSER: Final[Doc] = {
    "bundle_id": BROWSER_ID,
    "name": "Browser",
    "path": "/Applications/Browser.app",
    "info": {"CFBundleShortVersionString": "7", "CFBundleVersion": "7"},
}
SAVE_ROW: Final = '<td class="key">Cmd + S</td><td class="action">Save</td>'
REDO_ROW: Final = '<td class="key">Shift + Cmd + Z</td><td class="action">Redo</td>'
LOADING: Final = "Loading menu shortcuts"
FILE_GROUPS: Final[list[JsonValue]] = [
    {
        "title": "File",
        "rows": [
            {"key_text": "Cmd + S", "action": "Save"},
            {"key_text": "Cmd + W", "action": "Close"},
        ],
    },
    {"title": "Edit", "rows": [{"key_text": "Cmd + Z", "action": "Undo"}]},
]
EDITED_GROUPS: Final[JsonValue] = [
    FILE_GROUPS[0],
    {
        "title": "Edit",
        "rows": [
            {"key_text": "Cmd + Z", "action": "Undo"},
            {"key_text": "Shift + Cmd + Z", "action": "Redo"},
        ],
    },
]


def _item(
    title: str,
    char: str | None = None,
    *,
    mods: list[JsonValue] | None = None,
    glyph: int | None = None,
) -> Doc:
    return {
        "AXTitle": title,
        "AXMenuItemCmdChar": char,
        "AXMenuItemCmdModifiers": mods,
        "AXMenuItemCmdGlyph": glyph,
    }


def _menu(title: str, *items: Doc) -> Doc:
    children: list[JsonValue] = [*items]
    return {"AXTitle": title, "AXChildren": [children]}


def _tree(*menus: Doc) -> list[JsonValue]:
    return [*menus]


CMD: Final[list[JsonValue]] = ["cmd"]
FILE_TREE: Final = _tree(
    _menu("File", _item("Save", "S", mods=CMD), _item("Close", "W", mods=CMD)),
    _menu("Edit", _item("Undo", "Z", mods=CMD), _item("Cut")),
    _menu("Help", _item("Search")),
)
EDITED_TREE: Final = _tree(
    _menu("File", _item("Save", "S", mods=CMD), _item("Close", "W", mods=CMD)),
    _menu("Edit", _item("Undo", "Z", mods=CMD), _item("Redo", "Z", mods=["cmd", "shift"])),
)


def _front(app: Doc | None = None) -> Doc:
    return {"op": "front", "app": app}


def _app(**changes: JsonValue) -> Doc:
    return {**EDITOR, **changes}


def _deliver(tree: JsonValue = None, index: int | None = None) -> Doc:
    return {"op": "deliver", "tree": tree, "index": index}


def _advance(seconds: int) -> Doc:
    return {"op": "advance", "seconds": seconds}


def _op(name: str, **fields: JsonValue) -> Doc:
    return {"op": name, **fields}


def _cache_file(home: Path, bundle_id: str = EDITOR_ID) -> Path:
    return home / KEYS_DIR / f"{bundle_id}.json"


def _record(
    bundle_id: str = EDITOR_ID,
    version: str | None = EDITOR_VERSION,
    groups: JsonValue = FILE_GROUPS,
    *,
    age: int = 0,
    format_: int = 1,
) -> Doc:
    return {
        "format": format_,
        "bundle_id": bundle_id,
        "version": version,
        "app": "Editor",
        "fetched_at": CLOCK - age,
        "groups": groups,
    }


def _seed(home: Path, text: str, bundle_id: str = EDITOR_ID) -> None:
    path = _cache_file(home, bundle_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _seed_record(home: Path, record: Doc | None = None) -> None:
    stored = record if record is not None else _record()
    _seed(home, json.dumps(stored), _text(stored["bundle_id"]))


def _stored(home: Path, bundle_id: str = EDITOR_ID) -> Doc:
    return _doc(json.loads(_cache_file(home, bundle_id).read_text(encoding="utf-8")))


def _count(snap: Doc, name: str) -> int:
    value = snap[name]
    assert isinstance(value, int), value
    return value


def _page_at(result: Doc, index: int) -> str:
    return _text(_snap(result, index)["last_page"])


def _pages(result: Doc, index: int = 0) -> list[str]:
    return [_text(page) for page in _items(_view(result, index)["pages"])]


def _number(value: JsonValue) -> int:
    assert isinstance(value, int), value
    return value


SET_PANEL: Final = re.compile(r"setPanel\((\d+),(\".*\")\)", re.DOTALL)


def _scripts(result: Doc, snap_index: int | None = None, view: int | None = None) -> list[str]:
    """The scripts the views were asked to evaluate, up to a snapshot; `view` is 0-based."""
    entries = [_doc(entry) for entry in _items(result["js_log"])]
    if snap_index is not None:
        entries = entries[: _count(_snap(result, snap_index), "js_calls")]
    return [
        _text(entry["script"])
        for entry in entries
        if view is None or _number(entry["view"]) == view + 1
    ]


def _updates(
    result: Doc, snap_index: int | None = None, view: int | None = None
) -> list[tuple[int, str]]:
    """The (tab, html) of every setPanel script evaluated, up to a snapshot."""
    updates: list[tuple[int, str]] = []
    for script in _scripts(result, snap_index, view):
        found = SET_PANEL.fullmatch(script)
        if found is not None:
            updates.append((int(found[1]), _text(json.loads(found[2]))))
    return updates


def _panel_of(page: str, tab: int) -> str:
    found = re.search(
        rf'<div id="panel-{tab}" class="panel(?: on)?">(.*?)</div>(?=<div id="panel-|<script>)',
        page,
        re.DOTALL,
    )
    assert found is not None, f"no panel {tab} in the page"
    return found[1]


def _shown(result: Doc, snap_index: int, tab: int) -> str:
    """What the newest view shows in the tab once the step of `snap_index` is done."""
    snap = _snap(result, snap_index)
    shown = _panel_of(_text(snap["last_page"]), tab)
    for updated, html in _updates(result, snap_index, _count(snap, "created_views") - 1):
        if updated == tab:
            shown = html
    return shown


class TestKeysHelpModule:
    def test_start_binds_super_slash_and_holds_a_disabled_escape(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START], config=_render_rift())

        toggle, escape = _hotkey(result, "/"), _hotkey(result, "escape")
        assert toggle["mods"] == FALLBACK_MODIFIERS
        assert toggle["enabled"] is True
        assert escape["mods"] == []
        assert escape["enabled"] is False
        assert result["views"] == []
        assert _printed(result) == []

    @pytest.mark.parametrize(
        ("super_text", "modifiers"),
        [
            ("Ctrl + Alt", ["ctrl", "alt"]),
            ("Cmd + Alt", ["cmd", "alt"]),
            ("Meta", ["cmd"]),
            ("Ctrl + Shift", ["ctrl", "shift"]),
            ("Shift", ["shift"]),
            ("Alt + Alt + Ctrl", ["alt", "ctrl"]),
        ],
    )
    def test_the_toggle_uses_the_configured_super_alone_without_adding_shift(
        self, run_lua: RunLua, tmp_path: Path, super_text: str, modifiers: list[str]
    ) -> None:
        config = _render_rift(devbox_rift_super=super_text)

        result = _drive(run_lua, tmp_path, [START], config=config)

        assert _hotkey(result, "/")["mods"] == modifiers
        assert _printed(result) == []

    @pytest.mark.parametrize(
        "config",
        [
            None,
            "",
            '[keys]\n"super + J" = "balance"\n',
            '[modifier_combinations]\nsuper = "Hyper"\n',
            '[modifier_combinations]\nsuper = ""\n',
        ],
    )
    def test_without_a_usable_super_the_toggle_falls_back_and_says_so(
        self, run_lua: RunLua, tmp_path: Path, config: str | None
    ) -> None:
        result = _drive(run_lua, tmp_path, [START], config=config)

        assert _hotkey(result, "/")["mods"] == FALLBACK_MODIFIERS
        (message,) = _printed(result)
        assert "Ctrl+Opt+/" in message
        assert "Shift" not in message
        assert str(tmp_path / ".config/rift/config.toml") in message

    def test_showing_opens_one_borderless_floating_view_on_the_main_screen(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE], config=_render_rift())

        view = _view(result)
        assert len(_items(result["views"])) == 1
        assert view["frame"] == {"x": 150, "y": 80, "w": 700, "h": 640}
        assert view["style"] == ["borderless"]
        assert view["level"] == "floating-level"
        assert view["text_entry"] is False
        assert view["shadow"] is True
        assert view["shown"] is True
        assert view["deleted"] is False

    def test_showing_with_a_focused_window_uses_the_screen_of_that_window(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE], config=_render_rift(), focused=True)

        assert _view(result)["frame"] == {"x": 2240, "y": 190, "w": 1120, "h": 720}

    def test_the_view_shows_the_sheet_of_the_deployed_config(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE], config=_render_rift())

        page = _text(_view(result)["page"])
        assert "<title>Keys</title>" in page
        assert "<title>Rift keys</title>" not in page
        assert "<h1>Rift keys</h1>" in page
        assert f"switch to workspace 1{ELLIPSIS}9" in page
        assert "Super = Ctrl + Opt" in page

    def test_escape_is_enabled_only_while_the_view_is_visible(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE, TOGGLE], config=_render_rift())

        assert _state(_snap(result, 0), "escape")["enabled"] is False
        assert _snap(result, 1)["live_views"] == 1
        assert _state(_snap(result, 1), "escape")["enabled"] is True
        assert _snap(result, 2)["live_views"] == 0
        assert _state(_snap(result, 2), "escape")["enabled"] is False

    def test_the_second_toggle_deletes_the_view_and_a_third_opens_a_new_one(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE, TOGGLE, TOGGLE], config=_render_rift())

        assert _view(result, 0)["deleted"] is True
        assert _view(result, 1)["deleted"] is False
        assert _snap(result, 3)["created_views"] == 2
        assert _snap(result, 3)["live_views"] == 1
        assert _state(_snap(result, 3), "escape")["enabled"] is True

    def test_escape_closes_the_view_and_disables_itself(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE, ESCAPE], config=_render_rift())

        closed = _snap(result, 2)
        assert closed["live_views"] == 0
        assert _view(result)["deleted"] is True
        assert _state(closed, "escape")["enabled"] is False
        assert _state(closed, "toggle")["enabled"] is True

    def test_the_sheet_can_be_shown_again_after_escape(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE, ESCAPE, TOGGLE], config=_render_rift())

        assert _snap(result, 3)["live_views"] == 1
        assert _snap(result, 3)["created_views"] == 2

    def test_a_changed_config_is_read_again_on_the_next_show(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        first = _keys('"super + J" = { move_focus = "left" }')
        second = _keys('"super + K" = "toggle_fullscreen"')
        steps = [START, TOGGLE, TOGGLE, _write(second), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=first)

        before, after = _text(_view(result, 0)["page"]), _text(_view(result, 1)["page"])
        assert "focus left" in before
        assert "toggle fullscreen" not in before
        assert "toggle fullscreen" in after
        assert "focus left" not in after

    def test_a_missing_config_shows_the_error_page_and_no_sheet(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE], config=None)

        page = _text(_view(result)["page"])
        assert "Cannot read the Rift config" in page
        assert "<main>" not in page
        assert _state(_snap(result, 1), "escape")["enabled"] is True

    def test_a_config_that_is_a_directory_shows_the_error_page(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        (tmp_path / ".config/rift/config.toml").mkdir(parents=True)

        result = _drive(run_lua, tmp_path, [START, TOGGLE])

        page = _text(_view(result)["page"])
        assert "Cannot read the Rift config" in page
        assert "<main>" not in page

    def test_a_model_that_raises_shows_the_error_page_instead_of_failing_the_hotkey(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps: list[Doc] = [START, {"op": "break_build"}, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        page = _text(_view(result)["page"])
        assert "Cannot show the keys of" in page
        assert "boom" in page
        assert "<main>" not in page
        assert _snap(result, 2)["live_views"] == 1

    def test_stop_while_visible_deletes_the_view_and_both_hotkeys(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE, STOP], config=_render_rift())

        stopped = _snap(result, 2)
        assert stopped["live_views"] == 0
        assert _state(stopped, "toggle") == {"enabled": False, "deleted": True}
        assert _state(stopped, "escape") == {"enabled": False, "deleted": True}

    def test_stop_while_hidden_deletes_both_hotkeys(self, run_lua: RunLua, tmp_path: Path) -> None:
        result = _drive(run_lua, tmp_path, [START, STOP], config=_render_rift())

        stopped = _snap(result, 1)
        assert _state(stopped, "toggle")["deleted"] is True
        assert _state(stopped, "escape")["deleted"] is True
        assert result["views"] == []

    def test_stop_before_start_does_nothing(self, run_lua: RunLua, tmp_path: Path) -> None:
        result = _drive(run_lua, tmp_path, [STOP], config=_render_rift())

        assert result["hotkeys"] == []
        assert result["views"] == []

    def test_stop_twice_is_harmless(self, run_lua: RunLua, tmp_path: Path) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE, STOP, STOP], config=_render_rift())

        assert _snap(result, 3)["live_views"] == 0

    def test_start_again_after_stop_binds_a_fresh_working_toggle(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, STOP, START, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _snap(result, 3)["live_views"] == 1
        assert _state(_snap(result, 3), "toggle") == {"enabled": True, "deleted": False}


class TestAppMenusOnThePage:
    def test_a_show_without_a_cache_says_loading_then_the_callback_fills_the_open_view(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        loading = _shown(result, 2, 2)
        assert "<h1>Editor</h1>" in loading
        assert LOADING in loading
        assert SAVE_ROW not in loading
        assert _count(_snap(result, 2), "undelivered") == 1
        assert _scripts(result, 2) == []
        filled = _shown(result, 3, 2)
        assert "<h1>Editor</h1>" in filled
        assert SAVE_ROW in filled
        assert LOADING not in filled
        assert _count(_snap(result, 3), "created_views") == 1
        assert _pages(result) == [_page_at(result, 2)]
        assert _updates(result) == [(2, filled)]
        assert result["fetch_log"] == [EDITOR_ID]

    def test_the_page_is_titled_keys_and_lists_the_rift_part_before_the_app_part(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        page = _page_at(result, 3)
        assert "<title>Keys</title>" in page
        assert page.index("<h1>Rift keys</h1>") < page.index("<h1>Editor</h1>")
        assert page.index(f"switch to workspace 1{ELLIPSIS}9") < page.index("<h1>Editor</h1>")
        assert f"switch to workspace 1{ELLIPSIS}9" in _shown(result, 3, 1)
        filled = _shown(result, 3, 2)
        assert "<h2>File</h2>" in filled
        assert "<h2>Edit</h2>" in filled
        assert "<h2>Help</h2>" not in filled
        assert SAVE_ROW in filled

    def test_the_menus_are_stored_as_one_json_record_written_through_a_rename(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        cache = _cache_file(tmp_path)
        assert _stored(tmp_path) == _record()
        (rename,) = (_doc(item) for item in _items(result["renames"]))
        assert rename["from"] == f"{cache}.tmp"
        assert rename["to"] == str(cache)
        assert json.loads(_text(rename["content"])) == _record()
        assert not Path(f"{cache}.tmp").exists()
        assert [path.name for path in cache.parent.iterdir()] == [cache.name]

    def test_a_second_show_makes_no_fetch_and_renders_the_menus_at_once(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE), TOGGLE, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]
        assert _count(_snap(result, 5), "created_views") == 2
        assert SAVE_ROW in _page_at(result, 5)
        assert LOADING not in _page_at(result, 5)
        assert _pages(result, 1) == [_page_at(result, 5)]

    def test_after_a_reload_the_menus_come_from_the_disk_without_a_fetch(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE), TOGGLE, RELOAD, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]
        assert SAVE_ROW in _page_at(result, 6)
        assert LOADING not in _page_at(result, 6)

    def test_a_record_already_on_the_disk_is_shown_at_once(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path)

        result = _drive(run_lua, tmp_path, [START, _front(EDITOR), TOGGLE], config=_render_rift())

        assert SAVE_ROW in _page_at(result, 2)
        assert '<td class="key">Cmd + Z</td><td class="action">Undo</td>' in _page_at(result, 2)
        assert LOADING not in _page_at(result, 2)
        assert result["fetch_log"] == []

    def test_a_new_version_of_the_app_is_fetched_again_and_replaces_the_record(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        upgraded = _app(info={"CFBundleShortVersionString": "2.0", "CFBundleVersion": "200"})
        steps = [
            START,
            _front(EDITOR),
            TOGGLE,
            _deliver(FILE_TREE),
            TOGGLE,
            _front(upgraded),
            TOGGLE,
            _deliver(EDITED_TREE),
        ]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert LOADING in _shown(result, 6, 2)
        assert SAVE_ROW not in _shown(result, 6, 2)
        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]
        assert REDO_ROW in _shown(result, 7, 2)
        assert _stored(tmp_path)["version"] == "2.0 (200)"

    @pytest.mark.parametrize(
        "path_and_info",
        [{}, {"path": "/Applications/Editor.app"}],
        ids=["no path", "no Info.plist"],
    )
    def test_an_app_without_a_version_is_cached_like_any_other(
        self, run_lua: RunLua, tmp_path: Path, path_and_info: Doc
    ) -> None:
        unversioned: Doc = {k: v for k, v in EDITOR.items() if k not in {"path", "info"}}
        app = {**unversioned, **path_and_info}
        steps = [START, _front(app), TOGGLE, _deliver(FILE_TREE), TOGGLE, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]
        assert SAVE_ROW in _page_at(result, 5)
        assert "version" not in _stored(tmp_path)

    @pytest.mark.parametrize(
        "stored",
        [
            "not json {",
            "",
            "[]",
            '"text"',
            "null",
            json.dumps(_record(format_=2)),
            json.dumps(_record(version="0.9")),
            json.dumps(_record(version=None)),
            json.dumps(_record(bundle_id=BROWSER_ID)),
            json.dumps({**_record(), "fetched_at": "yesterday"}),
            json.dumps({**_record(), "groups": "none"}),
            json.dumps(_record(groups=[{"title": "File"}])),
            json.dumps(_record(groups=[{"title": "File", "rows": [{"key_text": "Cmd + S"}]}])),
        ],
        ids=[
            "garbage",
            "empty file",
            "empty array",
            "a string",
            "null",
            "other format",
            "other version",
            "no version",
            "other bundle",
            "bad fetched_at",
            "bad groups",
            "group without rows",
            "row without action",
        ],
    )
    def test_a_corrupt_or_foreign_cache_file_is_a_miss_and_the_menus_are_fetched(
        self, run_lua: RunLua, tmp_path: Path, stored: str
    ) -> None:
        _seed(tmp_path, stored)

        result = _drive(
            run_lua,
            tmp_path,
            [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE)],
            config=_render_rift(),
        )

        assert LOADING in _shown(result, 2, 2)
        assert result["fetch_log"] == [EDITOR_ID]
        assert SAVE_ROW in _shown(result, 3, 2)
        assert _stored(tmp_path) == _record()

    def test_a_cache_path_that_cannot_be_read_is_a_miss(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _cache_file(tmp_path).mkdir(parents=True)

        result = _drive(run_lua, tmp_path, [START, _front(EDITOR), TOGGLE], config=_render_rift())

        assert LOADING in _page_at(result, 2)
        assert result["fetch_log"] == [EDITOR_ID]

    def test_an_app_without_menu_shortcuts_says_so_and_is_cached_as_empty(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        bare = _tree(_menu("Help", _item("Search")), _menu("Window", _item("Minimise")))
        steps = [START, _front(EDITOR), TOGGLE, _deliver(bare), TOGGLE, RELOAD, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert "No menu shortcuts." in _shown(result, 3, 2)
        assert _stored(tmp_path)["groups"] == []
        assert "No menu shortcuts." in _shown(result, 6, 2)
        assert result["fetch_log"] == [EDITOR_ID]

    def test_menu_glyphs_of_the_application_module_name_keys_without_a_character(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        tree = _tree(_menu("Edit", _item("New Line", glyph=36, mods=CMD), _item("Back", glyph=7)))
        steps = [START, _front(EDITOR), TOGGLE, _deliver(tree)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        panel = _shown(result, 3, 2)
        assert f'<td class="key">Cmd + {ENTER}</td><td class="action">New Line</td>' in panel
        assert "Back" not in panel

    def test_the_app_name_and_every_menu_text_are_escaped(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        tree = _tree(
            _menu("<script>x</script>", _item("<img src=x>", "&", mods=CMD)),
        )
        steps = [START, _front(_app(name="<Ed&itor>")), TOGGLE, _deliver(tree)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        panel = _shown(result, 3, 2)
        assert "<h1>&lt;Ed&amp;itor&gt;</h1>" in panel
        assert "<h2>&lt;script&gt;x&lt;/script&gt;</h2>" in panel
        assert '<td class="key">Cmd + &amp;</td><td class="action">&lt;img src=x&gt;</td>' in panel
        assert "<script" not in panel
        assert "<img" not in panel
        (script,) = _scripts(result, 3)
        assert "<" not in script
        assert "&lt;Ed&amp;itor&gt;" in _page_at(result, 3)
        assert "<Ed&itor>" not in _page_at(result, 3)

    def test_a_bundle_id_cannot_write_outside_the_cache_directory(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        app = _app(bundle_id="../../escape")
        steps = [START, _front(app), TOGGLE, _deliver(FILE_TREE)]

        _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*.json")) == [
            KEYS_DIR / ".._.._escape.json"
        ]
        assert not (tmp_path / "escape.json").exists()

    def test_two_apps_keep_separate_records(self, run_lua: RunLua, tmp_path: Path) -> None:
        steps = [
            START,
            _front(EDITOR),
            TOGGLE,
            _deliver(FILE_TREE),
            TOGGLE,
            _front(BROWSER),
            TOGGLE,
            _deliver(EDITED_TREE),
        ]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID, BROWSER_ID]
        assert _stored(tmp_path)["groups"] == FILE_GROUPS
        assert _stored(tmp_path, BROWSER_ID)["bundle_id"] == BROWSER_ID
        assert _stored(tmp_path, BROWSER_ID)["groups"] == EDITED_GROUPS
        assert "<h1>Browser</h1>" in _shown(result, 7, 2)
        assert REDO_ROW in _shown(result, 7, 2)

    def test_no_frontmost_app_shows_the_rift_tab_alone_without_a_fetch(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, TOGGLE], config=_render_rift())

        page = _page_at(result, 1)
        assert f"switch to workspace 1{ELLIPSIS}9" in _shown(result, 1, 1)
        assert 'id="tab-1"' in page
        assert 'id="tab-2"' not in page
        assert 'id="panel-2"' not in page
        assert "<h1>Frontmost app</h1>" not in page
        assert result["fetch_log"] == []
        assert _scripts(result) == []
        assert _state(_snap(result, 1), "escape")["enabled"] is True

    @pytest.mark.parametrize(
        ("name", "message"),
        [
            ("Ghost", "Ghost has no bundle id, so its menus are not read."),
            (None, "The frontmost app has no bundle id, so its menus are not read."),
        ],
    )
    def test_an_app_without_a_bundle_id_is_named_and_not_read(
        self, run_lua: RunLua, tmp_path: Path, name: str | None, message: str
    ) -> None:
        app: Doc = {"name": name, "path": "/Applications/Ghost.app"}

        result = _drive(run_lua, tmp_path, [START, _front(app), TOGGLE], config=_render_rift())

        assert message in _shown(result, 2, 2)
        assert result["fetch_log"] == []
        assert list(tmp_path.rglob("*.json")) == []

    def test_an_app_without_a_name_is_labelled_by_its_bundle_id_and_read(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        nameless: Doc = {k: v for k, v in EDITOR.items() if k != "name"}
        steps = [START, _front(nameless), TOGGLE, _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        page = _page_at(result, 2)
        assert f'<span class="num">2</span>{EDITOR_ID}</button>' in page
        assert f"<h1>{EDITOR_ID}</h1>" in _shown(result, 2, 2)
        assert "<h1>Frontmost app</h1>" not in page
        assert SAVE_ROW in _shown(result, 3, 2)
        assert _stored(tmp_path)["groups"] == FILE_GROUPS


class TestAppMenuFetchFailures:
    @pytest.mark.parametrize(
        "tree", [None, "text", 42, True], ids=["nil", "string", "number", "bool"]
    )
    def test_an_answer_that_is_not_a_tree_becomes_a_message_and_nothing_stays_fetching(
        self, run_lua: RunLua, tmp_path: Path, tree: JsonValue
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, _deliver(tree), TOGGLE, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        failed = _shown(result, 3, 2)
        assert "Cannot read the menus: the app did not answer" in failed
        assert LOADING not in failed
        assert [tab for tab, _ in _updates(result, 3)] == [2]
        assert not _cache_file(tmp_path).exists()
        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]
        assert LOADING in _shown(result, 5, 2)

    def test_a_get_menu_items_that_raises_becomes_a_message_and_the_next_show_tries_again(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        app = _app(fetch_error="Accessibility is off")
        steps = [START, _front(app), TOGGLE, TOGGLE, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert "Cannot read the menus: Accessibility is off" in _shown(result, 2, 2)
        assert LOADING not in _shown(result, 2, 2)
        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]
        assert "Cannot read the menus: Accessibility is off" in _shown(result, 4, 2)

    def test_a_callback_that_raises_becomes_a_message_and_the_next_show_tries_again(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [
            START,
            _front(EDITOR),
            TOGGLE,
            _op("clock_raises", on=True),
            _deliver(FILE_TREE),
            _op("clock_raises", on=False),
            TOGGLE,
            TOGGLE,
        ]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert "Cannot read the menus: clock unavailable" in _shown(result, 4, 2)
        assert not _cache_file(tmp_path).exists()
        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]
        assert LOADING in _shown(result, 7, 2)

    @pytest.mark.parametrize(
        "broken",
        [".local", "keys-help"],
        ids=["parent is a file", "cache directory is a file"],
    )
    def test_a_cache_that_cannot_be_written_is_printed_and_the_menus_still_show(
        self, run_lua: RunLua, tmp_path: Path, broken: str
    ) -> None:
        target = tmp_path / ".local" if broken == ".local" else tmp_path / KEYS_DIR
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("in the way", encoding="utf-8")
        steps = [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE), TOGGLE, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        (message,) = _printed(result)
        assert message.startswith(f"keys_help: cannot cache the menus of {EDITOR_ID}: ")
        assert SAVE_ROW in _shown(result, 3, 2)
        assert result["fetch_log"] == [EDITOR_ID]
        assert SAVE_ROW in _shown(result, 5, 2)


class TestAppMenuCallbacks:
    def test_a_callback_after_the_view_was_closed_leaves_the_view_alone_but_keeps_the_menus(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, TOGGLE, _deliver(FILE_TREE), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 4), "js_calls") == _count(_snap(result, 3), "js_calls") == 0
        assert _pages(result) == [_page_at(result, 2)]
        assert _stored(tmp_path) == _record()
        assert SAVE_ROW in _shown(result, 5, 2)
        assert result["fetch_log"] == [EDITOR_ID]

    def test_a_callback_for_another_app_does_not_touch_the_view_of_the_one_shown(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [
            START,
            _front(EDITOR),
            TOGGLE,
            TOGGLE,
            _front(BROWSER),
            TOGGLE,
            _deliver(FILE_TREE, index=1),
            _deliver(EDITED_TREE, index=2),
        ]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID, BROWSER_ID]
        assert _count(_snap(result, 6), "js_calls") == _count(_snap(result, 5), "js_calls")
        assert LOADING in _shown(result, 6, 2)
        assert _stored(tmp_path)["groups"] == FILE_GROUPS
        assert _count(_snap(result, 7), "js_calls") == _count(_snap(result, 6), "js_calls") + 1
        assert REDO_ROW in _shown(result, 7, 2)
        assert "<h1>Browser</h1>" in _shown(result, 7, 2)

    def test_a_failed_refresh_keeps_the_menus_on_the_page_and_the_next_show_refreshes_again(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(age=REFRESH_SECONDS))
        steps = [START, _front(EDITOR), TOGGLE, _deliver(None), TOGGLE, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert SAVE_ROW in _shown(result, 3, 2)
        assert "Cannot read" not in _shown(result, 3, 2)
        assert _count(_snap(result, 3), "js_calls") == 0
        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]
        assert SAVE_ROW in _shown(result, 5, 2)

    def test_a_fetch_in_flight_is_not_started_twice_and_the_new_view_gets_its_answer(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, TOGGLE, TOGGLE, _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]
        assert LOADING in _shown(result, 4, 2)
        assert _count(_snap(result, 4), "undelivered") == 1
        assert _scripts(result, 4) == []
        assert SAVE_ROW in _shown(result, 5, 2)
        assert len(_pages(result, 0)) == len(_pages(result, 1)) == 1
        assert [tab for tab, _ in _updates(result, view=1)] == [2]
        assert _updates(result, view=0) == []

    def test_a_refresh_in_flight_is_not_started_twice_and_the_new_view_gets_the_changes(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(age=REFRESH_SECONDS))
        steps = [START, _front(EDITOR), TOGGLE, TOGGLE, TOGGLE, _deliver(EDITED_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]
        assert SAVE_ROW in _shown(result, 4, 2)
        assert REDO_ROW not in _shown(result, 4, 2)
        assert REDO_ROW in _shown(result, 5, 2)
        assert len(_pages(result, 0)) == 1
        assert _updates(result, view=0) == []


class TestAppMenuFetchTimeout:
    FETCH_TIMEOUT_SECONDS: Final = 30

    @pytest.mark.parametrize(
        ("waited", "restarted"),
        [
            (FETCH_TIMEOUT_SECONDS - 1, False),
            (FETCH_TIMEOUT_SECONDS, True),
            (FETCH_TIMEOUT_SECONDS + 1, True),
            (REFRESH_SECONDS, True),
        ],
        ids=["one second early", "at the timeout", "past it", "far past it"],
    )
    def test_a_read_that_never_answers_blocks_a_new_one_only_until_the_timeout(
        self, run_lua: RunLua, tmp_path: Path, waited: int, *, restarted: bool
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, TOGGLE, _advance(waited), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 3), "fetches") == 1
        assert _count(_snap(result, 5), "fetches") == (2 if restarted else 1)
        assert result["fetch_log"] == ([EDITOR_ID, EDITOR_ID] if restarted else [EDITOR_ID])
        assert LOADING in _shown(result, 5, 2)

    def test_the_timeout_is_counted_from_the_start_of_the_read_not_from_each_show(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        half = self.FETCH_TIMEOUT_SECONDS // 2
        steps = [
            START,
            _front(EDITOR),
            TOGGLE,
            TOGGLE,
            _advance(half),
            TOGGLE,
            TOGGLE,
            _advance(half),
            TOGGLE,
        ]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 5), "fetches") == 1
        assert _count(_snap(result, 8), "fetches") == 2

    @pytest.mark.parametrize("step_back", [1, 3600], ids=["one second", "one hour"])
    def test_a_clock_that_goes_backwards_does_not_block_a_new_read_forever(
        self, run_lua: RunLua, tmp_path: Path, step_back: int
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, TOGGLE, _advance(-step_back), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 3), "fetches") == 1
        assert _count(_snap(result, 5), "fetches") == 2

    def test_the_late_answer_of_an_abandoned_read_leaves_the_newer_read_in_flight(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [
            START,
            _front(EDITOR),
            TOGGLE,
            TOGGLE,
            _advance(self.FETCH_TIMEOUT_SECONDS + 1),
            TOGGLE,
            _deliver(None, index=1),
            TOGGLE,
            TOGGLE,
            _deliver(FILE_TREE, index=2),
        ]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 5), "fetches") == 2
        assert _count(_snap(result, 5), "undelivered") == 2
        assert _count(_snap(result, 6), "undelivered") == 1
        assert _count(_snap(result, 6), "js_calls") == 0
        assert LOADING in _shown(result, 6, 2)
        assert _count(_snap(result, 8), "fetches") == 2
        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]
        assert _count(_snap(result, 8), "undelivered") == 1
        assert _count(_snap(result, 9), "undelivered") == 0
        assert SAVE_ROW in _shown(result, 9, 2)
        assert _stored(tmp_path) == _record(age=-(self.FETCH_TIMEOUT_SECONDS + 1))

    def test_the_answer_of_the_newer_read_is_not_undone_by_a_later_answer_of_the_abandoned_one(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [
            START,
            _front(EDITOR),
            TOGGLE,
            TOGGLE,
            _advance(self.FETCH_TIMEOUT_SECONDS + 1),
            TOGGLE,
            _deliver(EDITED_TREE, index=2),
            _deliver(None, index=1),
        ]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert REDO_ROW in _shown(result, 6, 2)
        assert _count(_snap(result, 7), "js_calls") == _count(_snap(result, 6), "js_calls") == 1
        assert _shown(result, 7, 2) == _shown(result, 6, 2)
        assert _stored(tmp_path)["groups"] == EDITED_GROUPS


class TestAppMenuRefresh:
    @pytest.mark.parametrize(
        ("age", "refreshed"),
        [
            (0, False),
            (REFRESH_SECONDS - 1, False),
            (REFRESH_SECONDS, True),
            (REFRESH_SECONDS + 1, True),
            (-1, True),
        ],
        ids=["fresh", "one second early", "at the interval", "past it", "clock went back"],
    )
    def test_a_cached_app_is_read_again_in_the_background_only_when_due(
        self, run_lua: RunLua, tmp_path: Path, age: int, *, refreshed: bool
    ) -> None:
        _seed_record(tmp_path, _record(age=age))

        result = _drive(run_lua, tmp_path, [START, _front(EDITOR), TOGGLE], config=_render_rift())

        assert SAVE_ROW in _page_at(result, 2)
        assert LOADING not in _page_at(result, 2)
        assert result["fetch_log"] == ([EDITOR_ID] if refreshed else [])

    def test_a_refresh_that_finds_the_same_menus_leaves_the_page_and_stamps_the_record(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(age=REFRESH_SECONDS))
        steps = [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 3), "js_calls") == 0
        assert _pages(result) == [_page_at(result, 2)]
        assert _stored(tmp_path) == _record(age=0)

    def test_a_refresh_that_finds_other_menus_updates_the_open_page_and_the_record(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(age=REFRESH_SECONDS))
        steps = [START, _front(EDITOR), TOGGLE, _deliver(EDITED_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert REDO_ROW not in _shown(result, 2, 2)
        assert REDO_ROW in _shown(result, 3, 2)
        assert SAVE_ROW in _shown(result, 3, 2)
        assert _count(_snap(result, 3), "created_views") == 1
        assert _count(_snap(result, 3), "html_calls") == 1
        assert [tab for tab, _ in _updates(result, 3)] == [2]
        assert _stored(tmp_path)["groups"] == EDITED_GROUPS
        assert _stored(tmp_path)["fetched_at"] == CLOCK

    def test_the_interval_is_counted_on_the_fake_clock_from_the_stamp_of_the_last_fetch(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [
            START,
            _front(EDITOR),
            TOGGLE,
            _deliver(FILE_TREE),
            TOGGLE,
            _advance(REFRESH_SECONDS - 1),
            TOGGLE,
            TOGGLE,
            _advance(1),
            TOGGLE,
            _deliver(FILE_TREE),
            TOGGLE,
            TOGGLE,
        ]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 6), "fetches") == 1
        assert _count(_snap(result, 9), "fetches") == 2
        assert _stored(tmp_path)["fetched_at"] == CLOCK + REFRESH_SECONDS
        assert _count(_snap(result, 12), "fetches") == 2


class TestRiftPartCache:
    FIRST = _keys('"super + J" = { move_focus = "left" }')
    SAME_SIZE = _keys('"super + K" = { move_focus = "left" }')
    LONGER = _keys('"super + K" = { move_focus = "left" }', '"super + L" = "balance"')

    def test_the_config_is_parsed_again_only_when_its_modification_time_or_size_changes(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [
            START,
            TOGGLE,
            TOGGLE,
            TOGGLE,
            TOGGLE,
            _write(self.SAME_SIZE),
            TOGGLE,
            TOGGLE,
            _op("mtime", value=2),
            TOGGLE,
            TOGGLE,
            _write(self.LONGER),
            TOGGLE,
        ]

        result = _drive(run_lua, tmp_path, steps, config=self.FIRST)

        built = [_count(_snap(result, index), "build_calls") for index in range(len(steps))]
        assert built[1] == built[0] + 1
        assert built[3] == built[1]
        assert "Super + J" in _page_at(result, 3)
        assert built[6] == built[3]
        assert "Super + J" in _page_at(result, 6)
        assert "Super + K" not in _page_at(result, 6)
        assert built[9] == built[6] + 1
        assert "Super + K" in _page_at(result, 9)
        assert built[12] == built[9] + 1
        assert "Super + L" in _page_at(result, 12)

    @pytest.mark.parametrize("mode", ["nil", "raise"])
    def test_the_rift_part_is_not_cached_when_the_attributes_fail(
        self, run_lua: RunLua, tmp_path: Path, mode: str
    ) -> None:
        steps = [
            START,
            _op("attributes", mode=mode),
            TOGGLE,
            TOGGLE,
            _write(self.SAME_SIZE),
            TOGGLE,
        ]

        result = _drive(run_lua, tmp_path, steps, config=self.FIRST)

        assert (
            _count(_snap(result, 2), "build_calls") == _count(_snap(result, 0), "build_calls") + 1
        )
        assert "Super + J" in _page_at(result, 2)
        assert (
            _count(_snap(result, 5), "build_calls") == _count(_snap(result, 2), "build_calls") + 1
        )
        assert "Super + K" in _page_at(result, 5)
        assert "Super + J" not in _page_at(result, 5)

    def test_a_config_that_appears_after_an_error_is_shown_on_the_next_show(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, TOGGLE, TOGGLE, _write(self.FIRST), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=None)

        assert "Cannot read the Rift config" in _page_at(result, 1)
        assert "Cannot read the Rift config" not in _page_at(result, 4)
        assert "Super + J" in _page_at(result, 4)

    def test_the_rift_part_is_the_same_for_every_app_and_is_not_rebuilt_per_app(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, TOGGLE, _front(BROWSER), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=self.FIRST)

        assert _count(_snap(result, 5), "build_calls") == _count(_snap(result, 2), "build_calls")
        assert "Super + J" in _page_at(result, 5)


MAIL_ID: Final = "com.example.Mail"
HAMMERSPOON_ID: Final = "org.hammerspoon.Hammerspoon"
MAIL: Final[Doc] = {
    "bundle_id": MAIL_ID,
    "name": "Mail",
    "path": "/Applications/Mail.app",
    "info": {"CFBundleShortVersionString": "3", "CFBundleVersion": "3"},
}
NEWER_EDITOR_INFO: Final[Doc] = {"CFBundleShortVersionString": "2.0", "CFBundleVersion": "200"}
WARM_DELAY_SECONDS: Final = 1.5
FIRE: Final[Doc] = {"op": "fire_timers"}
NOT_ACTIVATED: Final = ("launching", "launched", "terminated", "hidden", "unhidden", "deactivated")


def _activate(app: Doc | None, event: str | None = None, *, front: bool = True) -> Doc:
    return {"op": "activate", "app": app, "event": event, "front": front}


def _timers_raise(*, on: bool) -> Doc:
    return {"op": "timers_raise", "on": on}


def _fetched(result: Doc) -> list[str]:
    return [_text(bundle_id) for bundle_id in _items(result["fetch_log"])]


def _warm_failure(message: str) -> str:
    return f"keys_help: cannot warm the menu cache: {message}"


def _schedule_failure(message: str) -> str:
    return f"keys_help: cannot schedule the menu warm-up: {message}"


class TestWarmUpSchedule:
    def test_start_starts_the_watcher_and_leaves_one_warm_up_that_reads_without_a_view(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        started = _snap(result, 1)
        assert _count(started, "watchers_created") == 1
        assert _count(started, "running_watchers") == 1
        assert _count(started, "watcher_starts") == 1
        assert _count(started, "timers_created") == 1
        assert _count(started, "pending_timers") == 1
        assert _count(started, "fetches") == 0
        fired = _snap(result, 2)
        assert _count(fired, "pending_timers") == 0
        assert _count(fired, "fetches") == 1
        assert _count(fired, "undelivered") == 1
        assert _count(fired, "created_views") == 0
        assert _count(fired, "html_calls") == 0
        assert result["timer_delays"] == [WARM_DELAY_SECONDS]
        assert result["fetch_log"] == [EDITOR_ID]
        assert _printed(result) == []

    def test_start_without_a_frontmost_app_starts_the_watcher_and_schedules_nothing(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [START, FIRE], config=_render_rift())

        assert _count(_snap(result, 0), "running_watchers") == 1
        assert _count(_snap(result, 1), "timers_created") == 0
        assert _count(_snap(result, 1), "fetches") == 0
        assert _printed(result) == []

    def test_an_activation_waits_the_delay_and_then_reads_that_app(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _activate(EDITOR), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 1), "pending_timers") == 1
        assert _count(_snap(result, 1), "fetches") == 0
        assert result["timer_delays"] == [WARM_DELAY_SECONDS]
        assert result["fetch_log"] == [EDITOR_ID]
        assert _count(_snap(result, 2), "created_views") == 0

    def test_a_run_of_activations_reads_only_the_app_it_stops_on(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _activate(EDITOR), _activate(BROWSER), _activate(MAIL), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        queued = _snap(result, 3)
        assert _count(queued, "timers_created") == 3
        assert _count(queued, "stopped_timers") == 2
        assert _count(queued, "pending_timers") == 1
        assert _count(queued, "fetches") == 0
        assert result["fetch_log"] == [MAIL_ID]

    def test_the_warm_up_of_the_frontmost_app_at_start_is_replaced_by_the_next_activation(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, _activate(BROWSER), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 2), "stopped_timers") == 1
        assert result["fetch_log"] == [BROWSER_ID]

    def test_activating_the_same_app_again_restarts_the_wait_and_reads_it_once(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _activate(EDITOR), _activate(EDITOR), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 2), "stopped_timers") == 1
        assert _count(_snap(result, 2), "pending_timers") == 1
        assert result["fetch_log"] == [EDITOR_ID]

    def test_a_warm_up_that_already_ran_is_not_stopped_by_the_next_activation(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _activate(EDITOR), FIRE, _activate(BROWSER), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 3), "stopped_timers") == 0
        assert result["fetch_log"] == [EDITOR_ID, BROWSER_ID]

    @pytest.mark.parametrize("event", NOT_ACTIVATED)
    def test_an_event_other_than_activated_schedules_nothing(
        self, run_lua: RunLua, tmp_path: Path, event: str
    ) -> None:
        steps = [START, _activate(EDITOR, event, front=False), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 2), "timers_created") == 0
        assert result["fetch_log"] == []
        assert _printed(result) == []

    @pytest.mark.parametrize("event", NOT_ACTIVATED)
    def test_an_event_other_than_activated_leaves_the_pending_warm_up_alone(
        self, run_lua: RunLua, tmp_path: Path, event: str
    ) -> None:
        steps = [START, _activate(EDITOR), _activate(BROWSER, event, front=False), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 2), "stopped_timers") == 0
        assert _count(_snap(result, 2), "pending_timers") == 1
        assert result["fetch_log"] == [EDITOR_ID]

    @pytest.mark.parametrize(
        "app",
        [
            pytest.param(_app(bundle_id=None), id="no bundle id"),
            pytest.param(_app(bundle_id=HAMMERSPOON_ID, name="Hammerspoon"), id="Hammerspoon"),
        ],
    )
    @pytest.mark.parametrize("route", ["activation", "start"])
    def test_an_app_without_a_bundle_id_and_hammerspoon_itself_are_not_read(
        self, run_lua: RunLua, tmp_path: Path, app: Doc, route: str
    ) -> None:
        steps = [START, _activate(app), FIRE]
        if route == "start":
            steps = [_front(app), START, FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, len(steps) - 1), "pending_timers") == 0
        assert _count(_snap(result, len(steps) - 1), "timers_created") == 1
        assert result["fetch_log"] == []
        assert _count(_snap(result, len(steps) - 1), "created_views") == 0
        assert _printed(result) == []
        assert not (tmp_path / KEYS_DIR).exists()

    def test_a_skipped_app_does_not_stop_the_next_app_from_being_read(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        hammerspoon = _app(bundle_id=HAMMERSPOON_ID, name="Hammerspoon")
        steps = [START, _activate(hammerspoon), FIRE, _activate(_app(bundle_id=None)), FIRE]
        steps += [_activate(EDITOR), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]
        assert _printed(result) == []

    def test_an_app_without_a_path_is_read_once_and_then_found_in_the_cache(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        pathless = _app(path=None)
        steps = [START, _activate(pathless), FIRE, _deliver(FILE_TREE), _activate(pathless), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]
        assert _printed(result) == []


class TestWarmUpUsesTheCache:
    def test_a_fresh_record_in_memory_causes_no_read(self, run_lua: RunLua, tmp_path: Path) -> None:
        steps = [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE), TOGGLE]
        steps += [_activate(EDITOR), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 5), "pending_timers") == 1
        assert _count(_snap(result, 6), "pending_timers") == 0
        assert result["fetch_log"] == [EDITOR_ID]

    def test_a_fresh_record_on_disk_after_a_reload_causes_no_read(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, _deliver(FILE_TREE), RELOAD, FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _stored(tmp_path) == _record()
        reloaded = _snap(result, 4)
        assert _count(reloaded, "watchers_created") == 2
        assert _count(reloaded, "running_watchers") == 1
        assert _count(reloaded, "pending_timers") == 1
        assert _count(_snap(result, 5), "pending_timers") == 0
        assert result["fetch_log"] == [EDITOR_ID]
        assert _printed(result) == []

    @pytest.mark.parametrize(
        ("age", "read"),
        [
            (0, False),
            (REFRESH_SECONDS - 1, False),
            (REFRESH_SECONDS, True),
            (REFRESH_SECONDS + 1, True),
            (-1, True),
        ],
        ids=["fresh", "one second early", "at the interval", "past it", "clock went back"],
    )
    def test_a_record_on_disk_is_read_again_only_when_due(
        self, run_lua: RunLua, tmp_path: Path, age: int, *, read: bool
    ) -> None:
        _seed_record(tmp_path, _record(age=age))

        result = _drive(run_lua, tmp_path, [_front(EDITOR), START, FIRE], config=_render_rift())

        assert result["fetch_log"] == ([EDITOR_ID] if read else [])
        assert _count(_snap(result, 2), "created_views") == 0

    @pytest.mark.parametrize(
        ("waited", "read"),
        [(REFRESH_SECONDS - 1, False), (REFRESH_SECONDS, True)],
        ids=["one second early", "at the interval"],
    )
    def test_a_record_in_memory_is_read_again_only_when_due(
        self, run_lua: RunLua, tmp_path: Path, waited: int, *, read: bool
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, _deliver(FILE_TREE), _advance(waited)]
        steps += [_activate(EDITOR), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == ([EDITOR_ID, EDITOR_ID] if read else [EDITOR_ID])

    def test_a_record_of_another_version_on_disk_is_read_again(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(version="0.9 (90)"))

        result = _drive(run_lua, tmp_path, [_front(EDITOR), START, FIRE], config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]

    def test_an_app_that_changed_version_in_memory_is_read_again_and_stored_with_it(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        upgraded = _app(info=NEWER_EDITOR_INFO)
        steps = [_front(EDITOR), START, FIRE, _deliver(FILE_TREE), _activate(upgraded), FIRE]
        steps += [_deliver(EDITED_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]
        assert _stored(tmp_path)["version"] == "2.0 (200)"
        assert _stored(tmp_path)["groups"] == EDITED_GROUPS

    def test_a_record_of_another_app_does_not_count_for_this_one(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(bundle_id=BROWSER_ID, version="7"))

        result = _drive(run_lua, tmp_path, [_front(EDITOR), START, FIRE], config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]


class TestWarmUpMeetsTheOverlay:
    def test_a_show_after_a_finished_warm_up_has_the_groups_at_once_and_reads_nothing_more(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, _deliver(FILE_TREE), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        shown = _page_at(result, 4)
        assert SAVE_ROW in shown
        assert LOADING not in shown
        assert _count(_snap(result, 4), "created_views") == 1
        assert _pages(result) == [shown]
        assert result["fetch_log"] == [EDITOR_ID]
        assert _count(_snap(result, 4), "undelivered") == 0
        assert _stored(tmp_path) == _record()

    def test_a_show_during_the_warm_up_starts_no_second_read_and_the_answer_fills_the_view(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, TOGGLE, _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        loading = _shown(result, 3, 2)
        assert LOADING in loading
        assert _count(_snap(result, 3), "fetches") == 1
        filled = _shown(result, 4, 2)
        assert SAVE_ROW in filled
        assert LOADING not in filled
        assert _count(_snap(result, 4), "created_views") == 1
        assert _pages(result) == [_page_at(result, 3)]
        assert _updates(result) == [(2, filled)]
        assert result["fetch_log"] == [EDITOR_ID]

    def test_a_show_while_a_due_record_is_being_refreshed_shows_the_cached_menus_then_the_changes(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(age=REFRESH_SECONDS))
        steps = [_front(EDITOR), START, FIRE, TOGGLE, _deliver(EDITED_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert SAVE_ROW in _shown(result, 3, 2)
        assert REDO_ROW not in _shown(result, 3, 2)
        assert LOADING not in _shown(result, 3, 2)
        assert _count(_snap(result, 3), "fetches") == 1
        assert REDO_ROW in _shown(result, 4, 2)
        assert _count(_snap(result, 4), "created_views") == 1
        assert result["fetch_log"] == [EDITOR_ID]

    def test_the_answer_for_another_app_leaves_the_page_of_the_shown_app_unchanged(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path)
        steps = [_front(EDITOR), START, TOGGLE, _activate(BROWSER), FIRE, _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        shown = _page_at(result, 2)
        assert "<h1>Editor</h1>" in shown
        assert SAVE_ROW in shown
        assert result["fetch_log"] == [BROWSER_ID]
        assert _count(_snap(result, 5), "undelivered") == 0
        assert _count(_snap(result, 5), "js_calls") == 0
        assert _page_at(result, 5) == shown
        assert _pages(result) == [shown]
        assert _stored(tmp_path, BROWSER_ID)["app"] == "Browser"

    def test_a_missing_answer_shows_the_failure_when_the_view_is_loading_that_app(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, TOGGLE, _deliver(None), TOGGLE, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert LOADING in _shown(result, 3, 2)
        failed = _shown(result, 4, 2)
        assert "Cannot read the menus: the app did not answer" in failed
        assert LOADING not in failed
        assert _count(_snap(result, 4), "created_views") == 1
        assert [tab for tab, _ in _updates(result, 4)] == [2]
        assert LOADING in _shown(result, 6, 2)
        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]

    def test_a_missing_answer_shows_nothing_when_no_view_is_open(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, _deliver(None), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 3), "created_views") == 0
        assert _count(_snap(result, 3), "html_calls") == 0
        assert _count(_snap(result, 3), "js_calls") == 0
        assert LOADING in _shown(result, 4, 2)
        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]
        assert _printed(result) == []

    def test_a_missing_answer_after_the_view_was_closed_shows_nothing(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, TOGGLE, TOGGLE, _deliver(None)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 5), "js_calls") == 0
        assert _pages(result) == [_page_at(result, 3)]

    def test_a_missing_answer_for_another_app_leaves_the_shown_page_alone(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(bundle_id=BROWSER_ID, version="7"))
        steps = [_front(BROWSER), START, TOGGLE, _activate(EDITOR), FIRE, _deliver(None)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["fetch_log"] == [EDITOR_ID]
        assert _count(_snap(result, 5), "undelivered") == 0
        assert _count(_snap(result, 5), "js_calls") == 0
        assert "Cannot read" not in _shown(result, 5, 2)
        assert "<h1>Browser</h1>" in _shown(result, 5, 2)

    def test_a_missing_answer_to_a_refresh_keeps_the_cached_menus_on_the_page(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(age=REFRESH_SECONDS))
        steps = [_front(EDITOR), START, FIRE, TOGGLE, _deliver(None)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 4), "js_calls") == 0
        assert SAVE_ROW in _shown(result, 4, 2)
        assert "Cannot read" not in _shown(result, 4, 2)
        assert result["fetch_log"] == [EDITOR_ID]


class TestWarmUpFailures:
    def test_a_get_menu_items_that_raises_is_not_raised_and_the_next_warm_up_reads_again(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        broken = _app(fetch_error="Accessibility is off")
        steps = [START, _activate(broken), FIRE, _activate(broken), FIRE, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 2), "created_views") == 0
        assert _count(_snap(result, 4), "created_views") == 0
        assert _fetched(result) == [EDITOR_ID] * 3
        assert "Cannot read the menus: Accessibility is off" in _shown(result, 5, 2)
        assert not _cache_file(tmp_path).exists()

    @pytest.mark.parametrize("route", ["activation", "start"])
    def test_a_handle_whose_bundle_id_raises_is_printed_when_the_timer_fires_and_not_raised(
        self, run_lua: RunLua, tmp_path: Path, route: str
    ) -> None:
        gone = _app(bundle_id_error="the process is gone")
        steps = [START, _activate(gone)] if route == "activation" else [_front(gone), START]

        before = _drive(run_lua, tmp_path, steps, config=_render_rift())
        after = _drive(run_lua, tmp_path, [*steps, FIRE], config=_render_rift())

        assert _printed(before) == []
        assert _count(_snap(before, len(steps) - 1), "pending_timers") == 1
        assert _printed(after) == [_warm_failure("the process is gone")]
        assert after["fetch_log"] == []

    def test_the_next_warm_up_after_a_failed_one_reads_normally(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        gone = _app(bundle_id_error="the process is gone")
        steps = [START, _activate(gone), FIRE, _activate(EDITOR), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _printed(result) == [_warm_failure("the process is gone")]
        assert result["fetch_log"] == [EDITOR_ID]

    def test_a_timer_that_cannot_be_created_is_printed_on_activation_and_not_raised(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _timers_raise(on=True), _activate(BROWSER), _timers_raise(on=False)]
        steps += [_activate(EDITOR), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _printed(result) == [_schedule_failure("no timers")]
        assert _count(_snap(result, 2), "pending_timers") == 0
        assert result["fetch_log"] == [EDITOR_ID]

    def test_a_timer_that_cannot_be_created_at_start_leaves_the_help_working(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), _timers_raise(on=True), START, TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _printed(result) == [_schedule_failure("no timers")]
        assert _count(_snap(result, 2), "running_watchers") == 1
        assert _state(_snap(result, 2), "toggle") == {"enabled": True, "deleted": False}
        assert _count(_snap(result, 3), "live_views") == 1
        assert result["fetch_log"] == [EDITOR_ID]


class TestWarmUpStop:
    def test_stop_stops_the_watcher_and_the_pending_warm_up(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, STOP, FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        stopped = _snap(result, 2)
        assert _count(stopped, "running_watchers") == 0
        assert _count(stopped, "watcher_stops") == 1
        assert _count(stopped, "stopped_timers") == 1
        assert _count(stopped, "pending_timers") == 0
        assert _count(_snap(result, 3), "fetches") == 0
        assert result["fetch_log"] == []

    def test_an_activation_after_stop_schedules_nothing(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, STOP, _activate(EDITOR), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 3), "timers_created") == 0
        assert result["fetch_log"] == []
        assert _printed(result) == []

    def test_stop_twice_stops_the_watcher_once(self, run_lua: RunLua, tmp_path: Path) -> None:
        result = _drive(run_lua, tmp_path, [START, STOP, STOP], config=_render_rift())

        assert _count(_snap(result, 2), "watcher_stops") == 1
        assert _count(_snap(result, 2), "running_watchers") == 0

    def test_stop_without_a_start_leaves_no_watcher_and_no_timer(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(run_lua, tmp_path, [STOP], config=_render_rift())

        assert _count(_snap(result, 0), "watchers_created") == 0
        assert _count(_snap(result, 0), "timers_created") == 0

    def test_a_restart_after_stop_starts_a_new_watcher_that_schedules_warm_ups(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, STOP, START, _activate(BROWSER), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        restarted = _snap(result, 3)
        assert _count(restarted, "watchers_created") == 2
        assert _count(restarted, "running_watchers") == 1
        assert _count(restarted, "pending_timers") == 1
        assert _count(_snap(result, 4), "stopped_timers") == 2
        assert result["fetch_log"] == [BROWSER_ID]

    def test_a_read_that_was_already_in_flight_at_stop_does_not_open_a_view_when_it_answers(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, STOP, _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert result["views"] == []
        assert _count(_snap(result, 4), "html_calls") == 0
        assert _printed(result) == []


class TestWarmUpFetchTimeout:
    FETCH_TIMEOUT_SECONDS: Final = 30

    @pytest.mark.parametrize(
        ("waited", "restarted"),
        [
            (FETCH_TIMEOUT_SECONDS - 1, False),
            (FETCH_TIMEOUT_SECONDS, True),
            (FETCH_TIMEOUT_SECONDS + 1, True),
        ],
        ids=["one second early", "at the timeout", "past it"],
    )
    def test_a_warm_up_read_that_never_answers_blocks_a_new_warm_up_only_until_the_timeout(
        self, run_lua: RunLua, tmp_path: Path, waited: int, *, restarted: bool
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, _advance(waited), _activate(EDITOR), FIRE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _count(_snap(result, 2), "fetches") == 1
        assert _count(_snap(result, 5), "pending_timers") == 0
        assert _count(_snap(result, 5), "fetches") == (2 if restarted else 1)
        assert result["fetch_log"] == ([EDITOR_ID, EDITOR_ID] if restarted else [EDITOR_ID])

    @pytest.mark.parametrize(
        ("waited", "restarted"),
        [(FETCH_TIMEOUT_SECONDS - 1, False), (FETCH_TIMEOUT_SECONDS, True)],
        ids=["one second early", "at the timeout"],
    )
    def test_a_show_is_blocked_by_a_warm_up_read_that_never_answers_only_until_the_timeout(
        self, run_lua: RunLua, tmp_path: Path, waited: int, *, restarted: bool
    ) -> None:
        steps = [_front(EDITOR), START, FIRE, _advance(waited), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert LOADING in _page_at(result, 4)
        assert _count(_snap(result, 4), "fetches") == (2 if restarted else 1)


KITTY_ID: Final = "net.kovidgoyal.kitty"
RIFT_TIMEOUT_SECONDS: Final = 0.5
KITTY: Final[Doc] = {
    "bundle_id": KITTY_ID,
    "name": "kitty",
    "path": "/Applications/kitty.app",
    "info": {"CFBundleShortVersionString": "0.4", "CFBundleVersion": "0.4"},
    "pid": 104,
}
GHOST: Final[Doc] = {"name": "Ghost", "pid": 105}
FIRE_RIFT: Final[Doc] = {"op": "fire_timers", "delay": RIFT_TIMEOUT_SECONDS}
FIRE_WARM: Final[Doc] = {"op": "fire_timers", "delay": WARM_DELAY_SECONDS}
SCRIPT_FAILURE: Final = "keys_help: cannot update the overlay: the view is gone"
TAB_BUTTON: Final = re.compile(
    r'<button id="tab-(\d+)" class="tab( on)?" onclick="clickTab\(\1\)">'
    r'(?:<span class="num">\d+</span>)?(.*?)</button>'
)
NAV_KEYS: Final = sorted(
    [("", "left"), ("", "right"), ("", "tab"), ("shift", "tab")]
    + [("", str(n)) for n in range(1, 10)]
    + [("", "up"), ("", "down"), ("", "pageup"), ("", "pagedown")]
)


def _running_app(app: Doc, pid: int) -> Doc:
    return {**app, "pid": pid}


PID_EDITOR: Final = _running_app(EDITOR, 101)
PID_BROWSER: Final = _running_app(BROWSER, 102)
PID_MAIL: Final = _running_app(MAIL, 103)


def _win(app: Doc, title: str = "Window", *, floating: bool = False, focused: bool = False) -> Doc:
    win: Doc = {
        "app_name": app.get("name"),
        "bundle_id": app.get("bundle_id"),
        "title": title,
        "is_floating": floating,
        "is_focused": focused,
    }
    if "pid" in app:
        win["id"] = {"pid": app["pid"], "idx": 0}
    return win


def _workspace(
    *windows: Doc, display: str = OTHER_UUID, active: bool = True, focused: bool = False
) -> Doc:
    listed: list[JsonValue] = [*windows]
    return {"is_active": active, "is_focused": focused, "display_uuid": display, "windows": listed}


def _answer(
    *workspaces: Doc, code: int = 0, out: str | None = None, index: int | None = None
) -> Doc:
    listed: list[JsonValue] = [*workspaces]
    text = out if out is not None else json.dumps(listed)
    return {"op": "rift_answer", "code": code, "out": text, "index": index}


def _running(*apps: Doc) -> Doc:
    listed: list[JsonValue] = [*apps]
    return {"op": "running", "apps": listed}


def _press(key: str, *mods: str, repeating: bool = False) -> Doc:
    listed: list[JsonValue] = [*mods]
    return {"op": "press", "key": key, "mods": listed, "repeating": repeating}


def _click(body: JsonValue) -> Doc:
    return {"op": "post_message", "body": body}


def _tabs(page: str) -> list[tuple[str, bool]]:
    return [(found[3], found[2] is not None) for found in TAB_BUTTON.finditer(page)]


def _labels(page: str) -> list[str]:
    return [label for label, _ in _tabs(page)]


def _selected_label(page: str) -> str:
    (label,) = (label for label, selected in _tabs(page) if selected)
    return label


def _tasks(result: Doc) -> list[Doc]:
    return [_doc(task) for task in _items(result["tasks"])]


def _lookups(result: Doc, name: str) -> list[JsonValue]:
    return _items(_doc(result["lookups"])[name])


def _nav_keys(result: Doc) -> list[tuple[str, str]]:
    keys = [
        (",".join(sorted(_text(mod) for mod in _items(hotkey["mods"]))), _text(hotkey["key"]))
        for hotkey in (_doc(item) for item in _items(result["hotkeys"]))
        if hotkey["key"] not in {"/", "escape"}
    ]
    return sorted(keys)


class TestRiftQuery:
    def test_the_show_waits_for_rift_then_opens_with_the_tabs_of_its_workspace(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        workspace = _workspace(_win(PID_EDITOR), _win(PID_BROWSER))
        steps = [START, _front(PID_EDITOR), _running(PID_EDITOR, PID_BROWSER), TOGGLE]
        steps += [_answer(workspace)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        waiting = _snap(result, 3)
        assert waiting["live_views"] == 0
        assert _count(waiting, "tasks_created") == 1
        assert _count(waiting, "task_starts") == 1
        assert _count(waiting, "pending_timers") == 1
        assert _state(waiting, "escape")["enabled"] is False
        (task,) = _tasks(result)
        assert task["path"] == str(tmp_path / ".local/bin/rift-cli")
        assert task["args"] == ["query", "workspaces"]
        assert result["timer_delays"] == [RIFT_TIMEOUT_SECONDS]
        opened = _snap(result, 4)
        assert opened["live_views"] == 1
        assert _count(opened, "html_calls") == 1
        assert _count(opened, "pending_timers") == 0
        assert _count(opened, "stopped_timers") == 1
        assert _count(opened, "task_terminations") == 0
        assert _state(opened, "escape")["enabled"] is True
        assert _tabs(_page_at(result, 4)) == [
            ("Rift", False),
            ("Editor", True),
            ("Browser", False),
        ]

    def test_without_hs_task_the_show_opens_at_once_with_the_front_app_only(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _drive(
            run_lua, tmp_path, [START, _front(PID_EDITOR), TOGGLE], config=_render_rift()
        )

        assert _snap(result, 2)["live_views"] == 1
        assert _labels(_page_at(result, 2)) == ["Rift", "Editor"]
        assert _count(_snap(result, 2), "timers_created") == 0

    def test_the_front_app_is_the_one_focused_when_the_key_was_pressed(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        workspace = _workspace(_win(PID_EDITOR), _win(PID_BROWSER), _win(PID_MAIL))
        steps = [START, _front(PID_EDITOR), _running(PID_EDITOR, PID_BROWSER, PID_MAIL), TOGGLE]
        steps += [_front(PID_MAIL), _answer(workspace)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        assert _selected_label(_page_at(result, 5)) == "Editor"
        assert _items(result["fetch_log"])[0] == EDITOR_ID

    def test_a_rift_that_does_not_answer_in_half_a_second_opens_with_the_front_app_only(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(PID_EDITOR), TOGGLE, FIRE_RIFT]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        assert _snap(result, 2)["live_views"] == 0
        timed_out = _snap(result, 3)
        assert timed_out["live_views"] == 1
        assert _labels(_page_at(result, 3)) == ["Rift", "Editor"]
        assert _count(timed_out, "task_terminations") == 1
        (task,) = _tasks(result)
        assert task["terminated"] == 1
        assert result["timer_delays"] == [RIFT_TIMEOUT_SECONDS]

    @pytest.mark.parametrize(
        ("code", "out"),
        [
            (1, json.dumps([_workspace(_win(PID_EDITOR), _win(PID_BROWSER))])),
            (127, ""),
            (0, "not json"),
            (0, "{"),
            (0, ""),
            (0, "null"),
            (0, "[]"),
            (0, "5"),
            (0, '"text"'),
        ],
        ids=[
            "non-zero exit",
            "not found",
            "bad JSON",
            "truncated JSON",
            "no output",
            "null",
            "no workspaces",
            "a number",
            "a string",
        ],
    )
    def test_an_exit_code_or_an_answer_that_is_no_workspace_list_falls_back_to_the_front_app(
        self, run_lua: RunLua, tmp_path: Path, code: int, out: str
    ) -> None:
        steps = [START, _front(PID_EDITOR), TOGGLE, _answer(code=code, out=out)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        answered = _snap(result, 3)
        assert answered["live_views"] == 1
        assert _labels(_page_at(result, 3)) == ["Rift", "Editor"]
        assert _count(answered, "stopped_timers") == 1
        assert _count(answered, "task_terminations") == 0
        assert _printed(result) == []

    def test_a_late_answer_after_the_timeout_is_ignored(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        late = _workspace(_win(PID_EDITOR), _win(PID_BROWSER))
        steps = [START, _front(PID_EDITOR), TOGGLE, FIRE_RIFT, _answer(late)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        after = _snap(result, 4)
        assert _count(after, "created_views") == 1
        assert _count(after, "html_calls") == 1
        assert _count(after, "js_calls") == 0
        assert after["live_views"] == 1
        assert _labels(_page_at(result, 4)) == ["Rift", "Editor"]

    def test_the_second_toggle_while_waiting_cancels_the_show_and_a_late_answer_is_ignored(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        workspace = _workspace(_win(PID_EDITOR))
        steps = [START, _front(PID_EDITOR), TOGGLE, TOGGLE, _answer(workspace), FIRE_RIFT]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        cancelled = _snap(result, 3)
        assert _count(cancelled, "created_views") == 0
        assert _count(cancelled, "task_terminations") == 1
        assert _count(cancelled, "stopped_timers") == 1
        assert _count(cancelled, "pending_timers") == 0
        assert _count(_snap(result, 5), "created_views") == 0
        assert _state(_snap(result, 5), "escape")["enabled"] is False

    def test_a_toggle_after_a_cancel_asks_rift_again(self, run_lua: RunLua, tmp_path: Path) -> None:
        workspace = _workspace(_win(PID_EDITOR), _win(PID_BROWSER))
        steps = [START, _front(PID_EDITOR), TOGGLE, TOGGLE, TOGGLE, _answer(workspace, index=2)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        assert _count(_snap(result, 4), "tasks_created") == 2
        assert _count(_snap(result, 4), "created_views") == 0
        assert _count(_snap(result, 5), "created_views") == 1
        assert _labels(_page_at(result, 5)) == ["Rift", "Editor", "Browser"]

    def test_the_answer_of_a_cancelled_show_does_not_open_the_one_waiting_now(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        stale = _workspace(_win(PID_EDITOR), _win(PID_MAIL))
        fresh = _workspace(_win(PID_EDITOR), _win(PID_BROWSER))
        steps = [START, _front(PID_EDITOR), TOGGLE, TOGGLE, TOGGLE]
        steps += [_answer(stale, index=1), _answer(fresh, index=2)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        assert _count(_snap(result, 5), "created_views") == 0
        assert _count(_snap(result, 5), "pending_timers") == 1
        assert _labels(_page_at(result, 6)) == ["Rift", "Editor", "Browser"]

    def test_stop_while_waiting_cancels_the_show_and_a_late_answer_is_ignored(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        workspace = _workspace(_win(PID_EDITOR))
        steps = [START, _front(PID_EDITOR), TOGGLE, STOP, _answer(workspace), FIRE_RIFT]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        stopped = _snap(result, 3)
        assert _count(stopped, "task_terminations") == 1
        assert _count(stopped, "pending_timers") == 0
        assert _count(_snap(result, 5), "created_views") == 0
        assert result["views"] == []

    @pytest.mark.parametrize("mode", ["false", "raise"])
    def test_a_rift_cli_that_does_not_start_opens_at_once_with_the_front_app_only(
        self, run_lua: RunLua, tmp_path: Path, mode: str
    ) -> None:
        steps = [START, _front(PID_EDITOR), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task=mode)

        opened = _snap(result, 2)
        assert opened["live_views"] == 1
        assert _labels(_page_at(result, 2)) == ["Rift", "Editor"]
        assert _count(opened, "task_starts") == 1
        assert _count(opened, "task_terminations") == 0
        assert _count(opened, "timers_created") == 0
        assert _printed(result) == []

    def test_a_timer_that_cannot_be_created_opens_at_once_and_ends_the_rift_task(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(PID_EDITOR), _timers_raise(on=True), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        opened = _snap(result, 3)
        assert opened["live_views"] == 1
        assert _labels(_page_at(result, 3)) == ["Rift", "Editor"]
        assert _count(opened, "task_terminations") == 1

    @pytest.mark.parametrize(
        ("focused", "uuid_raises", "expected"),
        [
            (True, False, ["Rift", "Mail"]),
            (False, False, ["Rift"]),
            (True, True, ["Rift"]),
        ],
        ids=["window on the other display", "no focused window", "display cannot be read"],
    )
    def test_the_workspace_is_the_active_one_on_the_display_of_the_focused_window(
        self,
        run_lua: RunLua,
        tmp_path: Path,
        expected: list[str],
        *,
        focused: bool,
        uuid_raises: bool,
    ) -> None:
        on_main = _workspace(_win(PID_BROWSER), display=MAIN_UUID)
        on_other = _workspace(_win(PID_MAIL), display=OTHER_UUID)
        steps = [START, TOGGLE, _answer(on_main, on_other)]

        result = _drive(
            run_lua,
            tmp_path,
            steps,
            config=_render_rift(),
            task="ok",
            focused=focused,
            uuid_raises=uuid_raises,
        )

        assert _labels(_page_at(result, 2)) == expected
        assert _printed(result) == []

    def test_the_warm_up_still_reads_the_front_app_before_the_show_and_the_show_reuses_it(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_front(PID_EDITOR), _running(PID_EDITOR), START, FIRE_WARM, TOGGLE]
        steps += [_answer(_workspace(_win(PID_EDITOR))), _deliver(FILE_TREE)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        assert _count(_snap(result, 3), "fetches") == 1
        assert _count(_snap(result, 3), "created_views") == 0
        assert _count(_snap(result, 4), "tasks_created") == 1
        assert _count(_snap(result, 5), "created_views") == 1
        assert LOADING in _shown(result, 5, 2)
        assert SAVE_ROW in _shown(result, 6, 2)
        assert _updates(result) == [(2, _shown(result, 6, 2))]
        assert result["fetch_log"] == [EDITOR_ID]
        assert _stored(tmp_path) == _record()


class TestAppTabs:
    FIXTURE_APPS = (PID_EDITOR, PID_BROWSER, PID_MAIL)

    def _shown_workspace(self) -> Doc:
        return _workspace(
            _win(PID_EDITOR, "one"), _win(PID_BROWSER), _win(PID_MAIL), _win(PID_EDITOR, "two")
        )

    def _open(self, run_lua: RunLua, home: Path, *after: Doc, workspace: Doc | None = None) -> Doc:
        steps = [START, _front(PID_EDITOR), _running(*self.FIXTURE_APPS), TOGGLE]
        steps += [_answer(workspace or self._shown_workspace()), *after]
        return _drive(run_lua, home, steps, config=_render_rift(), task="ok")

    def test_each_uncached_or_due_app_tab_is_read_once_with_the_handle_of_its_window(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(bundle_id=BROWSER_ID, version="7"))
        _seed_record(tmp_path, _record(bundle_id=MAIL_ID, version="3", age=REFRESH_SECONDS))

        result = self._open(run_lua, tmp_path)

        assert _labels(_page_at(result, 4)) == ["Rift", "Editor", "Browser", "Mail"]
        assert result["fetch_log"] == [EDITOR_ID, MAIL_ID]
        assert result["fetch_pids"] == [101, 103]
        assert _lookups(result, "pids") == [102, 103]
        assert _lookups(result, "bundles") == []
        assert LOADING in _shown(result, 4, 2)
        assert SAVE_ROW in _shown(result, 4, 3)
        assert SAVE_ROW in _shown(result, 4, 4)
        assert _scripts(result) == []

    def test_a_fetch_answer_updates_the_panel_of_its_own_tab_only(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(bundle_id=BROWSER_ID, version="7"))
        _seed_record(tmp_path, _record(bundle_id=MAIL_ID, version="3", age=REFRESH_SECONDS))

        result = self._open(run_lua, tmp_path, _deliver(FILE_TREE), _deliver(EDITED_TREE))

        assert [tab for tab, _ in _updates(result, 5)] == [2]
        assert [tab for tab, _ in _updates(result, 6)] == [2, 4]
        assert SAVE_ROW in _shown(result, 5, 2)
        assert LOADING not in _shown(result, 5, 2)
        assert REDO_ROW in _shown(result, 6, 4)
        assert REDO_ROW not in _shown(result, 6, 3)
        assert _count(_snap(result, 6), "created_views") == 1
        assert _count(_snap(result, 6), "html_calls") == 1
        assert result["fetch_log"] == [EDITOR_ID, MAIL_ID]

    def test_an_answer_after_the_overlay_closed_updates_nothing_but_the_cache(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open(run_lua, tmp_path, TOGGLE, _deliver(FILE_TREE, index=1))

        assert _snap(result, 5)["live_views"] == 0
        assert _scripts(result) == []
        assert _stored(tmp_path) == _record()

    def test_a_failed_read_is_shown_only_in_a_tab_that_has_no_groups(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        _seed_record(tmp_path, _record(bundle_id=BROWSER_ID, version="7"))
        _seed_record(tmp_path, _record(bundle_id=MAIL_ID, version="3", age=REFRESH_SECONDS))
        steps_after = [_deliver(None, index=1), _deliver(None, index=2)]

        result = self._open(run_lua, tmp_path, *steps_after)

        assert result["fetch_log"] == [EDITOR_ID, MAIL_ID]
        updates = _updates(result)
        assert [tab for tab, _ in updates] == [2]
        assert "Cannot read the menus: the app did not answer" in updates[0][1]
        assert SAVE_ROW in _shown(result, 6, 4)
        assert "Cannot read" not in _shown(result, 6, 4)

    def test_a_tab_lists_the_windows_of_its_app_with_floating_ones_last_and_marked(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        workspace = _workspace(
            _win(PID_EDITOR, "<b>float</b>", floating=True), _win(PID_EDITOR, "tiled")
        )

        result = self._open(run_lua, tmp_path, workspace=workspace)

        assert (
            '<ul class="windows"><li>tiled</li>'
            '<li class="floating">[F] &lt;b&gt;float&lt;/b&gt;</li></ul>'
        ) in _shown(result, 4, 2)

    def test_an_app_tab_with_no_bundle_id_says_so_and_is_not_read(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        workspace = _workspace(_win(GHOST, "ghost window"))

        result = self._open(run_lua, tmp_path, workspace=workspace)

        assert _labels(_page_at(result, 4)) == ["Rift", "Ghost", "Editor"]
        assert "Ghost has no bundle id, so its menus are not read." in _shown(result, 4, 2)
        assert "<li>ghost window</li>" in _shown(result, 4, 2)
        assert result["fetch_log"] == [EDITOR_ID]

    def test_an_app_tab_whose_app_is_not_running_says_so_and_is_not_read(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        workspace = _workspace(_win(PID_MAIL, "inbox"))
        steps = [START, _front(PID_EDITOR), _running(PID_EDITOR), TOGGLE, _answer(workspace)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        assert "Cannot read the menus: the app is not running" in _shown(result, 4, 2)
        assert result["fetch_log"] == [EDITOR_ID]
        assert _lookups(result, "pids") == [103]
        assert _lookups(result, "bundles") == [MAIL_ID]

    def test_a_pid_that_now_belongs_to_another_app_falls_back_to_the_bundle_id(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        reused = _running_app(BROWSER, 103)
        relaunched = _running_app(MAIL, 999)
        workspace = _workspace(_win(PID_MAIL, "inbox"))
        steps = [START, _front(PID_EDITOR), _running(PID_EDITOR, reused, relaunched), TOGGLE]
        steps += [_answer(workspace)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        assert result["fetch_log"] == [MAIL_ID, EDITOR_ID]
        assert result["fetch_pids"] == [999, 101]
        assert _lookups(result, "bundles") == [MAIL_ID]
        assert LOADING in _shown(result, 4, 2)

    def test_a_lookup_that_raises_makes_the_app_not_running_and_the_overlay_still_opens(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(PID_EDITOR), _running(*self.FIXTURE_APPS)]
        steps += [_op("lookups_raise", on=True), TOGGLE, _answer(self._shown_workspace())]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        assert _snap(result, 5)["live_views"] == 1
        assert "Cannot read the menus: the app is not running" in _shown(result, 5, 3)
        assert "Cannot read the menus: the app is not running" in _shown(result, 5, 4)
        assert result["fetch_log"] == [EDITOR_ID]
        assert _printed(result) == []

    def test_the_front_app_with_no_window_on_the_workspace_gets_the_last_tab_and_is_selected(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        workspace = _workspace(_win(PID_BROWSER))

        result = self._open(run_lua, tmp_path, workspace=workspace)

        assert _tabs(_page_at(result, 4)) == [
            ("Rift", False),
            ("Browser", False),
            ("Editor", True),
        ]

    def test_without_a_front_app_the_app_of_the_focused_window_is_selected(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        workspace = _workspace(_win(PID_BROWSER), _win(PID_MAIL, focused=True))
        steps = [START, _running(*self.FIXTURE_APPS), TOGGLE, _answer(workspace)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok")

        assert _tabs(_page_at(result, 3)) == [
            ("Rift", False),
            ("Browser", False),
            ("Mail", True),
        ]

    def test_the_kitty_tab_shows_kitty_conf_and_reads_no_menus(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        conf = _join(
            [
                f"#: Keybindings {EM_DASH} Splits {{{{{{",
                f"# Cmd+D {EM_DASH} split right",
                "map cmd+d launch --location=vsplit",
                "#: }}}",
            ]
        )
        workspace = _workspace(_win(KITTY, "shell"), _win(PID_EDITOR))
        steps = [START, _front(KITTY), _running(PID_EDITOR, KITTY), TOGGLE, _answer(workspace)]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), task="ok", kitty=conf)

        assert _tabs(_page_at(result, 4)) == [("Rift", False), ("kitty", True), ("Editor", False)]
        panel = _shown(result, 4, 2)
        assert "<h1>kitty</h1>" in panel
        assert "<h2>Splits</h2>" in panel
        assert '<td class="key">Cmd + D</td><td class="action">split right</td>' in panel
        assert "<li>shell</li>" in panel
        assert result["fetch_log"] == [EDITOR_ID]
        assert _lookups(result, "pids") == [101]
        assert _scripts(result) == []

    def test_the_kitty_tab_of_the_front_app_exists_without_a_workspace(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        conf = "map cmd+d launch\n"

        result = _drive(
            run_lua,
            tmp_path,
            [START, _front(KITTY), TOGGLE],
            config=_render_rift(),
            kitty=conf,
        )

        assert _tabs(_page_at(result, 2)) == [("Rift", False), ("kitty", True)]
        assert '<td class="key">Cmd + D</td>' in _shown(result, 2, 2)
        assert result["fetch_log"] == []

    @pytest.mark.parametrize(
        ("conf", "message"),
        [
            (None, "Cannot read {home}/.config/kitty/kitty.conf: "),
            ("", "kitty.conf has no key maps."),
            ("# only a comment\nfont_size 12\n", "kitty.conf has no key maps."),
        ],
        ids=["missing file", "empty file", "no maps"],
    )
    def test_a_kitty_conf_that_is_missing_or_has_no_maps_says_so(
        self, run_lua: RunLua, tmp_path: Path, conf: str | None, message: str
    ) -> None:
        result = _drive(
            run_lua,
            tmp_path,
            [START, _front(KITTY), TOGGLE],
            config=_render_rift(),
            kitty=conf,
        )

        assert message.format(home=tmp_path) in _shown(result, 2, 2)
        assert _snap(result, 2)["live_views"] == 1
        assert _printed(result) == []

    def test_kitty_conf_is_parsed_again_only_when_its_modification_time_or_size_changes(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        first, same_size = "map cmd+d new_tab\n", "map cmd+e new_tab\n"
        longer = "map cmd+e new_tab\nmap cmd+f close_tab\n"
        steps = [START, _front(KITTY), TOGGLE, TOGGLE, TOGGLE, TOGGLE]
        steps += [_op("write_kitty", text=same_size), TOGGLE, TOGGLE]
        steps += [_op("kitty_mtime", value=2), TOGGLE, TOGGLE]
        steps += [_op("write_kitty", text=longer), TOGGLE]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift(), kitty=first)

        built = {index: _count(_snap(result, index), "kitty_builds") for index in (2, 4, 7, 10, 13)}
        assert built == {2: 1, 4: 1, 7: 1, 10: 2, 13: 3}
        assert "Cmd + D" in _shown(result, 4, 2)
        assert "Cmd + D" in _shown(result, 7, 2)
        assert "Cmd + E" not in _shown(result, 7, 2)
        assert "Cmd + E" in _shown(result, 10, 2)
        assert "Cmd + F" not in _shown(result, 10, 2)
        assert "Cmd + F" in _shown(result, 13, 2)
        assert result["fetch_log"] == []


class TestNavigationKeys:
    def _open(self, run_lua: RunLua, home: Path, *after: Doc, usercontent: bool = True) -> Doc:
        workspace = _workspace(_win(PID_EDITOR), _win(PID_BROWSER), _win(PID_MAIL))
        steps = [START, _front(PID_EDITOR), _running(PID_EDITOR, PID_BROWSER, PID_MAIL), TOGGLE]
        steps += [_answer(workspace), *after]
        return _drive(
            run_lua, home, steps, config=_render_rift(), task="ok", usercontent=usercontent
        )

    def test_the_navigation_keys_are_the_arrows_tab_digits_and_scroll_keys(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open(run_lua, tmp_path)

        assert _nav_keys(result) == NAV_KEYS
        assert _count(_snap(result, 4), "nav_total") == len(NAV_KEYS)

    def test_only_the_scroll_keys_repeat_while_held(self, run_lua: RunLua, tmp_path: Path) -> None:
        result = self._open(run_lua, tmp_path)

        repeating = sorted(
            _text(hotkey["key"])
            for hotkey in (_doc(item) for item in _items(result["hotkeys"]))
            if hotkey["repeats"] is True
        )
        assert repeating == ["down", "pagedown", "pageup", "up"]

    def test_the_navigation_keys_are_enabled_only_while_the_overlay_is_open(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        total = len(NAV_KEYS)
        steps = [START, _front(PID_EDITOR), TOGGLE, ESCAPE, TOGGLE, TOGGLE, TOGGLE, STOP]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        enabled = [_count(_snap(result, index), "nav_enabled") for index in range(len(steps))]
        assert enabled == [0, 0, total, 0, total, 0, total, 0]
        stopped = _snap(result, 7)
        assert _count(stopped, "nav_deleted") == total
        assert _count(stopped, "nav_total") == total

    def test_a_press_while_the_overlay_is_closed_does_nothing(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(PID_EDITOR), _press("right"), _press("3"), _press("down")]
        steps += [_press("tab", "shift"), TOGGLE, ESCAPE, _press("right"), _press("1")]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert _scripts(result) == []

    @pytest.mark.parametrize(
        ("key", "mods", "sequence"),
        [
            ("right", [], [3, 4, 1, 2]),
            ("tab", [], [3, 4, 1, 2]),
            ("left", [], [1, 4, 3, 2]),
            ("tab", ["shift"], [1, 4, 3, 2]),
        ],
        ids=["right", "tab", "left", "shift+tab"],
    )
    def test_the_arrows_and_tab_step_from_the_selected_tab_and_wrap_round(
        self, run_lua: RunLua, tmp_path: Path, key: str, mods: list[str], sequence: list[int]
    ) -> None:
        presses = [_press(key, *mods) for _ in sequence]

        result = self._open(run_lua, tmp_path, *presses)

        assert _scripts(result) == [f"selectTab({tab})" for tab in sequence]

    @pytest.mark.parametrize("digit", range(1, 10))
    def test_a_digit_selects_that_tab_and_is_ignored_beyond_the_tab_count(
        self, run_lua: RunLua, tmp_path: Path, digit: int
    ) -> None:
        result = self._open(run_lua, tmp_path, _press(str(digit)))

        assert _scripts(result) == ([f"selectTab({digit})"] if digit <= 4 else [])

    def test_a_digit_moves_the_selection_the_arrows_step_from(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open(run_lua, tmp_path, _press("4"), _press("right"), _press("9"))
        result_after = self._open(run_lua, tmp_path, _press("9"), _press("right"))

        assert _scripts(result) == ["selectTab(4)", "selectTab(1)"]
        assert _scripts(result_after) == ["selectTab(3)"]

    @pytest.mark.parametrize(
        ("key", "script"),
        [
            ("up", "scrollPanel(-1,0)"),
            ("down", "scrollPanel(1,0)"),
            ("pageup", "scrollPanel(0,-1)"),
            ("pagedown", "scrollPanel(0,1)"),
        ],
    )
    def test_the_scroll_keys_scroll_the_panel_and_repeat_while_held(
        self, run_lua: RunLua, tmp_path: Path, key: str, script: str
    ) -> None:
        result = self._open(run_lua, tmp_path, _press(key), _press(key, repeating=True))

        assert _scripts(result) == [script, script]

    @pytest.mark.parametrize("key", ["left", "right", "tab", "1", "9"])
    def test_a_held_selection_key_does_not_repeat(
        self, run_lua: RunLua, tmp_path: Path, key: str
    ) -> None:
        result = self._open(run_lua, tmp_path, _press(key, repeating=True))

        assert _scripts(result) == []

    def test_a_click_on_a_tab_moves_the_selection_the_keys_step_from(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [_click(4), _press("right"), _click(2), _press("right")]

        result = self._open(run_lua, tmp_path, *steps)

        assert _scripts(result, 5) == []
        assert _scripts(result) == ["selectTab(1)", "selectTab(3)"]

    def test_after_a_click_the_left_arrow_steps_back_from_the_clicked_tab(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open(run_lua, tmp_path, _click(3), _press("left"))

        assert _scripts(result) == ["selectTab(2)"]

    @pytest.mark.parametrize("body", [0, 5, 99, -1, 2.5, "abc", True], ids=repr)
    def test_a_click_that_names_no_tab_leaves_the_selection_alone(
        self, run_lua: RunLua, tmp_path: Path, body: JsonValue
    ) -> None:
        result = self._open(run_lua, tmp_path, _click(body), _press("right"))

        assert _scripts(result) == ["selectTab(3)"]
        assert _printed(result) == []

    def test_a_click_that_is_not_a_table_is_ignored(self, run_lua: RunLua, tmp_path: Path) -> None:
        result = self._open(
            run_lua, tmp_path, {"op": "post_message", "body": 4, "as_is": True}, _press("right")
        )

        assert _scripts(result) == ["selectTab(3)"]
        assert _printed(result) == []

    def test_a_click_after_the_overlay_closed_is_ignored_and_the_next_show_starts_afresh(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open(
            run_lua, tmp_path, ESCAPE, _click(4), TOGGLE, _answer(), _press("right")
        )

        assert _printed(result) == []
        assert _scripts(result) == ["selectTab(1)"]

    def test_the_view_gets_the_handler_the_page_posts_its_clicks_to(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open(run_lua, tmp_path)

        assert _view(result)["content"] == "keysHelp"
        assert "window.webkit.messageHandlers.keysHelp.postMessage(n)" in _page_at(result, 4)

    def test_without_usercontent_the_view_is_plain_and_the_keys_still_work(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open(run_lua, tmp_path, _press("right"), usercontent=False)

        assert "content" not in _view(result)
        assert _snap(result, 4)["live_views"] == 1
        assert _scripts(result) == ["selectTab(3)"]
        assert _printed(result) == []

    def test_a_script_that_fails_is_printed_and_not_raised(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open(run_lua, tmp_path, _op("js_raises", on=True), _press("right"))

        assert _printed(result) == [SCRIPT_FAILURE]
        assert _snap(result, 6)["live_views"] == 1

    def test_stop_deletes_every_navigation_key_and_a_restart_binds_a_fresh_set(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open(run_lua, tmp_path, STOP, START)

        assert _count(_snap(result, 5), "nav_deleted") == len(NAV_KEYS)
        assert _count(_snap(result, 6), "nav_total") == 2 * len(NAV_KEYS)
        assert _count(_snap(result, 6), "nav_enabled") == 0
        assert _count(_snap(result, 6), "nav_deleted") == len(NAV_KEYS)


FINISHED: Final = "didFinishNavigation"
UNREADABLE: Final = "Cannot read the menus: Accessibility is off"
FAILING_EDITOR: Final = _app(fetch_error="Accessibility is off")


def _navigate(action: str | None = FINISHED, view: int | None = None) -> Doc:
    return {"op": "navigate", "action": action, "view": view}


def _js_calls(result: Doc, snap_index: int) -> int:
    return _count(_snap(result, snap_index), "js_calls")


class TestScriptsWaitForThePageToLoad:
    def _open_failing(self, run_lua: RunLua, home: Path, *after: Doc) -> Doc:
        steps = [START, _front(FAILING_EDITOR), TOGGLE, *after]
        return _drive(run_lua, home, steps, config=_render_rift(), navigation=True)

    def test_a_menu_read_that_fails_before_the_load_updates_the_panel_once_after_it(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open_failing(run_lua, tmp_path, _navigate())

        assert _js_calls(result, 2) == 0
        assert LOADING in _shown(result, 2, 2)
        assert UNREADABLE not in _shown(result, 2, 2)
        assert _js_calls(result, 3) == 1
        ((tab, html),) = _updates(result, 3)
        assert tab == 2
        assert UNREADABLE in html
        assert LOADING not in html
        assert _printed(result) == []

    @pytest.mark.parametrize(
        "action",
        [
            "didStartProvisionalNavigation",
            "didCommitNavigation",
            "didFailNavigation",
            "didFailProvisionalNavigation",
            "didReceiveAuthenticationChallenge",
            "didfinishnavigation",
            "",
            None,
        ],
        ids=repr,
    )
    def test_an_action_other_than_the_finish_does_not_release_the_scripts(
        self, run_lua: RunLua, tmp_path: Path, action: str | None
    ) -> None:
        result = self._open_failing(run_lua, tmp_path, _navigate(action), _navigate())

        assert _js_calls(result, 3) == 0
        assert _js_calls(result, 4) == 1
        assert _printed(result) == []

    def test_a_second_finish_does_not_replay_the_scripts(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open_failing(run_lua, tmp_path, _navigate(), _navigate(), _navigate())

        assert [_js_calls(result, index) for index in (3, 4, 5)] == [1, 1, 1]

    def test_a_script_sent_before_the_load_runs_after_the_queued_ones_in_order(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open_failing(run_lua, tmp_path, _press("right"), _navigate())

        assert _js_calls(result, 3) == 0
        first, second = _scripts(result)
        assert first.startswith("setPanel(2,")
        assert second.startswith("selectTab(")
        assert _js_calls(result, 4) == 2

    def test_a_script_sent_after_the_load_runs_at_once(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open_failing(run_lua, tmp_path, _navigate(), _press("right"))

        assert [_js_calls(result, index) for index in (2, 3, 4)] == [0, 1, 2]
        assert _scripts(result)[1].startswith("selectTab(")

    def test_a_menu_read_answered_before_the_load_waits_and_after_it_runs_at_once(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(EDITOR), TOGGLE, _deliver(FILE_TREE), _navigate()]

        early = _drive(run_lua, tmp_path / "early", steps, config=_render_rift(), navigation=True)
        late = _drive(
            run_lua,
            tmp_path / "late",
            [START, _front(EDITOR), TOGGLE, _navigate(), _deliver(FILE_TREE)],
            config=_render_rift(),
            navigation=True,
        )

        assert [_js_calls(early, index) for index in (3, 4)] == [0, 1]
        assert [_js_calls(late, index) for index in (3, 4)] == [0, 1]
        assert SAVE_ROW in _shown(early, 4, 2)
        assert SAVE_ROW in _shown(late, 4, 2)

    def test_a_script_that_fails_when_released_is_printed_and_not_raised(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open_failing(run_lua, tmp_path, _op("js_raises", on=True), _navigate())

        assert _printed(result) == [SCRIPT_FAILURE]
        assert _snap(result, 4)["live_views"] == 1

    def test_a_finish_of_a_view_that_was_hidden_runs_nothing(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = self._open_failing(run_lua, tmp_path, ESCAPE, _navigate())

        assert _snap(result, 4)["live_views"] == 0
        assert _js_calls(result, 4) == 0
        assert _printed(result) == []

    def test_the_finish_of_a_replaced_view_leaves_the_newer_views_scripts_waiting(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [ESCAPE, TOGGLE, _navigate(view=0), _navigate(view=1)]

        result = self._open_failing(run_lua, tmp_path, *steps)

        assert _snap(result, 4)["created_views"] == 2
        assert [_js_calls(result, index) for index in (3, 4, 5, 6)] == [0, 0, 0, 1]
        assert _scripts(result, view=0) == []
        assert UNREADABLE in _updates(result, view=1)[0][1]

    def test_hiding_drops_the_queued_scripts_so_they_do_not_reach_the_next_view(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [ESCAPE, _front(EDITOR), TOGGLE, _navigate(view=1), _navigate(view=0)]

        result = self._open_failing(run_lua, tmp_path, *steps)

        assert result["fetch_log"] == [EDITOR_ID, EDITOR_ID]
        assert _js_calls(result, 7) == 0
        assert _scripts(result) == []
        assert LOADING in _shown(result, 7, 2)

    def test_without_a_navigation_callback_scripts_run_at_once(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        steps = [START, _front(FAILING_EDITOR), TOGGLE, _press("right")]

        result = _drive(run_lua, tmp_path, steps, config=_render_rift())

        assert [_js_calls(result, index) for index in (2, 3)] == [1, 2]
        assert UNREADABLE in _shown(result, 2, 2)
        assert _printed(result) == []
