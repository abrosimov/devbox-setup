"""Behaviour of keys_help_menus, the app part of the Hammerspoon keys help.

The module is plain Lua with no hs.* calls, so it runs under the `lua` interpreters that
tests/deploy/conftest.py finds: the menu tree of an app (the shape hs.application:getMenuItems
returns) and the glyph table go in, groups of shortcut rows, HTML and the verdicts on cached
records come out as JSON. The hs side (when it fetches, what it caches) is tested in
test_keys_help_lua.py.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final, Protocol

import pytest

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None
type Doc = dict[str, JsonValue]


class RunLua(Protocol):
    def __call__(self, script: str, data: JsonValue = None, /) -> JsonValue: ...


HAMMERSPOON: Final = Path(__file__).resolve().parents[2] / "roles/devbox/files/.hammerspoon"

SUBMENU: Final = f" {chr(0x203A)} "
ELLIPSIS: Final = "…"
ENTER: Final = "↩"
LEFT: Final = "←"
GLYPHS: Final[list[JsonValue]] = [[36, ENTER], [100, LEFT], [7, ""], [8, 5]]
CMD: Final[list[JsonValue]] = ["cmd"]

PRELUDE: Final = """
package.path = DATA.root .. "/?.lua"
package.cpath = ""
local m = require("modules.keys_help_menus")
local function glyph_table(list)
  local glyphs = {}
  for _, pair in ipairs(list) do glyphs[pair[1]] = pair[2] end
  return glyphs
end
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


def _item(
    title: str | None = None,
    char: str | None = None,
    *,
    mods: JsonValue = None,
    glyph: JsonValue = None,
    enabled: bool | None = None,
) -> Doc:
    return {
        "AXTitle": title,
        "AXMenuItemCmdChar": char,
        "AXMenuItemCmdModifiers": mods,
        "AXMenuItemCmdGlyph": glyph,
        "AXEnabled": enabled,
    }


def _menu(title: str | None, *items: JsonValue) -> Doc:
    children: list[JsonValue] = [*items]
    return {"AXTitle": title, "AXChildren": [children]}


def _tree(*menus: JsonValue) -> list[JsonValue]:
    return [*menus]


def _save() -> Doc:
    return _item("Save", "S", mods=CMD)


def _shortcut(run_lua: RunLua, item: JsonValue, glyphs: list[JsonValue] | None = None) -> JsonValue:
    if glyphs is None:
        return _eval(run_lua, "m.shortcut(DATA.item)", item=item)
    return _eval(
        run_lua, "m.shortcut(DATA.item, glyph_table(DATA.glyphs))", item=item, glyphs=glyphs
    )


def _groups(run_lua: RunLua, tree: JsonValue) -> list[JsonValue]:
    result = _eval(
        run_lua, "m.groups(DATA.tree, glyph_table(DATA.glyphs))", tree=tree, glyphs=GLYPHS
    )
    return _items(result)


def _row(key_text: str, action: str) -> Doc:
    return {"key_text": key_text, "action": action}


def _group(title: str, *rows: Doc) -> Doc:
    members: list[JsonValue] = [*rows]
    return {"title": title, "rows": members}


def _html(run_lua: RunLua, section: JsonValue) -> str:
    return _text(_eval(run_lua, "m.html(DATA.section)", section=section))


