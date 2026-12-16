"""Behaviour of the Rift keybindings cheat sheet for Hammerspoon.

keys_help_model is plain Lua with no hs.* calls, so it runs under the `lua` interpreters that
tests/deploy/conftest.py finds: Rift config text goes in, the model and the HTML page come out as
JSON. keys_help is the hs side; it runs against a fake `hs` that records what the module asked
Hammerspoon to do. The real Rift config template is rendered the way test_rift_deploy.py
renders it, so a binding added there has to appear on the sheet.
"""

from __future__ import annotations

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

    def test_the_page_for_a_text_that_was_not_a_string_says_it_could_not_be_read(
        self, run_lua: RunLua
    ) -> None:
        assert "could not be read" in _html(run_lua, "m.build(42)")


HS_SCRIPT: Final = """
package.path = DATA.root .. "/?.lua"
package.cpath = ""

local printed, views, hotkeys, by_key = {}, {}, {}, {}
print = function(...)
  local parts = {}
  for i = 1, select("#", ...) do parts[i] = tostring((select(i, ...))) end
  printed[#printed + 1] = table.concat(parts, "\\t")
end

local real_getenv = os.getenv
os.getenv = function(name)
  if name == "HOME" then return DATA.home end
  return real_getenv(name)
end

local function new_hotkey(mods, key, callback, enabled)
  local hotkey = { mods = mods, key = key, callback = callback, enabled = enabled, deleted = false }
  function hotkey:enable() self.enabled = true return self end
  function hotkey:disable() self.enabled = false return self end
  function hotkey:delete() self.enabled = false self.deleted = true end
  hotkeys[#hotkeys + 1] = hotkey
  by_key[key] = hotkey
  return hotkey
end

local function new_view(frame)
  local view = { frame = frame, deleted = false, shown = false }
  function view:windowStyle(style) self.style = style return self end
  function view:level(level) self.window_level = level return self end
  function view:allowTextEntry(allowed) self.text_entry = allowed return self end
  function view:shadow(on) self.has_shadow = on return self end
  function view:html(page) self.page = page return self end
  function view:show() self.shown = true return self end
  function view:delete() self.deleted = true end
  views[#views + 1] = view
  return view
end

local main_screen = { frame = function() return DATA.main_frame end }
local other_screen = { frame = function() return DATA.other_frame end }

hs = {
  hotkey = {
    new = function(mods, key, callback) return new_hotkey(mods, key, callback, false) end,
    bind = function(mods, key, callback) return new_hotkey(mods, key, callback, true) end,
  },
  webview = { new = new_view },
  window = {
    focusedWindow = function()
      if DATA.focused then return { screen = function() return other_screen end } end
      return nil
    end,
  },
  screen = { mainScreen = function() return main_screen end },
  geometry = { rect = function(x, y, w, h) return { x = x, y = y, w = w, h = h } end },
  drawing = { windowLevels = { floating = "floating-level" } },
  fnutils = {
    contains = function(list, value)
      for _, item in ipairs(list) do
        if item == value then return true end
      end
      return false
    end,
  },
}

local keys_help = require("modules.keys_help")

local function hotkey_state(hotkey)
  if hotkey == nil then return nil end
  return { enabled = hotkey.enabled, deleted = hotkey.deleted }
end

local function snapshot()
  local live = 0
  for _, view in ipairs(views) do
    if not view.deleted then live = live + 1 end
  end
  return {
    live_views = live,
    created_views = #views,
    escape = hotkey_state(by_key["escape"]),
    toggle = hotkey_state(by_key["/"]),
  }
end

local snaps = {}
for _, step in ipairs(DATA.steps) do
  local op = step.op
  if op == "start" then
    keys_help.start()
  elseif op == "stop" then
    keys_help.stop()
  elseif op == "toggle" then
    by_key["/"].callback()
  elseif op == "escape" then
    by_key["escape"].callback()
  elseif op == "write" then
    local file = assert(io.open(DATA.home .. "/.config/rift/config.toml", "w"))
    file:write(step.text)
    file:close()
  elseif op == "break_build" then
    require("modules.keys_help_model").build = function() error("boom", 0) end
  else
    error("unknown step " .. tostring(op))
  end
  snaps[#snaps + 1] = snapshot()
end

local views_out, hotkeys_out = {}, {}
for i, view in ipairs(views) do
  views_out[i] = {
    frame = view.frame,
    style = view.style,
    level = view.window_level,
    text_entry = view.text_entry,
    shadow = view.has_shadow,
    page = view.page,
    shown = view.shown,
    deleted = view.deleted,
  }
end
for i, hotkey in ipairs(hotkeys) do
  hotkeys_out[i] = {
    mods = hotkey.mods,
    key = hotkey.key,
    enabled = hotkey.enabled,
    deleted = hotkey.deleted,
  }
end
io.write(encode({ snaps = snaps, views = views_out, hotkeys = hotkeys_out, printed = printed }))
"""

MAIN_FRAME: Final[Doc] = {"x": 0, "y": 0, "w": 1000, "h": 800}
OTHER_FRAME: Final[Doc] = {"x": 2000, "y": 100, "w": 1600, "h": 900}
START: Final[Doc] = {"op": "start"}
TOGGLE: Final[Doc] = {"op": "toggle"}
ESCAPE: Final[Doc] = {"op": "escape"}
STOP: Final[Doc] = {"op": "stop"}
FALLBACK_MODIFIERS: Final = ["ctrl", "alt", "shift"]


def _drive(
    run_lua: RunLua,
    home: Path,
    steps: list[Doc],
    *,
    config: str | None = None,
    focused: bool = False,
) -> Doc:
    (home / ".config/rift").mkdir(parents=True)
    if config is not None:
        (home / ".config/rift/config.toml").write_text(config, encoding="utf-8")
    data: Doc = {
        "root": str(HAMMERSPOON),
        "home": str(home),
        "steps": list(steps),
        "focused": focused,
        "main_frame": MAIN_FRAME,
        "other_frame": OTHER_FRAME,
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


class TestKeysHelpModule:
    def test_start_binds_super_shift_slash_and_holds_a_disabled_escape(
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
            ("Ctrl + Alt", ["ctrl", "alt", "shift"]),
            ("Cmd + Alt", ["cmd", "alt", "shift"]),
            ("Meta", ["cmd", "shift"]),
            ("Ctrl + Shift", ["ctrl", "shift"]),
            ("Shift", ["shift"]),
        ],
    )
    def test_the_toggle_uses_the_configured_super_plus_shift_once(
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
        assert "Ctrl+Opt+Shift+/" in message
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
        assert "<title>Rift keys</title>" in page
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

    def test_the_config_is_read_again_on_every_show(self, run_lua: RunLua, tmp_path: Path) -> None:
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
        data: Doc = {
            "root": str(HAMMERSPOON),
            "home": str(tmp_path),
            "steps": [START, TOGGLE],
            "focused": False,
            "main_frame": MAIN_FRAME,
            "other_frame": OTHER_FRAME,
        }

        result = _doc(run_lua(HS_SCRIPT, data))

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
