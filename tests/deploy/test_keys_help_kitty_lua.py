"""Behaviour of keys_help_kitty, the kitty tab of the Hammerspoon keys help.

The module is plain Lua with no hs.* calls, so it runs under the `lua` interpreters that
tests/deploy/conftest.py finds: the text of kitty.conf goes in, groups of shortcut rows come out
as JSON. The repository's own kitty.conf is parsed too, so a map added there has to read well.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Final, Protocol

import pytest

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None
type Doc = dict[str, JsonValue]
type Rows = list[tuple[str, str]]
type Groups = list[tuple[str, Rows]]


class RunLua(Protocol):
    def __call__(self, script: str, data: JsonValue = None, /) -> JsonValue: ...


ROOT: Final = Path(__file__).resolve().parents[2]
HAMMERSPOON: Final = ROOT / "roles/devbox/files/.hammerspoon"
KITTY_CONF: Final = ROOT / "roles/devbox/files/.config/kitty/kitty.conf"

EM_DASH: Final = "—"
ENTER: Final = "↩"
TAB: Final = "⇥"
BACKSPACE: Final = "⌫"
DELETE: Final = "⌦"
ELLIPSIS: Final = "…"
EN_DASH: Final = chr(0x2013)
ES: Final = chr(0x441)
CYRILLIC: Final = re.compile("[Ѐ-ӿ]")

PRELUDE: Final = """
package.path = DATA.root .. "/?.lua"
package.cpath = ""
local m = require("modules.keys_help_kitty")
"""


def _eval(run_lua: RunLua, expression: str, **data: JsonValue) -> JsonValue:
    script = f"{PRELUDE}print(encode({expression}))"
    return run_lua(script, {"root": str(HAMMERSPOON), **data})


def _doc(value: JsonValue) -> Doc:
    assert isinstance(value, dict), value
    return value


def _items(value: JsonValue) -> list[JsonValue]:
    assert isinstance(value, list), value
    return value


def _text(value: JsonValue) -> str:
    assert isinstance(value, str), value
    return value


def _built(run_lua: RunLua, text: JsonValue) -> Doc:
    return _doc(_eval(run_lua, "m.build(DATA.text)", text=text))


def _groups(run_lua: RunLua, text: str) -> Groups:
    built = _built(run_lua, text)
    assert "error" not in built, built
    return [
        (
            _text(_doc(group)["title"]),
            [
                (_text(_doc(row)["key_text"]), _text(_doc(row)["action"]))
                for row in _items(_doc(group)["rows"])
            ],
        )
        for group in _items(built["groups"])
    ]


def _rows(run_lua: RunLua, *lines: str) -> Rows:
    groups = _groups(run_lua, "\n".join(lines) + "\n")
    assert len(groups) == 1, groups
    return groups[0][1]


def _titles(run_lua: RunLua, *lines: str) -> list[str]:
    return [title for title, _ in _groups(run_lua, "\n".join(lines) + "\n")]


def _key(run_lua: RunLua, text: JsonValue, kitty_mod: JsonValue = None) -> str | None:
    value = _eval(run_lua, "m.display_key(DATA.text, DATA.mod)", text=text, mod=kitty_mod)
    assert value is None or isinstance(value, str), value
    return value


def _description(run_lua: RunLua, line: JsonValue) -> tuple[str, int] | None:
    expression = (
        "(function() local text, count = m.comment_description(DATA.line); "
        "return { text = text, count = count } end)()"
    )
    value = _eval(run_lua, expression, line=line)
    if value == []:
        return None
    found = _doc(value)
    count = found["count"]
    assert isinstance(count, int), found
    return _text(found["text"]), count


def _heading(title: str) -> str:
    return f"#: {title} {{{{{{"


CLOSE: Final = "#: }}}"


class TestDisplayKey:
    @pytest.mark.parametrize(
        ("key", "shown"),
        [
            ("kitty_mod+t", "Ctrl + Shift + T"),
            ("cmd+s", "Cmd + S"),
            ("CMD+S", "Cmd + S"),
            ("shift+cmd+s", "Shift + Cmd + S"),
            ("cmd+shift+s", "Shift + Cmd + S"),
            ("cmd+shift+ctrl+alt+x", "Ctrl + Opt + Shift + Cmd + X"),
            ("control+option+command+x", "Ctrl + Opt + Cmd + X"),
            ("super+x", "Cmd + X"),
            ("a", "A"),
            ("7", "7"),
            ("hyper+a", "hyper + A"),
        ],
    )
    def test_modifiers_are_ordered_named_and_the_key_is_uppercased(
        self, run_lua: RunLua, key: str, shown: str
    ) -> None:
        assert _key(run_lua, key) == shown

    @pytest.mark.parametrize(
        ("mod", "shown"),
        [
            (None, "Ctrl + Shift + T"),
            ("cmd", "Cmd + T"),
            ("ctrl+alt", "Ctrl + Opt + T"),
            ("cmd+shift", "Shift + Cmd + T"),
        ],
    )
    def test_kitty_mod_stands_for_the_modifiers_it_is_given(
        self, run_lua: RunLua, mod: str | None, shown: str
    ) -> None:
        assert _key(run_lua, "kitty_mod+t", mod) == shown

    def test_kitty_mod_plus_a_modifier_of_its_own_lists_each_once(self, run_lua: RunLua) -> None:
        assert _key(run_lua, "kitty_mod+shift+t") == "Ctrl + Shift + T"

    @pytest.mark.parametrize(
        ("key", "shown"),
        [
            ("cmd+0x00", "Cmd + A"),
            ("cmd+0x01", "Cmd + S"),
            ("cmd+0X0D", "Cmd + W"),
            ("cmd+0x0d", "Cmd + W"),
            ("cmd+0x24", f"Cmd + {ENTER}"),
            ("cmd+0x30", f"Cmd + {TAB}"),
            ("cmd+0x31", "Cmd + Space"),
            ("cmd+0x33", f"Cmd + {BACKSPACE}"),
            ("cmd+0x35", "Cmd + Esc"),
            ("cmd+0x12", "Cmd + 1"),
            ("cmd+0x1d", "Cmd + 0"),
        ],
    )
    def test_a_hexadecimal_key_code_names_the_key_of_the_us_layout(
        self, run_lua: RunLua, key: str, shown: str
    ) -> None:
        assert _key(run_lua, key) == shown

    @pytest.mark.parametrize("code", ["0x0A", "0xFF", "0x1000"])
    def test_a_key_code_without_a_known_key_is_shown_as_written(
        self, run_lua: RunLua, code: str
    ) -> None:
        assert _key(run_lua, f"cmd+{code}") == f"Cmd + {code}"

    @pytest.mark.parametrize(
        ("key", "shown"),
        [
            ("left", "←"),
            ("RIGHT", "→"),
            ("up", "↑"),
            ("down", "↓"),
            ("page_up", "PgUp"),
            ("page_down", "PgDn"),
            ("home", "Home"),
            ("end", "End"),
            ("tab", TAB),
            ("enter", ENTER),
            ("return", ENTER),
            ("kp_enter", ENTER),
            ("escape", "Esc"),
            ("esc", "Esc"),
            ("space", "Space"),
            ("backspace", BACKSPACE),
            ("delete", DELETE),
            ("equal", "="),
            ("minus", "-"),
            ("plus", "+"),
            ("comma", ","),
            ("period", "."),
            ("slash", "/"),
            ("backslash", "\\"),
            ("semicolon", ";"),
            ("apostrophe", "'"),
            ("grave", "`"),
            ("grave_accent", "`"),
            ("left_bracket", "["),
            ("right_bracket", "]"),
        ],
    )
    def test_named_keys_read_as_their_symbols(self, run_lua: RunLua, key: str, shown: str) -> None:
        assert _key(run_lua, f"ctrl+{key}") == f"Ctrl + {shown}"

    @pytest.mark.parametrize(
        ("key", "shown"),
        [
            ("f1", "F1"),
            ("F5", "F5"),
            ("shift+f12", "Shift + F12"),
            ("f13", "F13"),
            ("f", "F"),
            ("f100", "f100"),
            ("fx", "fx"),
        ],
    )
    def test_function_keys_are_uppercased_and_other_words_are_left_alone(
        self, run_lua: RunLua, key: str, shown: str
    ) -> None:
        assert _key(run_lua, key) == shown

    @pytest.mark.parametrize(
        ("key", "shown"),
        [
            ("ctrl++", "Ctrl + +"),
            ("kitty_mod++", "Ctrl + Shift + +"),
            ("+", "+"),
            ("ctrl+plus", "Ctrl + +"),
            ("cmd+shift++", "Shift + Cmd + +"),
        ],
    )
    def test_the_plus_key_survives_the_plus_separator(
        self, run_lua: RunLua, key: str, shown: str
    ) -> None:
        assert _key(run_lua, key) == shown

    @pytest.mark.parametrize(
        ("key", "shown"),
        [
            ("ctrl+a>b", "Ctrl + A, B"),
            ("kitty_mod+k>kitty_mod+j", "Ctrl + Shift + K, Ctrl + Shift + J"),
            ("ctrl+a>ctrl+b>c", "Ctrl + A, Ctrl + B, C"),
            ("a>b", "A, B"),
            ("ctrl+a>", "Ctrl + A"),
        ],
    )
    def test_a_key_sequence_is_its_chords_joined_by_commas(
        self, run_lua: RunLua, key: str, shown: str
    ) -> None:
        assert _key(run_lua, key) == shown

    @pytest.mark.parametrize("key", ["", "   ", ">", ">>", None, 5, True, [], {}])
    def test_a_key_that_is_not_text_or_names_nothing_has_no_display(
        self, run_lua: RunLua, key: JsonValue
    ) -> None:
        assert _key(run_lua, key) is None

    def test_a_key_with_surrounding_spaces_is_trimmed(self, run_lua: RunLua) -> None:
        assert _key(run_lua, "  cmd+s  ") == "Cmd + S"


class TestCommentDescription:
    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            (f"# Cmd+S {EM_DASH} vsplit", ("vsplit", 1)),
            (f"#Cmd+S {EM_DASH} vsplit", ("vsplit", 1)),
            (f"## Cmd+S {EM_DASH} vsplit", ("vsplit", 1)),
            (f"   # Cmd+S {EM_DASH} vsplit", ("vsplit", 1)),
            (f"# Cmd+Up / Cmd+Down {EM_DASH} scroll a line", ("scroll a line", 2)),
            (f"# A / B / C {EM_DASH} three keys", ("three keys", 3)),
            (
                f"# Ctrl+B {EM_DASH} back one character. More prose follows",
                ("back one character", 1),
            ),
            (f"# Ctrl+B {EM_DASH} back one character.", ("back one character", 1)),
            (f"# Ctrl+B {EM_DASH} back (emacs style)", ("back", 1)),
            (f"# Ctrl+B {EM_DASH} back (emacs). Then more", ("back", 1)),
            (f"# Ctrl+B {EM_DASH}   padded   ", ("padded", 1)),
            (f"# Cmd+S {EM_DASH} a {EM_DASH} b", ("a — b", 1)),
        ],
    )
    def test_the_text_after_the_dash_and_how_many_keys_precede_it(
        self, run_lua: RunLua, line: str, expected: tuple[str, int]
    ) -> None:
        assert _description(run_lua, line) == expected

    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            (
                f"# Cmd+S {EM_DASH} open a file, e.g. in the editor",
                "open a file, e.g. in the editor",
            ),
            (f"# Cmd+S {EM_DASH} go to v1.2 of the page", "go to v1.2 of the page"),
            (f"# Cmd+S {EM_DASH} First part. Second part", "First part"),
            (f"# Cmd+S {EM_DASH} First part.  Second part", "First part"),
            (f"# Cmd+S {EM_DASH} First part.\tSecond part", "First part"),
            (f"# Cmd+S {EM_DASH} First part. second part", "First part. second part"),
            (f"# Cmd+S {EM_DASH} First part.", "First part"),
            (f"# Cmd+S {EM_DASH} First part. 2nd part", "First part. 2nd part"),
            (f"# Cmd+S {EM_DASH} First part.Second part", "First part.Second part"),
            (f"# Cmd+S {EM_DASH} use v1.2. Then reload", "use v1.2"),
            (f"# Cmd+S {EM_DASH} open e.g. a file (in a tab). Then more", "open e.g. a file"),
        ],
        ids=[
            "abbreviation",
            "version number",
            "capital after a full stop",
            "two spaces before the capital",
            "tab before the capital",
            "lowercase after a full stop",
            "final full stop",
            "digit after a full stop",
            "no space after a full stop",
            "version number then a sentence",
            "abbreviation then a parenthesis",
        ],
    )
    def test_a_sentence_ends_at_a_full_stop_before_a_capital_or_at_the_end(
        self, run_lua: RunLua, line: str, expected: str
    ) -> None:
        assert _description(run_lua, line) == (expected, 1)

    @pytest.mark.parametrize(
        "line",
        [
            "# plain prose without any dash",
            "# Cmd+S - vsplit",
            f"# Cmd+S {EN_DASH} vsplit",
            f"# {EM_DASH} no key before the dash",
            f"#{EM_DASH} vsplit",
            f"# Cmd+S{EM_DASH}vsplit",
            f"# Cmd+S {EM_DASH} ",
            f"# Cmd+S {EM_DASH} .",
            f"# {'k' * 41} {EM_DASH} too long a key part",
            "",
            "map cmd+s vsplit",
            None,
            5,
            True,
            [],
        ],
    )
    def test_a_comment_without_a_dash_after_a_short_key_part_describes_nothing(
        self, run_lua: RunLua, line: JsonValue
    ) -> None:
        assert _description(run_lua, line) is None

    def test_a_key_part_of_exactly_forty_characters_still_counts(self, run_lua: RunLua) -> None:
        key_part = "k" * 40

        assert _description(run_lua, f"# {key_part} {EM_DASH} ok") == ("ok", 1)


class TestHeadings:
    def test_a_fold_heading_names_the_group_and_drops_the_keybindings_prefix(
        self, run_lua: RunLua
    ) -> None:
        groups = _groups(
            run_lua,
            "\n".join(
                [
                    f"#: Keybindings {EM_DASH} Tabs {{{{{{",
                    "map cmd+t new_tab",
                    CLOSE,
                    _heading("Fonts"),
                    "map cmd+0 change_font_size all 0",
                    CLOSE,
                ]
            )
            + "\n",
        )

        assert groups == [
            ("Tabs", [("Cmd + T", "new tab")]),
            ("Fonts", [("Cmd + 0", "change font size all 0")]),
        ]

    @pytest.mark.parametrize(
        ("heading", "title"),
        [
            (f"Keybindings {EM_DASH} Tabs", "Tabs"),
            ("keybindings — Tabs", "Tabs"),
            (f"Keybindings{EM_DASH}Tabs", "Tabs"),
            ("Keybindings - Tabs", "Tabs"),
            ("Keybindings: Tabs", "Tabs"),
            ("Keybindings", "Keybindings"),
            (f"Keybindings {EM_DASH}", f"Keybindings {EM_DASH}"),
            ("Tabs", "Tabs"),
            ("Linux terminal habits", "Linux terminal habits"),
            ("", "Other"),
        ],
    )
    def test_only_a_keybindings_prefix_with_a_title_after_it_is_dropped(
        self, run_lua: RunLua, heading: str, title: str
    ) -> None:
        assert _titles(run_lua, _heading(heading), "map cmd+t new_tab", CLOSE) == [title]

    def test_maps_with_no_heading_go_to_other(self, run_lua: RunLua) -> None:
        groups = _groups(
            run_lua,
            "map cmd+n new_os_window\n"
            + "\n".join([_heading("Tabs"), "map cmd+t new_tab", CLOSE, "map cmd+w close_tab"])
            + "\n",
        )

        assert [title for title, _ in groups] == ["Other", "Tabs", "Other"]

    def test_a_heading_opened_inside_another_closes_back_to_the_outer_one(
        self, run_lua: RunLua
    ) -> None:
        titles = _titles(
            run_lua,
            _heading("Outer"),
            "map cmd+a x",
            _heading("Inner"),
            "map cmd+b y",
            CLOSE,
            "map cmd+c z",
            CLOSE,
            "map cmd+d w",
        )

        assert titles == ["Outer", "Inner", "Outer", "Other"]

    def test_maps_under_one_heading_form_one_group_across_comments_and_docs(
        self, run_lua: RunLua
    ) -> None:
        groups = _groups(
            run_lua,
            "\n".join(
                [
                    _heading("Tabs"),
                    "#: kitty documentation of the section",
                    "map cmd+t new_tab",
                    "",
                    "# a remark",
                    "map cmd+w close_tab",
                    "font_size 12",
                    "map cmd+n new_os_window",
                    CLOSE,
                ]
            )
            + "\n",
        )

        assert [(title, len(rows)) for title, rows in groups] == [("Tabs", 3)]

    def test_a_heading_without_any_map_makes_no_group(self, run_lua: RunLua) -> None:
        groups = _groups(
            run_lua,
            "\n".join(
                [_heading("Fonts"), "font_size 12", CLOSE, _heading("Tabs"), "map cmd+t x", CLOSE]
            )
            + "\n",
        )

        assert [title for title, _ in groups] == ["Tabs"]

    def test_a_closing_marker_with_nothing_open_is_harmless(self, run_lua: RunLua) -> None:
        assert _titles(run_lua, CLOSE, CLOSE, "map cmd+t new_tab") == ["Other"]

    def test_a_heading_that_is_never_closed_covers_the_rest_of_the_file(
        self, run_lua: RunLua
    ) -> None:
        assert _titles(run_lua, _heading("Tabs"), "map cmd+t a", "map cmd+w b") == ["Tabs"]

    def test_a_doc_line_that_is_not_a_heading_makes_no_group(self, run_lua: RunLua) -> None:
        assert _groups(run_lua, "#: just documentation\n#: more\n") == []


class TestMaps:
    @pytest.mark.parametrize(
        ("line", "row"),
        [
            ("map cmd+t new_tab", ("Cmd + T", "new tab")),
            ("map cmd+t   new_tab   ", ("Cmd + T", "new tab")),
            ("  map cmd+t new_tab", ("Cmd + T", "new tab")),
            ("map\tcmd+t\tnew_tab", ("Cmd + T", "new tab")),
            ("map cmd+t launch --cwd=current", ("Cmd + T", "launch --cwd=current")),
            ("map cmd+t goto_tab 3", ("Cmd + T", "goto tab 3")),
            (
                "map --allow-fallback=shifted,ascii cmd+c copy_or_noop",
                ("Cmd + C", "copy or noop"),
            ),
            ("map --new-mode=window cmd+c nop_action", ("Cmd + C", "nop action")),
            ("map --mode=insert cmd+i some_action", ("Cmd + I", "some action")),
            ("map --allow-fallback=a --mode=b cmd+i x_y", ("Cmd + I", "x y")),
            ("map --when-focus-on title:vim cmd+s save_all", ("Cmd + S", "save all")),
            (
                "map --when-focus-on var:IS_VIM ctrl+j neighboring_window down",
                ("Ctrl + J", "neighboring window down"),
            ),
            ("map --mode insert cmd+i some_action", ("Cmd + I", "some action")),
            ("map --new-mode m --mode n cmd+i act", ("Cmd + I", "act")),
            ("map --on-unknown end --on-action keep cmd+i act", ("Cmd + I", "act")),
            ("map --when-focus-on title:vim --mode m cmd+s save", ("Cmd + S", "save")),
            (
                "map cmd+t combine : new_tab : send_text all x",
                ("Cmd + T", "combine : new_tab : send_text all x"),
            ),
        ],
    )
    def test_the_key_and_action_follow_the_options(
        self, run_lua: RunLua, line: str, row: tuple[str, str]
    ) -> None:
        assert _rows(run_lua, line) == [row]

    @pytest.mark.parametrize(
        "line",
        [
            "map",
            "map ",
            "map cmd+t",
            "map cmd+t   ",
            "map --mode",
            "map --mode x",
            "map --mode x cmd+t",
            "map --when-focus-on",
            "map --allow-fallback=a",
            "map --allow-fallback=a cmd+t",
            "mapx cmd+t new_tab",
            "xmap cmd+t new_tab",
            "# map cmd+t new_tab",
            "unmap cmd+t",
            "clear_all_shortcuts yes",
            "font_size 12",
            "kitty_mod ctrl",
            "garbage",
            "}}}",
            "{{{",
            "\x00\x01\x02",
        ],
    )
    def test_a_line_that_is_not_a_complete_map_gives_no_row(
        self, run_lua: RunLua, line: str
    ) -> None:
        assert _groups(run_lua, line + "\n") == []

    def test_no_op_maps_are_skipped_and_a_group_of_only_those_is_dropped(
        self, run_lua: RunLua
    ) -> None:
        groups = _groups(
            run_lua,
            "\n".join(
                [
                    _heading("Silenced"),
                    "map cmd+0x0D no_op",
                    "map cmd+q no_op",
                    CLOSE,
                    _heading("Kept"),
                    "map cmd+t new_tab",
                    "map cmd+u no_op   ",
                    "map --mode=x cmd+v no_op",
                    CLOSE,
                ]
            )
            + "\n",
        )

        assert groups == [("Kept", [("Cmd + T", "new tab")])]

    def test_an_action_that_only_starts_like_no_op_is_kept(self, run_lua: RunLua) -> None:
        assert _rows(run_lua, "map cmd+t no_operation", "map cmd+u no_opx") == [
            ("Cmd + T", "no operation"),
            ("Cmd + U", "no opx"),
        ]

    def test_only_the_name_of_the_action_is_humanised(self, run_lua: RunLua) -> None:
        assert _rows(run_lua, "map cmd+t launch_window --cwd=my_dir") == [
            ("Cmd + T", "launch window --cwd=my_dir")
        ]

    def test_a_sequence_map_is_all_key_and_never_shares_a_prefix_with_another_row(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(run_lua, "map ctrl+a>b new_tab", "map ctrl+a>c new_tab")

        assert rows == [("Ctrl + A, B / Ctrl + A, C", "new tab")]

    def test_kitty_mod_set_after_a_map_still_applies_to_it(self, run_lua: RunLua) -> None:
        assert _rows(run_lua, "map kitty_mod+t new_tab", "kitty_mod cmd") == [
            ("Cmd + T", "new tab")
        ]

    def test_the_last_kitty_mod_wins(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, "kitty_mod cmd", "map kitty_mod+t new_tab", "kitty_mod ctrl+alt")

        assert rows == [("Ctrl + Opt + T", "new tab")]

    def test_without_a_kitty_mod_line_it_is_ctrl_shift(self, run_lua: RunLua) -> None:
        assert _rows(run_lua, "map kitty_mod+t new_tab") == [("Ctrl + Shift + T", "new tab")]

    def test_the_same_action_on_the_same_key_twice_shows_once(self, run_lua: RunLua) -> None:
        assert _rows(run_lua, "map cmd+t new_tab", "map cmd+t new_tab") == [("Cmd + T", "new tab")]

    def test_keys_that_share_modifiers_read_as_one_row_with_slashes(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, "map cmd+up scroll_up", "map cmd+down scroll_up")

        assert rows == [("Cmd + ↑ / ↓", "scroll up")]

    def test_keys_with_other_modifiers_read_as_one_row_with_each_key_in_full(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(run_lua, "map cmd+h hide", "map alt+cmd+h hide")

        assert rows == [("Cmd + H / Opt + Cmd + H", "hide")]

    def test_rows_keep_the_order_of_the_first_map_of_each_action(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, "map cmd+a one", "map cmd+b two", "map cmd+c one")

        assert rows == [("Cmd + A / C", "one"), ("Cmd + B", "two")]


class TestDescriptions:
    def test_a_comment_above_a_map_gives_its_row_the_text_after_the_dash(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(run_lua, f"# Cmd+S {EM_DASH} vsplit", "map cmd+s launch --location=vsplit")

        assert rows == [("Cmd + S", "vsplit")]

    def test_a_comment_with_two_keys_covers_two_maps_and_not_the_third(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(
            run_lua,
            f"# Cmd+Up / Cmd+Down {EM_DASH} scroll a line",
            "map cmd+up scroll_line_up",
            "map cmd+down scroll_line_down",
            "map cmd+left scroll_home",
        )

        assert rows == [("Cmd + ↑ / ↓", "scroll a line"), ("Cmd + ←", "scroll home")]

    def test_a_comment_covers_the_maps_directly_below_it_only(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            f"# Cmd+S {EM_DASH} vsplit",
            "map cmd+s launch --location=vsplit",
            "map cmd+d launch --location=hsplit",
        )

        assert rows == [("Cmd + S", "vsplit"), ("Cmd + D", "launch --location=hsplit")]

    def test_a_no_op_map_uses_up_one_of_the_maps_a_comment_covers(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            f"# Cmd+Q / Cmd+W {EM_DASH} leave",
            "map cmd+q no_op",
            "map cmd+w close_window",
            "map cmd+e close_os_window",
        )

        assert rows == [("Cmd + W", "leave"), ("Cmd + E", "close os window")]

    @pytest.mark.parametrize(
        "prose",
        [
            "# This line is explanatory prose about the next binding",
            "# Note: nothing here names a key",
            f"# a prose sentence that is far too long to be a key part {EM_DASH} but has a dash",
            "# Cmd+S - an ASCII hyphen is not the dash",
            "#",
            "##",
        ],
    )
    def test_a_prose_comment_does_not_describe_the_map_below_it(
        self, run_lua: RunLua, prose: str
    ) -> None:
        assert _rows(run_lua, prose, "map cmd+t launch_tab") == [("Cmd + T", "launch tab")]

    def test_only_the_first_line_of_a_comment_block_describes_the_maps(
        self, run_lua: RunLua
    ) -> None:
        first = _rows(
            run_lua,
            f"# Cmd+T {EM_DASH} first line",
            f"# Cmd+T {EM_DASH} second line",
            "map cmd+t new_tab",
        )
        prose_first = _rows(
            run_lua,
            "# prose that opens the block",
            f"# Cmd+T {EM_DASH} second line",
            "map cmd+t new_tab",
        )

        assert first == [("Cmd + T", "first line")]
        assert prose_first == [("Cmd + T", "new tab")]

    @pytest.mark.parametrize(
        "between",
        ["", "#: kitty documentation", "font_size 12", "   ", "kitty_mod ctrl"],
        ids=["blank line", "doc line", "other option", "spaces", "kitty_mod"],
    )
    def test_a_description_does_not_reach_across_a_break(
        self, run_lua: RunLua, between: str
    ) -> None:
        rows = _rows(run_lua, f"# Cmd+T {EM_DASH} described", between, "map cmd+t new_tab")

        assert rows == [("Cmd + T", "new tab")]

    def test_a_comment_after_the_break_describes_the_next_map(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            f"# Cmd+T {EM_DASH} first",
            "map cmd+t new_tab",
            "",
            f"# Cmd+W {EM_DASH} second",
            "map cmd+w close_tab",
        )

        assert rows == [("Cmd + T", "first"), ("Cmd + W", "second")]

    def test_a_description_with_a_sentence_end_or_parenthesis_is_cut_short(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(
            run_lua,
            f"# Cmd+T {EM_DASH} open a tab (at HOME). It then focuses it",
            "map cmd+t new_tab",
        )

        assert rows == [("Cmd + T", "open a tab")]


class TestCyrillicKeys:
    def test_a_cyrillic_key_is_dropped_when_a_latin_one_has_its_modifiers_and_action(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(
            run_lua,
            f"map cmd+{ES} copy_or_noop",
            "map --allow-fallback=shifted,ascii cmd+c copy_or_noop",
        )

        assert rows == [("Cmd + C", "copy or noop")]

    def test_the_latin_key_may_come_before_the_cyrillic_one(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, "map cmd+c copy_or_noop", f"map cmd+{ES} copy_or_noop")

        assert rows == [("Cmd + C", "copy or noop")]

    def test_a_group_left_empty_by_the_duplicates_is_dropped_only_when_nothing_else_is_in_it(
        self, run_lua: RunLua
    ) -> None:
        groups = _groups(
            run_lua,
            "\n".join(
                [
                    _heading("Russian"),
                    f"map cmd+{ES} copy_or_noop",
                    CLOSE,
                    _heading("Latin"),
                    "map cmd+c copy_or_noop",
                    CLOSE,
                ]
            )
            + "\n",
        )

        assert groups == [("Latin", [("Cmd + C", "copy or noop")])]

    def test_a_lone_cyrillic_key_is_kept(self, run_lua: RunLua) -> None:
        assert _rows(run_lua, "map ctrl+ф send_text all \\x01") == [
            ("Ctrl + ф", "send text all \\x01")
        ]

    def test_a_cyrillic_key_with_other_modifiers_than_the_latin_one_is_kept(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(run_lua, "map ctrl+c copy_or_noop", f"map cmd+{ES} copy_or_noop")

        assert rows == [("Ctrl + C / Cmd + " + ES, "copy or noop")]

    def test_a_cyrillic_key_with_another_action_than_the_latin_one_is_kept(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(run_lua, "map cmd+c copy_or_noop", f"map cmd+{ES} paste_from_clipboard")

        assert rows == [("Cmd + C", "copy or noop"), (f"Cmd + {ES}", "paste from clipboard")]
        assert CYRILLIC.search(rows[1][0])

    def test_a_non_ascii_symbol_key_is_not_mistaken_for_a_cyrillic_duplicate(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(run_lua, "map cmd+left prev", "map cmd+right next")

        assert rows == [("Cmd + ←", "prev"), ("Cmd + →", "next")]


class TestDigitRuns:
    @staticmethod
    def _digits(digits: range, template: str = "map cmd+{d} goto_tab {d}") -> list[str]:
        return [template.format(d=d) for d in digits]

    def test_nine_digit_maps_collapse_into_one_row(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *self._digits(range(1, 10)))

        assert rows == [(f"Cmd + 1{ELLIPSIS}9", f"goto tab 1{ELLIPSIS}9")]

    def test_three_digit_maps_collapse(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *self._digits(range(1, 4)))

        assert rows == [(f"Cmd + 1{ELLIPSIS}3", f"goto tab 1{ELLIPSIS}3")]

    def test_two_digit_maps_stay_apart(self, run_lua: RunLua) -> None:
        rows = _rows(run_lua, *self._digits(range(1, 3)))

        assert rows == [("Cmd + 1", "goto tab 1"), ("Cmd + 2", "goto tab 2")]

    def test_a_gap_in_the_digits_breaks_the_run(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua, "map cmd+1 goto_tab 1", "map cmd+2 goto_tab 2", "map cmd+4 goto_tab 4"
        )

        assert [key for key, _ in rows] == ["Cmd + 1", "Cmd + 2", "Cmd + 4"]

    def test_a_number_in_the_action_that_does_not_follow_the_digit_breaks_the_run(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(
            run_lua, "map cmd+1 goto_tab 1", "map cmd+2 goto_tab 2", "map cmd+3 goto_tab 4"
        )

        assert len(rows) == 3

    def test_a_different_modifier_breaks_the_run(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            "map cmd+1 goto_tab 1",
            "map cmd+2 goto_tab 2",
            "map alt+3 goto_tab 3",
            "map alt+4 goto_tab 4",
        )

        assert len(rows) == 4

    def test_a_different_action_stem_breaks_the_run(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            "map cmd+1 goto_tab 1",
            "map cmd+2 goto_tab 2",
            "map cmd+3 move_tab 3",
        )

        assert len(rows) == 3

    def test_an_action_that_does_not_end_in_a_number_is_never_collapsed(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(run_lua, "map cmd+1 first", "map cmd+2 second", "map cmd+3 third")

        assert len(rows) == 3

    def test_a_run_inside_other_maps_collapses_alone(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            "map cmd+t new_tab",
            *self._digits(range(1, 6)),
            "map cmd+w close_tab",
        )

        assert rows == [
            ("Cmd + T", "new tab"),
            (f"Cmd + 1{ELLIPSIS}5", f"goto tab 1{ELLIPSIS}5"),
            ("Cmd + W", "close tab"),
        ]

    def test_a_second_run_with_other_modifiers_collapses_on_its_own(self, run_lua: RunLua) -> None:
        rows = _rows(
            run_lua,
            *self._digits(range(1, 4)),
            *self._digits(range(1, 4), "map shift+cmd+{d} move_tab {d}"),
        )

        assert rows == [
            (f"Cmd + 1{ELLIPSIS}3", f"goto tab 1{ELLIPSIS}3"),
            (f"Shift + Cmd + 1{ELLIPSIS}3", f"move tab 1{ELLIPSIS}3"),
        ]

    def test_a_digit_key_whose_number_is_a_font_size_does_not_collapse_with_its_neighbours(
        self, run_lua: RunLua
    ) -> None:
        rows = _rows(
            run_lua, "map cmd+0 change_font_size all 0", "map cmd+1 change_font_size all 1"
        )

        assert len(rows) == 2


class TestRobustness:
    @pytest.mark.parametrize("value", [None, 5, True, [], {}], ids=repr)
    def test_input_that_is_not_text_gives_an_error_and_no_groups(
        self, run_lua: RunLua, value: JsonValue
    ) -> None:
        built = _built(run_lua, value)

        assert built["groups"] == []
        assert built["error"] == "kitty.conf could not be read."

    @pytest.mark.parametrize("text", ["", "\n", "\n\n\n", "   ", "\t"])
    def test_a_text_without_content_gives_no_groups_and_no_error(
        self, run_lua: RunLua, text: str
    ) -> None:
        assert _built(run_lua, text) == {"groups": []}

    def test_a_text_with_no_final_newline_still_reads_its_last_line(self, run_lua: RunLua) -> None:
        assert _groups(run_lua, "map cmd+t new_tab") == [("Other", [("Cmd + T", "new tab")])]

    def test_windows_line_endings_read_like_unix_ones(self, run_lua: RunLua) -> None:
        text = "\n".join(
            [
                "kitty_mod cmd",
                _heading(f"Keybindings {EM_DASH} Tabs"),
                f"# Cmd+T {EM_DASH} new tab here",
                "map kitty_mod+t new_tab",
                "#: doc",
                CLOSE,
                "",
            ]
        )

        assert _groups(run_lua, text.replace("\n", "\r\n")) == _groups(run_lua, text)
        assert _groups(run_lua, text) == [("Tabs", [("Cmd + T", "new tab here")])]

    def test_old_mac_line_endings_do_not_raise(self, run_lua: RunLua) -> None:
        built = _built(run_lua, "map cmd+t new_tab\rmap cmd+w close_tab\r")

        assert "error" not in built

    @pytest.mark.parametrize(
        "text",
        [
            "\x00" * 50,
            "\xff\xfe" * 20,
            "map " * 1000,
            "map cmd+t " + "x" * 100_000,
            "#: " + "{" * 1000 + "{{{",
            "{{{" * 100,
            CLOSE * 100,
            "map >>>>>>> a\n",
            "map +++ a\n",
            "map ++ a\n",
            "map cmd+ a\n",
            "map +cmd a\n",
            "map 0x a\n",
            "map 0xZZ a\n",
            "map " + "ctrl+" * 1000 + "a b\n",
            "map a>" * 1000,
            f"# {EM_DASH} {EM_DASH} {EM_DASH}\nmap a b\n",
            "map --mode\n" * 100,
            "map --when-focus-on --mode --new-mode\n",
        ],
        ids=repr,
    )
    def test_garbage_never_raises(self, run_lua: RunLua, text: str) -> None:
        built = _built(run_lua, text)

        assert "error" not in built
        assert isinstance(built["groups"], list)

    def test_many_lines_are_read_in_one_pass(self, run_lua: RunLua) -> None:
        text = "".join(f"map ctrl+f{n % 20 + 1} action_{n}\n" for n in range(5000))

        built = _built(run_lua, text)

        assert "error" not in built
        (group,) = _items(built["groups"])
        assert len(_items(_doc(group)["rows"])) == 5000


class TestTheDeployedKittyConf:
    TEXT: Final = KITTY_CONF.read_text(encoding="utf-8")

    def test_the_file_parses_without_an_error_and_every_group_has_a_row(
        self, run_lua: RunLua
    ) -> None:
        built = _built(run_lua, self.TEXT)

        assert "error" not in built
        groups = _items(built["groups"])
        assert groups
        for group in groups:
            title = _text(_doc(group)["title"])
            rows = _items(_doc(group)["rows"])
            assert title.strip(), group
            assert rows, f"group {title!r} has no rows"
            for row in rows:
                assert _text(_doc(row)["key_text"]).strip(), row
                assert _text(_doc(row)["action"]).strip(), row

    def test_every_prefix_of_the_file_parses_without_raising(self, run_lua: RunLua) -> None:
        script = (
            f"{PRELUDE}"
            "local failures = {}\n"
            "local lines = {}\n"
            'for line in (DATA.text .. "\\n"):gmatch("([^\\n]*)\\n") do\n'
            "  lines[#lines + 1] = line\n"
            "end\n"
            "for n = 0, #lines do\n"
            '  local built = m.build(table.concat(lines, "\\n", 1, n))\n'
            "  if built.error ~= nil or type(built.groups) ~= 'table' then\n"
            "    failures[#failures + 1] = n\n"
            "  end\n"
            "end\n"
            "print(encode(failures))\n"
        )

        failures = run_lua(script, {"root": str(HAMMERSPOON), "text": self.TEXT})

        assert failures == []

    def test_the_headings_of_the_file_become_groups_without_the_keybindings_prefix(
        self, run_lua: RunLua
    ) -> None:
        titles = [title for title, _ in _groups(run_lua, self.TEXT)]
        headings = re.findall(r"^#:\s*(.*?)\s*\{\{\{\s*$", self.TEXT, re.MULTILINE)

        assert "Splits" in titles
        assert "Tabs" in titles
        assert not any(title.startswith("Keybindings") for title in titles)
        assert all(
            title in [re.sub(r"^Keybindings\s*—\s*", "", heading) for heading in headings]
            or title == "Other"
            for title in titles
        )

    def test_a_cyrillic_duplicate_of_a_clipboard_key_is_not_listed_beside_its_latin_key(
        self, run_lua: RunLua
    ) -> None:
        rows = [row for _, rows in _groups(run_lua, self.TEXT) for row in rows]
        keys = [key for key, _ in rows]

        for latin in ("Cmd + C", "Cmd + V", "Cmd + X"):
            assert keys.count(latin) == 1
        for cyrillic in (f"Cmd + {ES}", "Cmd + м", "Cmd + ч"):
            assert cyrillic not in keys

    def test_a_cyrillic_key_with_no_latin_twin_is_kept(self, run_lua: RunLua) -> None:
        keys = [key for _, rows in _groups(run_lua, self.TEXT) for key, _ in rows]

        assert "Ctrl + ф" in keys

    def test_the_tab_digits_collapse_and_the_no_op_map_is_left_out(self, run_lua: RunLua) -> None:
        rows = [row for _, rows in _groups(run_lua, self.TEXT) for row in rows]

        assert (f"Cmd + 1{ELLIPSIS}9", f"goto tab 1{ELLIPSIS}9") in rows
        assert not any(action.startswith("no op") for _, action in rows)
        assert json.dumps(rows).count("0x") == 0