class TestShortcut:
    @pytest.mark.parametrize(
        ("modifiers", "expected"),
        [
            (["cmd", "shift", "alt", "ctrl"], "Ctrl + Opt + Shift + Cmd + S"),
            (["ctrl", "alt", "shift", "cmd"], "Ctrl + Opt + Shift + Cmd + S"),
            (["shift", "cmd"], "Shift + Cmd + S"),
            (["cmd", "ctrl"], "Ctrl + Cmd + S"),
            (["ctrl"], "Ctrl + S"),
            (["alt"], "Opt + S"),
            (["shift"], "Shift + S"),
            (["cmd"], "Cmd + S"),
            (["CMD", "Shift", "ALT"], "Opt + Shift + Cmd + S"),
            (["cmd", "cmd", "CMD"], "Cmd + S"),
            ([], "S"),
        ],
    )
    def test_modifiers_are_named_and_ordered_ctrl_opt_shift_cmd(
        self, run_lua: RunLua, modifiers: list[JsonValue], expected: str
    ) -> None:
        item = _item("Save", "S", mods=modifiers)

        assert _shortcut(run_lua, item, GLYPHS) == expected

    @pytest.mark.parametrize(
        ("modifiers", "expected"),
        [
            (["fn", "cmd"], "Cmd + fn + S"),
            (["x", "fn", "cmd"], "Cmd + x + fn + S"),
            (["fn", "FN", "Fn"], "fn + S"),
            (["fn"], "fn + S"),
        ],
    )
    def test_a_modifier_this_table_does_not_know_follows_the_known_ones_as_written(
        self, run_lua: RunLua, modifiers: list[JsonValue], expected: str
    ) -> None:
        item = _item("Save", "S", mods=modifiers)

        assert _shortcut(run_lua, item, GLYPHS) == expected

    @pytest.mark.parametrize(
        "modifiers",
        [None, "cmd", 7, True, [1, True, ["cmd"]]],
        ids=["absent", "a string", "a number", "a bool", "entries that are not names"],
    )
    def test_modifiers_that_are_not_a_list_of_names_count_as_none(
        self, run_lua: RunLua, modifiers: JsonValue
    ) -> None:
        item = _item("Save", "S", mods=modifiers)

        assert _shortcut(run_lua, item, GLYPHS) == "S"

    def test_names_among_entries_that_are_not_names_are_still_used(self, run_lua: RunLua) -> None:
        item = _item("Save", "S", mods=[1, True, "cmd"])

        assert _shortcut(run_lua, item, GLYPHS) == "Cmd + S"

    def test_the_space_character_reads_as_space(self, run_lua: RunLua) -> None:
        item = _item("Show Completions", " ", mods=["ctrl"])

        assert _shortcut(run_lua, item, GLYPHS) == "Ctrl + Space"

    def test_a_key_with_no_modifiers_is_the_bare_key(self, run_lua: RunLua) -> None:
        assert _shortcut(run_lua, _item("Go", "g"), GLYPHS) == "g"

    def test_the_character_wins_over_the_glyph(self, run_lua: RunLua) -> None:
        item = _item("New Line", "A", mods=CMD, glyph=36)

        assert _shortcut(run_lua, item, GLYPHS) == "Cmd + A"

    @pytest.mark.parametrize("char", [None, ""], ids=["no character", "empty character"])
    def test_without_a_character_the_glyph_table_names_the_key(
        self, run_lua: RunLua, char: str | None
    ) -> None:
        item = _item("New Line", char, mods=CMD, glyph=36)

        assert _shortcut(run_lua, item, GLYPHS) == f"Cmd + {ENTER}"

    @pytest.mark.parametrize(
        "item",
        [
            _item("Save"),
            _item("Save", ""),
            _item("Save", None, mods=CMD),
            _item("Save", None, glyph=999),
            _item("Save", "", glyph=999),
            _item("Save", None, glyph="36"),
            _item("Save", None, glyph=7),
            _item("Save", None, glyph=8),
            _item("Save", None, glyph=True),
            _item("Save", "", mods=CMD),
        ],
        ids=[
            "no key at all",
            "empty character only",
            "modifiers only",
            "unknown glyph",
            "empty character and unknown glyph",
            "glyph given as text",
            "glyph with an empty name",
            "glyph with a name that is not text",
            "glyph that is a bool",
            "empty character with modifiers",
        ],
    )
    def test_an_item_whose_key_cannot_be_named_has_no_shortcut(
        self, run_lua: RunLua, item: Doc
    ) -> None:
        assert _shortcut(run_lua, item, GLYPHS) is None

    def test_a_glyph_without_a_glyph_table_has_no_shortcut(self, run_lua: RunLua) -> None:
        assert _shortcut(run_lua, _item("New Line", None, mods=CMD, glyph=36)) is None

    def test_a_character_needs_no_glyph_table(self, run_lua: RunLua) -> None:
        assert _shortcut(run_lua, _save()) == "Cmd + S"

    @pytest.mark.parametrize("item", [None, "Save", 42, True])
    def test_a_value_that_is_not_an_item_has_no_shortcut(
        self, run_lua: RunLua, item: JsonValue
    ) -> None:
        assert _shortcut(run_lua, item, GLYPHS) is None

    def test_a_character_that_is_not_text_is_not_a_key(self, run_lua: RunLua) -> None:
        item: Doc = {"AXTitle": "Save", "AXMenuItemCmdChar": 5, "AXMenuItemCmdModifiers": CMD}

        assert _shortcut(run_lua, item, GLYPHS) is None


class TestGroups:
    def test_there_is_one_group_per_top_level_menu_in_menu_bar_order(self, run_lua: RunLua) -> None:
        tree = _tree(
            _menu("File", _save(), _item("Close", "W", mods=CMD)),
            _menu("Edit", _item("Undo", "Z", mods=CMD)),
        )

        assert _groups(run_lua, tree) == [
            _group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")),
            _group("Edit", _row("Cmd + Z", "Undo")),
        ]

    def test_menus_without_a_shortcut_are_dropped_and_the_rest_keep_their_order(
        self, run_lua: RunLua
    ) -> None:
        tree = _tree(
            _menu("Apple", _item("About")),
            _menu("File", _save()),
            _menu("Edit", _item("Cut")),
            _menu("View", _item("Zoom", "+", mods=CMD)),
            _menu("Help"),
        )

        assert _groups(run_lua, tree) == [
            _group("File", _row("Cmd + S", "Save")),
            _group("View", _row("Cmd + +", "Zoom")),
        ]

    def test_two_menus_with_the_same_title_stay_two_groups(self, run_lua: RunLua) -> None:
        tree = _tree(_menu("File", _save()), _menu("File", _item("Close", "W", mods=CMD)))

        assert [_doc(group)["title"] for group in _groups(run_lua, tree)] == ["File", "File"]

    def test_an_item_without_a_shortcut_is_left_out_of_its_group(self, run_lua: RunLua) -> None:
        tree = _tree(_menu("File", _item("New"), _save(), _item("Quit")))

        assert _groups(run_lua, tree) == [_group("File", _row("Cmd + S", "Save"))]

    @pytest.mark.parametrize(
        "separator",
        [
            {},
            {"AXTitle": ""},
            {"AXTitle": "", "AXMenuItemCmdChar": "X", "AXMenuItemCmdModifiers": CMD},
            {"AXMenuItemCmdChar": "X", "AXMenuItemCmdModifiers": CMD},
            {"AXTitle": 5, "AXMenuItemCmdChar": "X", "AXMenuItemCmdModifiers": CMD},
            {"AXTitle": True, "AXMenuItemCmdChar": "X"},
        ],
        ids=[
            "bare separator",
            "empty title",
            "empty title with a key",
            "no title with a key",
            "title that is a number",
            "title that is a bool",
        ],
    )
    def test_separators_and_untitled_items_are_skipped(
        self, run_lua: RunLua, separator: Doc
    ) -> None:
        tree = _tree(_menu("File", separator, _save(), separator))

        assert _groups(run_lua, tree) == [_group("File", _row("Cmd + S", "Save"))]

    def test_a_disabled_item_keeps_its_row_because_its_shortcut_still_exists(
        self, run_lua: RunLua
    ) -> None:
        tree = _tree(_menu("Edit", _item("Paste", "V", mods=CMD, enabled=False)))

        assert _groups(run_lua, tree) == [_group("Edit", _row("Cmd + V", "Paste"))]

    def test_an_item_with_a_glyph_key_is_a_row_when_the_glyph_has_a_name(
        self, run_lua: RunLua
    ) -> None:
        tree = _tree(
            _menu("Edit", _item("New Line", glyph=36, mods=CMD), _item("Unknown", glyph=999)),
        )

        assert _groups(run_lua, tree) == [_group("Edit", _row(f"Cmd + {ENTER}", "New Line"))]

    def test_a_submenu_prefixes_the_title_of_each_item_under_it(self, run_lua: RunLua) -> None:
        tree = _tree(
            _menu(
                "File",
                _menu("Share", _item("Mail", "M", mods=CMD)),
                _save(),
            ),
        )

        assert _groups(run_lua, tree) == [
            _group("File", _row("Cmd + M", f"Share{SUBMENU}Mail"), _row("Cmd + S", "Save")),
        ]

    def test_submenus_nest_their_prefixes(self, run_lua: RunLua) -> None:
        tree = _tree(
            _menu("File", _menu("Share", _menu("Social", _item("Post", "P", mods=CMD)))),
        )

        assert _groups(run_lua, tree) == [
            _group("File", _row("Cmd + P", f"Share{SUBMENU}Social{SUBMENU}Post")),
        ]

    @pytest.mark.parametrize("title", [None, ""], ids=["no title", "empty title"])
    def test_an_untitled_submenu_adds_no_prefix(self, run_lua: RunLua, title: str | None) -> None:
        tree = _tree(_menu("File", _menu(title, _item("Mail", "M", mods=CMD))))

        assert _groups(run_lua, tree) == [_group("File", _row("Cmd + M", "Mail"))]

    def test_a_submenu_item_is_not_a_row_even_when_it_carries_a_key(self, run_lua: RunLua) -> None:
        parent: Doc = {**_menu("Share", _item("Mail", "M", mods=CMD)), "AXMenuItemCmdChar": "H"}
        tree = _tree(_menu("File", parent))

        assert _groups(run_lua, tree) == [_group("File", _row("Cmd + M", f"Share{SUBMENU}Mail"))]

    def test_an_empty_submenu_adds_nothing(self, run_lua: RunLua) -> None:
        tree = _tree(_menu("File", _menu("Share"), _save()))

        assert _groups(run_lua, tree) == [_group("File", _row("Cmd + S", "Save"))]

    def test_the_same_key_and_action_twice_in_a_menu_is_one_row(self, run_lua: RunLua) -> None:
        tree = _tree(_menu("File", _save(), _item("Close", "W", mods=CMD), _save()))

        assert _groups(run_lua, tree) == [
            _group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")),
        ]

    def test_the_same_action_under_another_key_and_the_same_key_for_another_action_are_kept(
        self, run_lua: RunLua
    ) -> None:
        tree = _tree(
            _menu(
                "File",
                _save(),
                _item("Save", "S", mods=["cmd", "shift"]),
                _item("Save As", "S", mods=CMD),
            ),
        )

        assert _groups(run_lua, tree) == [
            _group(
                "File",
                _row("Cmd + S", "Save"),
                _row("Shift + Cmd + S", "Save"),
                _row("Cmd + S", "Save As"),
            ),
        ]

    def test_a_row_repeated_in_another_top_level_menu_stays_in_both(self, run_lua: RunLua) -> None:
        tree = _tree(_menu("File", _save()), _menu("Window", _save()))

        assert _groups(run_lua, tree) == [
            _group("File", _row("Cmd + S", "Save")),
            _group("Window", _row("Cmd + S", "Save")),
        ]

    def test_the_same_path_and_key_twice_in_a_submenu_is_one_row(self, run_lua: RunLua) -> None:
        mail = _item("Mail", "M", mods=CMD)
        tree = _tree(_menu("File", _menu("Share", mail, mail)))

        assert _groups(run_lua, tree) == [_group("File", _row("Cmd + M", f"Share{SUBMENU}Mail"))]

    @pytest.mark.parametrize("title", [None, ""], ids=["no title", "empty title"])
    def test_an_untitled_top_level_menu_is_called_menu(
        self, run_lua: RunLua, title: str | None
    ) -> None:
        tree = _tree(_menu(title, _save()))

        assert _groups(run_lua, tree) == [_group("Menu", _row("Cmd + S", "Save"))]

    @pytest.mark.parametrize("tree", [None, "menus", 42, True, [], {}], ids=str)
    def test_a_tree_that_is_not_a_list_of_menus_has_no_groups(
        self, run_lua: RunLua, tree: JsonValue
    ) -> None:
        assert _groups(run_lua, tree) == []

    @pytest.mark.parametrize(
        "broken",
        [
            "junk",
            5,
            True,
            {},
            {"AXTitle": "NoChildren"},
            {"AXTitle": "Text", "AXChildren": "x"},
            {"AXTitle": "Empty", "AXChildren": []},
            {"AXTitle": "Flat", "AXChildren": ["x"]},
            {"AXTitle": "Number", "AXChildren": [5]},
            {"AXTitle": "Keyed", "AXChildren": [{"AXTitle": "Save"}]},
        ],
        ids=str,
    )
    def test_a_malformed_menu_is_ignored_and_its_neighbours_are_kept(
        self, run_lua: RunLua, broken: JsonValue
    ) -> None:
        tree = _tree(broken, _menu("File", _save()), broken)

        assert _groups(run_lua, tree) == [_group("File", _row("Cmd + S", "Save"))]

    def test_entries_that_are_not_items_inside_a_menu_are_ignored(self, run_lua: RunLua) -> None:
        tree = _tree(
            _menu("File", "junk", 5, 7.5, _save(), {"AXTitle": "Broken", "AXChildren": "x"})
        )

        assert _groups(run_lua, tree) == [_group("File", _row("Cmd + S", "Save"))]

    def test_without_a_glyph_table_character_keys_still_show_and_glyph_keys_are_skipped(
        self, run_lua: RunLua
    ) -> None:
        tree = _tree(_menu("Edit", _item("New Line", glyph=36, mods=CMD), _save()))

        result = _eval(run_lua, "m.groups(DATA.tree, nil)", tree=tree)

        assert result == [_group("Edit", _row("Cmd + S", "Save"))]

    def test_an_empty_tree_has_no_groups_and_a_list_is_returned(self, run_lua: RunLua) -> None:
        assert _eval(run_lua, "m.groups(nil)") == []


class TestHtml:
    def test_a_section_with_groups_is_a_header_and_one_main_of_sections(
        self, run_lua: RunLua
    ) -> None:
        section: Doc = {
            "app": "Editor",
            "groups": [
                _group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")),
                _group("Edit", _row("Cmd + Z", "Undo")),
            ],
        }

        assert _html(run_lua, section) == (
            "<header><h1>Editor</h1></header><main>"
            '<section><h2>File</h2><table><tr><td class="key">Cmd + S</td>'
            '<td class="action">Save</td></tr><tr><td class="key">Cmd + W</td>'
            '<td class="action">Close</td></tr></table></section>'
            '<section><h2>Edit</h2><table><tr><td class="key">Cmd + Z</td>'
            '<td class="action">Undo</td></tr></table></section></main>'
        )

    def test_the_app_name_titles_keys_and_actions_are_escaped(self, run_lua: RunLua) -> None:
        section: Doc = {
            "app": "<b>Ed&itor</b>",
            "groups": [_group("<script>", _row("Cmd + <", "\"quoted\" & 'single'"))],
        }

        page = _html(run_lua, section)

        assert "<h1>&lt;b&gt;Ed&amp;itor&lt;/b&gt;</h1>" in page
        assert "<h2>&lt;script&gt;</h2>" in page
        assert '<td class="key">Cmd + &lt;</td>' in page
        assert "&quot;quoted&quot; &amp; &#39;single&#39;" in page
        assert "<script" not in page
        assert "<b>" not in page

    @pytest.mark.parametrize("app", [None, "", 5, True, ["x"]], ids=str)
    def test_an_app_without_a_usable_name_is_the_frontmost_app(
        self, run_lua: RunLua, app: JsonValue
    ) -> None:
        section: Doc = {"app": app, "message": "m"}

        assert "<h1>Frontmost app</h1>" in _html(run_lua, section)

    def test_loading_names_the_app_and_says_the_menus_are_loading(self, run_lua: RunLua) -> None:
        assert _eval(run_lua, "m.loading(DATA.app)", app="Editor") == {
            "app": "Editor",
            "message": f"Loading menu shortcuts{ELLIPSIS}",
        }

    def test_the_loading_page_has_the_note_and_no_groups(self, run_lua: RunLua) -> None:
        page = _text(_eval(run_lua, "m.html(m.loading(DATA.app))", app="Edit<or"))

        assert page == (
            "<header><h1>Edit&lt;or</h1></header>"
            f'<p class="note">Loading menu shortcuts{ELLIPSIS}</p>'
        )

    @pytest.mark.parametrize(
        ("reason", "message"),
        [
            ("the app did not answer", "Cannot read the menus: the app did not answer"),
            (None, "Cannot read the menus"),
            ("", "Cannot read the menus"),
            (5, "Cannot read the menus"),
            (True, "Cannot read the menus"),
        ],
    )
    def test_failed_gives_the_reason_when_there_is_one(
        self, run_lua: RunLua, reason: JsonValue, message: str
    ) -> None:
        result = _eval(run_lua, "m.failed(DATA.app, DATA.reason)", app="Editor", reason=reason)

        assert result == {"app": "Editor", "message": message}

    def test_failed_without_an_app_has_no_app_name(self, run_lua: RunLua) -> None:
        result = _eval(run_lua, "m.failed(nil, 'boom')")

        assert result == {"message": "Cannot read the menus: boom"}
        assert "<h1>Frontmost app</h1>" in _html(run_lua, _doc(result))

    def test_the_reason_of_a_failure_is_escaped_on_the_page(self, run_lua: RunLua) -> None:
        page = _text(
            _eval(run_lua, "m.html(m.failed(DATA.app, DATA.reason))", app="E", reason="<b>&'")
        )

        assert page == (
            "<header><h1>E</h1></header>"
            '<p class="note">Cannot read the menus: &lt;b&gt;&amp;&#39;</p>'
        )

    @pytest.mark.parametrize(
        "groups",
        [None, [], "none", 5, True],
        ids=["absent", "empty", "text", "number", "bool"],
    )
    def test_a_section_without_groups_says_there_are_no_menu_shortcuts_and_has_no_main(
        self, run_lua: RunLua, groups: JsonValue
    ) -> None:
        section: Doc = {"app": "Editor", "groups": groups}

        page = _html(run_lua, section)

        assert page == '<header><h1>Editor</h1></header><p class="note">No menu shortcuts.</p>'
        assert "<main>" not in page

    @pytest.mark.parametrize("section", [None, "text", 42, True], ids=str)
    def test_a_section_that_is_not_a_table_has_nothing_to_show(
        self, run_lua: RunLua, section: JsonValue
    ) -> None:
        page = _html(run_lua, section)

        assert page == '<header><h1>Frontmost app</h1></header><p class="note">No app to show.</p>'

    def test_a_message_wins_over_groups(self, run_lua: RunLua) -> None:
        section: Doc = {
            "app": "Editor",
            "message": "Busy",
            "groups": [_group("File", _row("Cmd + S", "Save"))],
        }

        page = _html(run_lua, section)

        assert '<p class="note">Busy</p>' in page
        assert "<main>" not in page
        assert "Save" not in page

    @pytest.mark.parametrize("message", ["", 5, True, ["x"]], ids=str)
    def test_a_message_that_is_not_text_does_not_hide_the_groups(
        self, run_lua: RunLua, message: JsonValue
    ) -> None:
        section: Doc = {
            "app": "Editor",
            "message": message,
            "groups": [_group("File", _row("Cmd + S", "Save"))],
        }

        page = _html(run_lua, section)

        assert "<main>" in page
        assert '<td class="action">Save</td>' in page
        assert "note" not in page

    def test_only_a_section_with_groups_has_a_main(self, run_lua: RunLua) -> None:
        with_groups: Doc = {"app": "E", "groups": [_group("File", _row("Cmd + S", "Save"))]}
        without_groups: Doc = {"app": "E", "groups": []}
        loading = _doc(_eval(run_lua, "m.loading('E')"))

        assert _html(run_lua, with_groups).count("<main>") == 1
        assert "<main>" not in _html(run_lua, without_groups)
        assert "<main>" not in _html(run_lua, loading)


def _record(**changes: JsonValue) -> Doc:
    record: Doc = {
        "format": 1,
        "bundle_id": "com.example.Editor",
        "version": "1.0 (100)",
        "app": "Editor",
        "fetched_at": 1000,
        "groups": [_group("File", _row("Cmd + S", "Save"))],
    }
    return {**record, **changes}


def _usable(
    run_lua: RunLua,
    record: JsonValue,
    bundle_id: str = "com.example.Editor",
    version: str | None = "1.0 (100)",
) -> JsonValue:
    return _eval(
        run_lua,
        "m.usable(DATA.record, DATA.bundle, DATA.version)",
        record=record,
        bundle=bundle_id,
        version=version,
    )


class TestRecord:
    def test_a_record_holds_what_the_cache_needs_in_the_current_format(
        self, run_lua: RunLua
    ) -> None:
        groups: list[JsonValue] = [_group("File", _row("Cmd + S", "Save"))]

        result = _eval(
            run_lua,
            "m.record(DATA.bundle, DATA.version, DATA.app, DATA.groups, DATA.now)",
            bundle="com.example.Editor",
            version="1.0 (100)",
            app="Editor",
            groups=groups,
            now=1000,
        )

        assert result == _record()
        assert _eval(run_lua, "m.CACHE_FORMAT") == 1

    def test_a_record_without_a_version_has_no_version_key(self, run_lua: RunLua) -> None:
        result = _doc(
            _eval(
                run_lua,
                "m.record(DATA.bundle, nil, DATA.app, DATA.groups, DATA.now)",
                bundle="b",
                app="A",
                groups=[],
                now=5,
            )
        )

        assert "version" not in result
        assert result["groups"] == []

    def test_a_record_that_was_just_made_is_usable_for_its_own_bundle_and_version(
        self, run_lua: RunLua
    ) -> None:
        result = _eval(
            run_lua,
            "m.usable(m.record('b', '1', 'A', {}, 5), 'b', '1')",
        )

        assert result is True


class TestUsable:
    def test_a_well_formed_record_of_this_bundle_and_version_is_usable(
        self, run_lua: RunLua
    ) -> None:
        assert _usable(run_lua, _record()) is True

    def test_a_record_of_an_app_without_a_version_is_usable_for_that_app(
        self, run_lua: RunLua
    ) -> None:
        assert _usable(run_lua, _record(version=None), version=None) is True

    @pytest.mark.parametrize(
        "groups",
        [[], [_group("File")], [_group("File", _row("Cmd + S", "Save")), _group("Edit")]],
        ids=["no groups", "a group without rows", "a group with rows and one without"],
    )
    def test_empty_groups_and_empty_rows_are_valid(
        self, run_lua: RunLua, groups: JsonValue
    ) -> None:
        assert _usable(run_lua, _record(groups=groups)) is True

    @pytest.mark.parametrize("fetched_at", [0, 1.5, 1000], ids=str)
    def test_any_number_is_a_fetch_time(self, run_lua: RunLua, fetched_at: float) -> None:
        assert _usable(run_lua, _record(fetched_at=fetched_at)) is True

    @pytest.mark.parametrize(
        ("record", "bundle_id", "version"),
        [
            (_record(), "com.example.Other", "1.0 (100)"),
            (_record(), "com.example.editor", "1.0 (100)"),
            (_record(bundle_id="com.example"), "com.example.Editor", "1.0 (100)"),
            (_record(bundle_id=None), "com.example.Editor", "1.0 (100)"),
            (_record(bundle_id=5), "com.example.Editor", "1.0 (100)"),
            (_record(), "com.example.Editor", "2.0"),
            (_record(), "com.example.Editor", None),
            (_record(version=None), "com.example.Editor", "1.0 (100)"),
            (_record(version="1.0"), "com.example.Editor", "1.0 (100)"),
            (_record(version=100), "com.example.Editor", "100"),
        ],
        ids=[
            "other bundle",
            "bundle in another case",
            "record bundle is a prefix",
            "record without a bundle",
            "bundle that is a number",
            "other version",
            "version wanted but record has one",
            "record has none but one is wanted",
            "record version is a prefix",
            "version that is a number",
        ],
    )
    def test_a_record_of_another_bundle_or_version_is_not_usable(
        self, run_lua: RunLua, record: Doc, bundle_id: str, version: str | None
    ) -> None:
        assert _usable(run_lua, record, bundle_id, version) is False

    @pytest.mark.parametrize(
        "changes",
        [
            {"format": 2},
            {"format": 0},
            {"format": "1"},
            {"format": None},
            {"fetched_at": "1000"},
            {"fetched_at": None},
            {"fetched_at": True},
            {"groups": None},
            {"groups": "File"},
            {"groups": 5},
            {"groups": ["File"]},
            {"groups": [5]},
            {"groups": [{"rows": []}]},
            {"groups": [{"title": 5, "rows": []}]},
            {"groups": [{"title": "File"}]},
            {"groups": [{"title": "File", "rows": "Save"}]},
            {"groups": [{"title": "File", "rows": ["Save"]}]},
            {"groups": [{"title": "File", "rows": [{"action": "Save"}]}]},
            {"groups": [{"title": "File", "rows": [{"key_text": 5, "action": "Save"}]}]},
            {"groups": [{"title": "File", "rows": [{"key_text": "Cmd + S"}]}]},
            {"groups": [{"title": "File", "rows": [{"key_text": "Cmd + S", "action": 5}]}]},
            {"groups": [_group("File", _row("Cmd + S", "Save")), {"title": "Edit"}]},
            {"groups": [_group("File", _row("Cmd + S", "Save"), {"key_text": "x"})]},
        ],
        ids=str,
    )
    def test_a_record_of_the_wrong_shape_is_not_usable(self, run_lua: RunLua, changes: Doc) -> None:
        assert _usable(run_lua, _record(**changes)) is False

    @pytest.mark.parametrize("record", [None, "text", 42, True], ids=str)
    def test_a_value_that_is_not_a_table_is_not_usable(
        self, run_lua: RunLua, record: JsonValue
    ) -> None:
        assert _usable(run_lua, record) is False


class TestDue:
    @pytest.mark.parametrize(
        ("now", "expected"),
        [
            (1000, False),
            (1001, False),
            (1599, False),
            (1600, True),
            (1601, True),
            (999, True),
            (0, True),
        ],
        ids=[
            "just fetched",
            "a second later",
            "one second inside the interval",
            "exactly the interval",
            "one past it",
            "clock one second back",
            "clock far back",
        ],
    )
    def test_a_record_is_due_at_the_interval_or_when_the_clock_went_back(
        self, run_lua: RunLua, now: int, *, expected: bool
    ) -> None:
        result = _eval(
            run_lua,
            "m.due(DATA.record, DATA.now, DATA.interval)",
            record=_record(),
            now=now,
            interval=600,
        )

        assert result is expected

    @pytest.mark.parametrize(
        "record",
        [None, "text", 42, {}, {"fetched_at": "1000"}, {"fetched_at": True}],
        ids=str,
    )
    def test_a_record_without_a_fetch_time_is_due(self, run_lua: RunLua, record: JsonValue) -> None:
        result = _eval(
            run_lua,
            "m.due(DATA.record, DATA.now, DATA.interval)",
            record=record,
            now=1000,
            interval=600,
        )

        assert result is True


class TestFileName:
    @pytest.mark.parametrize(
        ("bundle_id", "expected"),
        [
            ("com.apple.Safari", "com.apple.Safari.json"),
            ("org.my-app_2", "org.my-app_2.json"),
            ("a.b", "a.b.json"),
            ("com.example/App", "com.example_App.json"),
            ("com.example\\App", "com.example_App.json"),
            ("com example", "com_example.json"),
            ("a:b*c?", "a_b_c_.json"),
            ("../../etc/passwd", ".._.._etc_passwd.json"),
            ("/absolute/path", "_absolute_path.json"),
            ("a..b", "a..b.json"),
            (".hidden", ".hidden.json"),
        ],
    )
    def test_anything_but_letters_digits_dot_hyphen_and_underscore_becomes_an_underscore(
        self, run_lua: RunLua, bundle_id: str, expected: str
    ) -> None:
        assert _eval(run_lua, "m.file_name(DATA.id)", id=bundle_id) == expected

    @pytest.mark.parametrize("bundle_id", ["a/b", "../..", "x\0y", "a\nb", "é中"])
    def test_the_name_never_holds_a_path_separator_or_control_character(
        self, run_lua: RunLua, bundle_id: str
    ) -> None:
        name = _text(_eval(run_lua, "m.file_name(DATA.id)", id=bundle_id))

        assert "/" not in name
        assert "\\" not in name
        assert name.isascii()
        assert name.isprintable()
        assert name.endswith(".json")

    @pytest.mark.parametrize("bundle_id", ["..", ".", "...", "....", ""])
    def test_a_name_made_only_of_dots_or_empty_has_no_file(
        self, run_lua: RunLua, bundle_id: str
    ) -> None:
        assert _eval(run_lua, "m.file_name(DATA.id)", id=bundle_id) is None

    @pytest.mark.parametrize("bundle_id", [None, 5, True, ["a"]], ids=str)
    def test_an_id_that_is_not_text_has_no_file(
        self, run_lua: RunLua, bundle_id: JsonValue
    ) -> None:
        assert _eval(run_lua, "m.file_name(DATA.id)", id=bundle_id) is None

    def test_two_ids_that_collapse_to_one_name_are_told_apart_by_the_record(
        self, run_lua: RunLua
    ) -> None:
        first = _eval(run_lua, "m.file_name(DATA.id)", id="a/b")
        second = _eval(run_lua, "m.file_name(DATA.id)", id="a_b")

        assert first == second == "a_b.json"
        assert _usable(run_lua, _record(bundle_id="a_b"), "a/b") is False


class TestVersion:
    @pytest.mark.parametrize(
        ("info", "expected"),
        [
            ({"CFBundleShortVersionString": "1.2", "CFBundleVersion": "345"}, "1.2 (345)"),
            ({"CFBundleShortVersionString": "1.2", "CFBundleVersion": "1.2"}, "1.2"),
            ({"CFBundleShortVersionString": "1.2"}, "1.2"),
            ({"CFBundleVersion": "345"}, "345"),
            ({"CFBundleShortVersionString": 1.5, "CFBundleVersion": 7}, "1.5 (7)"),
            ({"CFBundleShortVersionString": 2, "CFBundleVersion": "2"}, "2"),
            ({"CFBundleShortVersionString": 3}, "3"),
            ({"CFBundleShortVersionString": True, "CFBundleVersion": "5"}, "5"),
            ({"CFBundleShortVersionString": ["1"], "CFBundleVersion": "5"}, "5"),
            ({"CFBundleShortVersionString": "1.2", "CFBundleVersion": True}, "1.2"),
            ({"CFBundleShortVersionString": "", "CFBundleVersion": "5"}, "5"),
            ({"CFBundleShortVersionString": "1.2", "CFBundleVersion": ""}, "1.2"),
            ({"CFBundleShortVersionString": "", "CFBundleVersion": ""}, None),
            ({"CFBundleShortVersionString": ""}, None),
            ({"CFBundleVersion": ""}, None),
            ({"CFBundleName": "Editor"}, None),
            ({"CFBundleShortVersionString": True}, None),
            ({}, None),
        ],
        ids=str,
    )
    def test_the_marketing_version_and_the_build_read_as_one_text(
        self, run_lua: RunLua, info: Doc, expected: str | None
    ) -> None:
        assert _eval(run_lua, "m.version(DATA.info)", info=info) == expected

    @pytest.mark.parametrize("info", [None, "1.0", 5, True], ids=str)
    def test_an_info_that_is_not_a_table_has_no_version(
        self, run_lua: RunLua, info: JsonValue
    ) -> None:
        assert _eval(run_lua, "m.version(DATA.info)", info=info) is None

    def test_a_version_change_in_either_part_changes_the_text(self, run_lua: RunLua) -> None:
        old = {"CFBundleShortVersionString": "1.2", "CFBundleVersion": "345"}
        build = {**old, "CFBundleVersion": "346"}
        marketing = {**old, "CFBundleShortVersionString": "1.3"}

        versions = {
            _text(_eval(run_lua, "m.version(DATA.info)", info=info))
            for info in (old, build, marketing)
        }

        assert len(versions) == 3


class TestSameGroups:
    BASE: Final[list[JsonValue]] = [
        _group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")),
        _group("Edit", _row("Cmd + Z", "Undo")),
    ]

    def _same(self, run_lua: RunLua, first: JsonValue, second: JsonValue) -> JsonValue:
        return _eval(run_lua, "m.same_groups(DATA.first, DATA.second)", first=first, second=second)

    def test_equal_lists_are_the_same(self, run_lua: RunLua) -> None:
        copy = [_group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")), self.BASE[1]]

        assert self._same(run_lua, self.BASE, copy) is True

    def test_two_empty_lists_are_the_same(self, run_lua: RunLua) -> None:
        assert self._same(run_lua, [], []) is True

    @pytest.mark.parametrize(
        "other",
        [
            [_group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close"))],
            [
                _group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")),
                _group("Edit", _row("Cmd + Z", "Undo")),
                _group("View"),
            ],
            [
                _group("Edit", _row("Cmd + Z", "Undo")),
                _group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")),
            ],
            [
                _group("Files", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")),
                _group("Edit", _row("Cmd + Z", "Undo")),
            ],
            [
                _group("File", _row("Cmd + S", "Save")),
                _group("Edit", _row("Cmd + Z", "Undo")),
            ],
            [
                _group(
                    "File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close"), _row("Q", "Quit")
                ),
                _group("Edit", _row("Cmd + Z", "Undo")),
            ],
            [
                _group("File", _row("Cmd + W", "Close"), _row("Cmd + S", "Save")),
                _group("Edit", _row("Cmd + Z", "Undo")),
            ],
            [
                _group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")),
                _group("Edit", _row("Cmd + Y", "Undo")),
            ],
            [
                _group("File", _row("Cmd + S", "Save"), _row("Cmd + W", "Close")),
                _group("Edit", _row("Cmd + Z", "Undo it")),
            ],
            [],
        ],
        ids=[
            "a group fewer",
            "a group more",
            "groups swapped",
            "a title differs",
            "a row fewer",
            "a row more",
            "rows swapped",
            "a key differs",
            "an action differs",
            "empty",
        ],
    )
    def test_any_difference_in_groups_rows_titles_keys_or_actions_is_a_change(
        self, run_lua: RunLua, other: JsonValue
    ) -> None:
        assert self._same(run_lua, self.BASE, other) is False
        assert self._same(run_lua, other, self.BASE) is False

    @pytest.mark.parametrize("other", [None, "groups", 5, True], ids=str)
    def test_a_value_that_is_not_a_list_is_never_the_same_not_even_as_itself(
        self, run_lua: RunLua, other: JsonValue
    ) -> None:
        assert self._same(run_lua, other, other) is False
        assert self._same(run_lua, self.BASE, other) is False
        assert self._same(run_lua, other, self.BASE) is False
