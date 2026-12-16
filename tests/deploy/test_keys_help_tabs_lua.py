"""Behaviour of keys_help_tabs, the tabs of the Hammerspoon keys help.

The module is plain Lua with no hs.* calls, so it runs under the `lua` interpreters that
tests/deploy/conftest.py finds: the decoded `rift-cli query workspaces` and what is focused go in,
the tabs, the page around them and the scripts that drive it come out as JSON. The hs side (when
the tabs are built, what the keys do) is tested in test_keys_help_lua.py.

Rift lists a workspace's windows in layout order, column then row, floating windows last; in
master_stack the master window comes first. The fixtures below put windows in the order Rift
reports them, which is not always the order the tabs must follow (floating windows are moved last).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Final, Protocol

import pytest

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None
type Doc = dict[str, JsonValue]


class RunLua(Protocol):
    def __call__(self, script: str, data: JsonValue = None, /) -> JsonValue: ...


HAMMERSPOON: Final = Path(__file__).resolve().parents[2] / "roles/devbox/files/.hammerspoon"

KITTY_ID: Final = "net.kovidgoyal.kitty"
EDITOR_ID: Final = "com.example.Editor"
BROWSER_ID: Final = "com.example.Browser"
MAIL_ID: Final = "com.example.Mail"
FLOATING_MARK: Final = "[F] "
DISPLAY_A: Final = "DISPLAY-A"
DISPLAY_B: Final = "DISPLAY-B"

EXTERNAL_REFERENCE: Final = re.compile(r"https?:|src=|href=|url\(|@import|<link|<img|<iframe")
TAB_BUTTON: Final = re.compile(
    r'<button id="tab-(\d+)" class="tab( on)?" onclick="clickTab\(\1\)">'
    r'(?:<span class="num">(\d+)</span>)?(.*?)</button>'
)
PANEL: Final = re.compile(r'<div id="panel-(\d+)" class="panel( on)?">(.*?)</div>', re.DOTALL)
HINT: Final = re.compile(r'<span class="hint">(.*?)</span>', re.DOTALL)

PRELUDE: Final = """
package.path = DATA.root .. "/?.lua"
package.cpath = ""
local m = require("modules.keys_help_tabs")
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


def _list(*items: JsonValue) -> list[JsonValue]:
    return [*items]


def _win(
    bundle_id: str | None,
    app_name: str | None,
    title: JsonValue = None,
    *,
    floating: JsonValue = False,
    focused: JsonValue = False,
    pid: JsonValue = None,
) -> Doc:
    return {
        "bundle_id": bundle_id,
        "app_name": app_name,
        "title": title,
        "is_floating": floating,
        "is_focused": focused,
        "id": None if pid is None else {"pid": pid, "idx": 0},
    }


def _editor(title: JsonValue = "editor", **kwargs: JsonValue) -> Doc:
    return _win(EDITOR_ID, "Editor", title, **kwargs)


def _browser(title: JsonValue = "browser", **kwargs: JsonValue) -> Doc:
    return _win(BROWSER_ID, "Browser", title, **kwargs)


def _mail(title: JsonValue = "mail", **kwargs: JsonValue) -> Doc:
    return _win(MAIL_ID, "Mail", title, **kwargs)


def _ws(
    name: str,
    *windows: JsonValue,
    display: JsonValue = None,
    active: JsonValue = True,
    focused: JsonValue = False,
) -> Doc:
    return {
        "name": name,
        "is_active": active,
        "is_focused": focused,
        "display_uuid": display,
        "windows": _list(*windows),
    }


def _current(run_lua: RunLua, workspaces: JsonValue, display: JsonValue = None) -> JsonValue:
    expression = (
        "(function() local ws = m.current_workspace(DATA.workspaces, DATA.display); "
        "return ws and ws.name end)()"
    )
    return _eval(run_lua, expression, workspaces=workspaces, display=display)


def _build(
    run_lua: RunLua,
    workspaces: JsonValue,
    *,
    display: JsonValue = None,
    front: JsonValue = None,
) -> Doc:
    focus: Doc = {"display_uuid": display, "front": front}
    expression = "m.build(DATA.workspaces, DATA.focus)"
    return _doc(_eval(run_lua, expression, workspaces=workspaces, focus=focus))


def _tabs(built: Doc) -> list[Doc]:
    return [_doc(tab) for tab in _items(built["tabs"])]


def _labels(built: Doc) -> list[str]:
    return [_text(tab["label"]) for tab in _tabs(built)]


def _titles(tab: Doc) -> list[JsonValue]:
    return [_doc(win).get("title") for win in _items(tab["windows"])]


def _front(bundle_id: str | None, name: str | None = None) -> Doc:
    return {"bundle_id": bundle_id, "name": name}


class TestCurrentWorkspace:
    def test_the_active_workspace_on_the_display_of_the_focused_window_comes_first(
        self, run_lua: RunLua
    ) -> None:
        workspaces = _list(
            _ws("a", display=DISPLAY_A),
            _ws("b", display=DISPLAY_B, focused=True),
        )

        assert _current(run_lua, workspaces, DISPLAY_A) == "a"
        assert _current(run_lua, workspaces, DISPLAY_B) == "b"

    def test_a_display_that_matches_no_active_workspace_falls_back_to_the_focused_flag(
        self, run_lua: RunLua
    ) -> None:
        workspaces = _list(_ws("a", display=DISPLAY_A), _ws("b", display=DISPLAY_B, focused=True))

        assert _current(run_lua, workspaces, "DISPLAY-NOWHERE") == "b"

    def test_the_focused_flag_wins_over_the_workspace_holding_the_focused_window(
        self, run_lua: RunLua
    ) -> None:
        workspaces = _list(
            _ws("holds", _editor(focused=True), display=DISPLAY_A),
            _ws("flagged", _browser(), display=DISPLAY_B, focused=True),
        )

        assert _current(run_lua, workspaces) == "flagged"

    def test_without_a_flag_the_workspace_holding_the_focused_window_is_chosen(
        self, run_lua: RunLua
    ) -> None:
        workspaces = _list(
            _ws("plain", _browser(), display=DISPLAY_A),
            _ws("holds", _browser(), _editor(focused=True), display=DISPLAY_B),
        )

        assert _current(run_lua, workspaces) == "holds"

    def test_the_only_active_workspace_is_chosen_with_no_other_hint(self, run_lua: RunLua) -> None:
        workspaces = _list(
            _ws("idle", active=False), _ws("only", _browser()), _ws("gone", active=False)
        )

        assert _current(run_lua, workspaces) == "only"

    def test_two_active_workspaces_and_no_hint_choose_none(self, run_lua: RunLua) -> None:
        workspaces = _list(
            _ws("a", _browser(), display=DISPLAY_A), _ws("b", _mail(), display=DISPLAY_B)
        )

        assert _current(run_lua, workspaces) is None
        assert _current(run_lua, workspaces, "DISPLAY-NOWHERE") is None

    @pytest.mark.parametrize(
        ("display", "focused"),
        [(DISPLAY_A, False), (None, True)],
        ids=["display matches", "flagged focused"],
    )
    def test_an_inactive_workspace_is_never_chosen(
        self, run_lua: RunLua, display: str | None, *, focused: bool
    ) -> None:
        shown = _ws("shown", _browser(), display=DISPLAY_B)
        hidden = _ws(
            "hidden", _editor(focused=True), active=False, display=display, focused=focused
        )

        assert _current(run_lua, _list(hidden, shown), DISPLAY_A) == "shown"

    def test_an_inactive_workspace_alone_is_not_chosen(self, run_lua: RunLua) -> None:
        workspaces = _list(_ws("hidden", _editor(focused=True), active=False, focused=True))

        assert _current(run_lua, workspaces) is None

    @pytest.mark.parametrize("active", ["true", 1, "yes", [], {}], ids=repr)
    def test_active_means_the_boolean_true(self, run_lua: RunLua, active: JsonValue) -> None:
        assert _current(run_lua, _list(_ws("a", active=active))) is None

    def test_the_first_of_two_active_workspaces_on_the_same_display_wins(
        self, run_lua: RunLua
    ) -> None:
        workspaces = _list(_ws("first", display=DISPLAY_A), _ws("second", display=DISPLAY_A))

        assert _current(run_lua, workspaces, DISPLAY_A) == "first"

    @pytest.mark.parametrize("display", ["", 5, True, []], ids=repr)
    def test_a_display_that_is_not_text_is_ignored(
        self, run_lua: RunLua, display: JsonValue
    ) -> None:
        workspaces = _list(
            _ws("blank", display=""),
            _ws("flagged", display=DISPLAY_B, focused=True),
        )

        assert _current(run_lua, workspaces, display) == "flagged"

    @pytest.mark.parametrize(
        "workspaces",
        [None, [], {}, "text", 5, True, [1, "x", True], [[]], [{}]],
        ids=repr,
    )
    def test_input_that_holds_no_workspace_gives_nil(
        self, run_lua: RunLua, workspaces: JsonValue
    ) -> None:
        assert _current(run_lua, workspaces, DISPLAY_A) is None

    def test_windows_that_are_not_tables_do_not_break_the_search(self, run_lua: RunLua) -> None:
        odd: Doc = {"name": "odd", "is_active": True, "windows": [1, "x", True]}
        text: Doc = {"name": "text", "is_active": True, "windows": "none"}
        holds = _ws("holds", 1, _editor(focused=True))

        assert _current(run_lua, _list(odd, text, holds)) == "holds"


class TestBuildTabOrder:
    def test_rift_comes_first_and_apps_follow_in_rift_order_with_floating_windows_last(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws(
            "w",
            _mail(floating=True),
            _browser("b1"),
            _editor("e1"),
            _browser("b2"),
        )

        built = _build(run_lua, _list(workspace))

        assert _labels(built) == ["Rift", "Browser", "Editor", f"{FLOATING_MARK}Mail"]
        assert [tab["kind"] for tab in _tabs(built)] == ["rift", "app", "app", "app"]
        assert [tab.get("key") for tab in _tabs(built)] == [None, BROWSER_ID, EDITOR_ID, MAIL_ID]
        assert built["workspace"] is True

    def test_an_app_has_one_tab_at_its_first_window_and_lists_every_window_of_it(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws("w", _browser("b1"), _editor("e1"), _browser("b2"), _editor("e2"))

        built = _build(run_lua, _list(workspace))

        assert _labels(built) == ["Rift", "Browser", "Editor"]
        assert _titles(_tabs(built)[1]) == ["b1", "b2"]
        assert _titles(_tabs(built)[2]) == ["e1", "e2"]

    def test_a_floating_window_of_an_app_with_a_tiled_one_sits_after_the_tiled_one(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws(
            "w",
            _editor("float", floating=True),
            _browser(),
            _editor("tiled"),
            _mail(floating=True),
        )

        built = _build(run_lua, _list(workspace))

        assert _labels(built) == ["Rift", "Browser", "Editor", f"{FLOATING_MARK}Mail"]
        editor = _tabs(built)[2]
        assert _titles(editor) == ["tiled", "float"]
        assert [_doc(win)["floating"] for win in _items(editor["windows"])] == [False, True]

    def test_floating_apps_keep_the_order_of_their_first_floating_window(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws(
            "w",
            _mail(floating=True),
            _editor(floating=True),
            _browser(),
            _mail("again", floating=True),
        )

        built = _build(run_lua, _list(workspace))

        assert _labels(built) == [
            "Rift",
            "Browser",
            f"{FLOATING_MARK}Mail",
            f"{FLOATING_MARK}Editor",
        ]

    @pytest.mark.parametrize(
        ("floating", "marked"),
        [
            ([True], True),
            ([True, True], True),
            ([False], False),
            ([False, False], False),
            ([True, False], False),
            ([False, True], False),
            ([True, True, False], False),
        ],
    )
    def test_the_floating_mark_is_there_only_when_every_window_of_the_app_floats(
        self, run_lua: RunLua, floating: list[bool], *, marked: bool
    ) -> None:
        windows = [_editor(f"w{n}", floating=is_floating) for n, is_floating in enumerate(floating)]

        built = _build(run_lua, _list(_ws("w", *windows)))

        assert _labels(built)[1] == (FLOATING_MARK if marked else "") + "Editor"

    @pytest.mark.parametrize("value", ["true", 1, "yes", None], ids=repr)
    def test_floating_means_the_boolean_true(self, run_lua: RunLua, value: JsonValue) -> None:
        built = _build(run_lua, _list(_ws("w", _editor(floating=value))))

        assert _labels(built) == ["Rift", "Editor"]

    def test_windows_on_other_workspaces_are_left_out(self, run_lua: RunLua) -> None:
        workspaces = _list(
            _ws("here", _editor(), display=DISPLAY_A),
            _ws("elsewhere", _browser(), display=DISPLAY_B),
            _ws("hidden", _mail(), display=DISPLAY_A, active=False),
        )

        built = _build(run_lua, workspaces, display=DISPLAY_A)

        assert _labels(built) == ["Rift", "Editor"]

    def test_a_workspace_without_windows_gives_the_rift_tab_alone_and_is_still_a_workspace(
        self, run_lua: RunLua
    ) -> None:
        built = _build(run_lua, _list(_ws("empty")))

        assert _labels(built) == ["Rift"]
        assert built["workspace"] is True
        assert built["selected"] == 1

    def test_the_rift_tab_has_no_windows_and_no_key(self, run_lua: RunLua) -> None:
        rift = _tabs(_build(run_lua, _list(_ws("w", _editor()))))[0]

        assert rift == {"kind": "rift", "label": "Rift"}

    def test_the_kitty_bundle_makes_a_kitty_tab(self, run_lua: RunLua) -> None:
        workspace = _ws("w", _win(KITTY_ID, "kitty", "shell"), _editor())

        built = _build(run_lua, _list(workspace))

        assert [tab["kind"] for tab in _tabs(built)] == ["rift", "kitty", "app"]
        assert _tabs(built)[1]["bundle_id"] == KITTY_ID

    def test_a_window_record_carries_its_title_and_its_flags(self, run_lua: RunLua) -> None:
        workspace = _ws(
            "w", _editor("one", focused=True), _editor("two", floating=True), _editor("")
        )

        built = _build(run_lua, _list(workspace))

        windows = [_doc(win) for win in _items(_tabs(built)[1]["windows"])]
        assert windows == [
            {"title": "one", "floating": False, "focused": True},
            {"floating": False, "focused": False},
            {"title": "two", "floating": True, "focused": False},
        ]


class TestBuildTabKeys:
    def test_a_window_without_a_bundle_id_is_keyed_by_its_app_name(self, run_lua: RunLua) -> None:
        workspace = _ws("w", _win(None, "Ghost", "g1"), _win(None, "Ghost", "g2"), _editor())

        built = _build(run_lua, _list(workspace))

        ghost = _tabs(built)[1]
        assert ghost["key"] == "name:Ghost"
        assert ghost["name"] == "Ghost"
        assert "bundle_id" not in ghost
        assert ghost["kind"] == "app"
        assert _titles(ghost) == ["g1", "g2"]
        assert _labels(built) == ["Rift", "Ghost", "Editor"]

    def test_a_window_without_an_app_name_is_named_by_its_bundle_id(self, run_lua: RunLua) -> None:
        built = _build(run_lua, _list(_ws("w", _win(EDITOR_ID, None, "t"))))

        assert _labels(built) == ["Rift", EDITOR_ID]
        assert _tabs(built)[1]["name"] == EDITOR_ID

    def test_two_windows_of_one_bundle_make_one_tab_named_after_the_first(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws("w", _win(EDITOR_ID, "Editor", "a"), _win(EDITOR_ID, "Renamed", "b"))

        built = _build(run_lua, _list(workspace))

        assert _labels(built) == ["Rift", "Editor"]

    def test_apps_with_one_name_and_different_bundle_ids_make_two_tabs(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws("w", _win("com.a.Editor", "Editor"), _win("com.b.Editor", "Editor"))

        built = _build(run_lua, _list(workspace))

        assert _labels(built) == ["Rift", "Editor", "Editor"]

    @pytest.mark.parametrize(
        ("bundle_id", "name"),
        [(None, None), ("", ""), ("", None), (None, "")],
        ids=["both nil", "both empty", "empty bundle", "empty name"],
    )
    def test_a_window_that_names_no_app_makes_no_tab(
        self, run_lua: RunLua, bundle_id: str | None, name: str | None
    ) -> None:
        built = _build(run_lua, _list(_ws("w", _win(bundle_id, name, "anon"), _editor())))

        assert _labels(built) == ["Rift", "Editor"]

    def test_a_bundle_id_that_is_not_text_falls_back_to_the_name(self, run_lua: RunLua) -> None:
        window: Doc = {"bundle_id": 5, "app_name": "Numbered", "is_floating": False}

        built = _build(run_lua, _list(_ws("w", window)))

        assert _tabs(built)[1]["key"] == "name:Numbered"


class TestBuildPid:
    @pytest.mark.parametrize("pid", [0, 1, 4242, 2**53 - 1], ids=repr)
    def test_a_whole_pid_of_the_first_window_is_kept(self, run_lua: RunLua, pid: int) -> None:
        built = _build(run_lua, _list(_ws("w", _editor(pid=pid), _editor("two", pid=7))))

        assert _tabs(built)[1]["pid"] == pid

    @pytest.mark.parametrize(
        "pid",
        [-1, 2.5, "7", True, [], {}, 2**53, 1e300, -0.5],
        ids=repr,
    )
    def test_a_pid_that_is_not_a_whole_non_negative_number_is_not_kept(
        self, run_lua: RunLua, pid: JsonValue
    ) -> None:
        built = _build(run_lua, _list(_ws("w", _editor(pid=pid))))

        assert "pid" not in _tabs(built)[1]

    def test_the_first_valid_pid_of_a_later_window_is_used_when_the_first_has_none(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws(
            "w", _editor("a", pid=-3), _editor("b"), _editor("c", pid=9), _editor("d", pid=10)
        )

        built = _build(run_lua, _list(workspace))

        assert _tabs(built)[1]["pid"] == 9

    def test_a_window_id_that_is_not_a_table_gives_no_pid(self, run_lua: RunLua) -> None:
        window = {**_editor(), "id": 7}

        built = _build(run_lua, _list(_ws("w", window)))

        assert "pid" not in _tabs(built)[1]


class TestBuildSelected:
    def test_the_front_app_is_selected_even_when_another_window_is_focused(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws("w", _editor(focused=True), _browser(), _mail())

        built = _build(run_lua, _list(workspace), front=_front(BROWSER_ID, "Browser"))

        assert built["selected"] == 3

    def test_without_a_front_app_the_app_of_the_focused_window_is_selected(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws("w", _browser(), _mail(focused=True), _editor())

        assert _build(run_lua, _list(workspace))["selected"] == 3

    def test_a_front_app_without_a_window_is_selected_over_the_focused_windows_app(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws("w", _browser(), _mail(focused=True))

        built = _build(run_lua, _list(workspace), front=_front(EDITOR_ID, "Editor"))

        assert _labels(built) == ["Rift", "Browser", "Mail", "Editor"]
        assert built["selected"] == 4

    def test_with_neither_a_front_app_nor_a_focused_window_the_rift_tab_is_selected(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws("w", _browser(), _mail())

        assert _build(run_lua, _list(workspace))["selected"] == 1

    def test_a_front_app_known_by_name_selects_the_tab_keyed_by_that_name(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws("w", _editor(), _win(None, "Ghost"))

        built = _build(run_lua, _list(workspace), front=_front(None, "Ghost"))

        assert _labels(built) == ["Rift", "Editor", "Ghost"]
        assert built["selected"] == 3

    def test_a_focused_window_that_names_no_app_selects_the_rift_tab(self, run_lua: RunLua) -> None:
        workspace = _ws("w", _win(None, None, focused=True), _browser())

        assert _build(run_lua, _list(workspace))["selected"] == 1

    def test_the_first_focused_window_decides_when_several_claim_focus(
        self, run_lua: RunLua
    ) -> None:
        workspace = _ws("w", _browser(), _mail(focused=True), _editor(focused=True))

        assert _build(run_lua, _list(workspace))["selected"] == 3

    def test_the_focused_flag_of_a_floating_window_counts(self, run_lua: RunLua) -> None:
        workspace = _ws("w", _browser(), _mail(focused=True, floating=True))

        assert _build(run_lua, _list(workspace))["selected"] == 3


class TestBuildFrontApp:
    def test_the_front_app_with_no_window_on_the_workspace_gets_the_last_tab(
        self, run_lua: RunLua
    ) -> None:
        built = _build(
            run_lua, _list(_ws("w", _browser(), _mail())), front=_front(EDITOR_ID, "Editor")
        )

        assert _labels(built) == ["Rift", "Browser", "Mail", "Editor"]
        tab = _tabs(built)[3]
        assert tab["key"] == EDITOR_ID
        assert tab["windows"] == []
        assert built["selected"] == 4

    def test_the_front_app_with_a_window_on_the_workspace_gets_no_second_tab(
        self, run_lua: RunLua
    ) -> None:
        built = _build(
            run_lua, _list(_ws("w", _browser(), _editor())), front=_front(EDITOR_ID, "Editor")
        )

        assert _labels(built) == ["Rift", "Browser", "Editor"]

    def test_the_front_app_with_a_window_only_on_another_workspace_still_gets_a_tab(
        self, run_lua: RunLua
    ) -> None:
        workspaces = _list(
            _ws("here", _browser(), display=DISPLAY_A), _ws("there", _editor(), display=DISPLAY_B)
        )

        built = _build(run_lua, workspaces, display=DISPLAY_A, front=_front(EDITOR_ID, "Editor"))

        assert _labels(built) == ["Rift", "Browser", "Editor"]
        assert _tabs(built)[2]["windows"] == []

    def test_without_workspaces_the_tabs_are_rift_and_the_front_app(self, run_lua: RunLua) -> None:
        built = _build(run_lua, None, front=_front(EDITOR_ID, "Editor"))

        assert _labels(built) == ["Rift", "Editor"]
        assert built["selected"] == 2
        assert built["workspace"] is False

    def test_without_workspaces_and_without_a_front_app_the_tab_is_rift_alone(
        self, run_lua: RunLua
    ) -> None:
        built = _build(run_lua, None)

        assert built["tabs"] == [{"kind": "rift", "label": "Rift"}]
        assert built["selected"] == 1
        assert built["workspace"] is False

    def test_workspaces_that_name_no_current_one_leave_the_front_app_alone_in_the_tabs(
        self, run_lua: RunLua
    ) -> None:
        workspaces = _list(_ws("a", _browser()), _ws("b", _mail()))

        built = _build(run_lua, workspaces, front=_front(EDITOR_ID, "Editor"))

        assert _labels(built) == ["Rift", "Editor"]
        assert built["workspace"] is False

    def test_a_front_app_that_is_kitty_gets_a_kitty_tab(self, run_lua: RunLua) -> None:
        built = _build(run_lua, None, front=_front(KITTY_ID, "kitty"))

        assert [tab["kind"] for tab in _tabs(built)] == ["rift", "kitty"]

    def test_a_front_app_without_a_name_is_named_by_its_bundle_id(self, run_lua: RunLua) -> None:
        built = _build(run_lua, None, front=_front(EDITOR_ID))

        assert _labels(built) == ["Rift", EDITOR_ID]
        assert _tabs(built)[1]["name"] == EDITOR_ID

    def test_a_front_app_without_a_bundle_id_is_keyed_by_its_name(self, run_lua: RunLua) -> None:
        built = _build(run_lua, None, front=_front(None, "Ghost"))

        ghost = _tabs(built)[1]
        assert ghost["key"] == "name:Ghost"
        assert "bundle_id" not in ghost
        assert ghost["name"] == "Ghost"

    def test_a_front_app_with_an_empty_bundle_id_is_keyed_by_its_name(
        self, run_lua: RunLua
    ) -> None:
        built = _build(run_lua, None, front=_front("", "Ghost"))

        assert _tabs(built)[1]["key"] == "name:Ghost"

    @pytest.mark.parametrize(
        "front",
        [None, {}, {"name": ""}, {"bundle_id": "", "name": ""}, "Editor", 5, True, []],
        ids=repr,
    )
    def test_a_front_app_that_names_nothing_gets_no_tab(
        self, run_lua: RunLua, front: JsonValue
    ) -> None:
        built = _build(run_lua, _list(_ws("w", _browser())), front=front)

        assert _labels(built) == ["Rift", "Browser"]
        assert built["selected"] == 1


class TestBuildRobustness:
    @pytest.mark.parametrize(
        "workspaces",
        [None, [], {}, "text", 5, True, [1, "x"], [[]], [{}], [{"is_active": True}]],
        ids=repr,
    )
    def test_input_that_holds_no_workspace_gives_the_rift_tab_alone(
        self, run_lua: RunLua, workspaces: JsonValue
    ) -> None:
        built = _build(run_lua, workspaces)

        assert _labels(built) == ["Rift"]
        assert built["selected"] == 1

    @pytest.mark.parametrize("focus", [None, "x", 5, True, []], ids=repr)
    def test_a_focus_that_is_not_a_table_is_taken_for_an_empty_one(
        self, run_lua: RunLua, focus: JsonValue
    ) -> None:
        expression = "m.build(DATA.workspaces, DATA.focus)"

        built = _doc(
            _eval(run_lua, expression, workspaces=_list(_ws("w", _browser())), focus=focus)
        )

        assert [_text(_doc(tab)["label"]) for tab in _items(built["tabs"])] == ["Rift", "Browser"]

    def test_no_arguments_at_all_give_the_rift_tab_alone(self, run_lua: RunLua) -> None:
        built = _doc(_eval(run_lua, "m.build()"))

        assert built["tabs"] == [{"kind": "rift", "label": "Rift"}]

    def test_windows_that_are_not_tables_or_are_missing_are_skipped(self, run_lua: RunLua) -> None:
        odd: Doc = {"name": "odd", "is_active": True, "windows": [1, "x", True]}
        missing: Doc = {"name": "missing", "is_active": True}

        assert _labels(_build(run_lua, _list(odd))) == ["Rift"]
        assert _labels(_build(run_lua, _list(missing))) == ["Rift"]

    def test_the_title_of_a_window_that_is_not_text_is_left_out(self, run_lua: RunLua) -> None:
        built = _build(run_lua, _list(_ws("w", _editor(5), _editor([]), _editor(None))))

        windows = [_doc(win) for win in _items(_tabs(built)[1]["windows"])]
        assert all("title" not in win for win in windows)
        assert len(windows) == 3


class TestStep:
    def test_a_step_wraps_round_both_ways_over_every_size_and_start(self, run_lua: RunLua) -> None:
        script = (
            f"{PRELUDE}"
            "local failures = {}\n"
            "for count = 1, 12 do\n"
            "  for current = 1, count do\n"
            "    for delta = -30, 30 do\n"
            "      local got = m.step(current, delta, count)\n"
            "      local want = ((current - 1 + delta) % count) + 1\n"
            "      if got ~= want or got < 1 or got > count then\n"
            "        failures[#failures + 1] = { count, current, delta, got }\n"
            "      end\n"
            "    end\n"
            "    if m.step(m.step(current, 1, count), -1, count) ~= current then\n"
            "      failures[#failures + 1] = { count, current, 'round trip' }\n"
            "    end\n"
            "  end\n"
            "end\n"
            "print(encode(failures))\n"
        )

        assert run_lua(script, {"root": str(HAMMERSPOON)}) == []

    @pytest.mark.parametrize(
        ("current", "delta", "count", "expected"),
        [
            (1, 1, 3, 2),
            (3, 1, 3, 1),
            (1, -1, 3, 3),
            (2, -1, 3, 1),
            (1, 1, 1, 1),
            (1, -1, 1, 1),
            (9, 1, 9, 1),
            (1, -1, 10, 10),
        ],
    )
    def test_a_step_forward_or_back_lands_on_the_neighbour_and_wraps_at_the_ends(
        self, run_lua: RunLua, current: int, delta: int, count: int, expected: int
    ) -> None:
        value = _eval(run_lua, "m.step(DATA.c, DATA.d, DATA.n)", c=current, d=delta, n=count)

        assert value == expected

    @pytest.mark.parametrize(
        ("current", "count"),
        [(None, 3), ("2", 3), (True, 3), (2, 0), (2, -1), (2, None), (2, "3"), (None, None)],
        ids=repr,
    )
    def test_a_current_or_count_that_is_not_usable_gives_a_tab_in_range(
        self, run_lua: RunLua, current: JsonValue, count: JsonValue
    ) -> None:
        value = _eval(run_lua, "m.step(DATA.c, 1, DATA.n)", c=current, n=count)

        assert isinstance(value, int)
        usable = isinstance(count, int) and not isinstance(count, bool) and count >= 1
        assert 1 <= value <= (count if usable else 1)


def _tab_specs(*labels: JsonValue) -> list[JsonValue]:
    return [{"label": label} for label in labels]


def _page(
    run_lua: RunLua,
    tabs: JsonValue,
    panels: JsonValue = None,
    selected: JsonValue = None,
) -> str:
    expression = "m.page(DATA.tabs, DATA.panels, DATA.selected)"
    return _text(_eval(run_lua, expression, tabs=tabs, panels=panels, selected=selected))


def _buttons(page: str) -> list[tuple[int, bool, int | None, str]]:
    return [
        (
            int(found[1]),
            found[2] is not None,
            None if found[3] is None else int(found[3]),
            found[4],
        )
        for found in TAB_BUTTON.finditer(page)
    ]


def _panels(page: str) -> list[tuple[int, bool, str]]:
    return [(int(found[1]), found[2] is not None, found[3]) for found in PANEL.finditer(page)]


def _selected_buttons(page: str) -> list[int]:
    return [number for number, on, *_ in _buttons(page) if on]


def _selected_panels(page: str) -> list[int]:
    return [number for number, on, _ in _panels(page) if on]


class TestPage:
    def test_the_page_is_a_self_contained_document_titled_keys(self, run_lua: RunLua) -> None:
        page = _page(run_lua, _tab_specs("Rift", "Editor"), ["<p>a</p>", "<p>b</p>"], 1)

        assert page.startswith("<!DOCTYPE html>\n<html>")
        assert "<title>Keys</title>" in page
        assert page.endswith("</body></html>\n")
        assert not EXTERNAL_REFERENCE.search(page)
        assert page.count("<script>") == 1
        assert page.count("</script>") == 1

    def test_every_tab_gets_a_button_and_a_panel_with_the_same_number(
        self, run_lua: RunLua
    ) -> None:
        page = _page(run_lua, _tab_specs("Rift", "Editor", "Mail"), ["a", "b", "c"], 2)

        assert [number for number, *_ in _buttons(page)] == [1, 2, 3]
        assert [number for number, *_ in _panels(page)] == [1, 2, 3]

    def test_the_selected_tab_and_its_panel_carry_the_on_class_and_nothing_else_does(
        self, run_lua: RunLua
    ) -> None:
        page = _page(run_lua, _tab_specs("Rift", "A", "B", "C"), ["1", "2", "3", "4"], 3)

        assert _selected_buttons(page) == [3]
        assert _selected_panels(page) == [3]
        assert "var current=3;" in page

    @pytest.mark.parametrize("selected", [0, -1, 5, 99, 2.5, "2", True, None, [], {}], ids=repr)
    def test_a_selection_that_names_no_tab_selects_the_first(
        self, run_lua: RunLua, selected: JsonValue
    ) -> None:
        page = _page(run_lua, _tab_specs("Rift", "A", "B", "C"), ["1", "2", "3", "4"], selected)

        assert _selected_buttons(page) == [1]
        assert _selected_panels(page) == [1]
        assert "var current=1;" in page

    @pytest.mark.parametrize("selected", [1, 2, 3, 4])
    def test_each_tab_can_be_the_selected_one(self, run_lua: RunLua, selected: int) -> None:
        page = _page(run_lua, _tab_specs("Rift", "A", "B", "C"), ["1", "2", "3", "4"], selected)

        assert _selected_buttons(page) == [selected]
        assert _selected_panels(page) == [selected]

    def test_only_the_first_nine_tabs_show_a_number(self, run_lua: RunLua) -> None:
        labels = [f"T{n}" for n in range(1, 12)]

        buttons = _buttons(_page(run_lua, _tab_specs(*labels), None, 1))

        assert [number for number, *_ in buttons] == list(range(1, 12))
        assert [shown for _, _, shown, _ in buttons] == [*range(1, 10), None, None]
        assert [label for *_, label in buttons] == labels

    def test_a_label_is_escaped(self, run_lua: RunLua) -> None:
        page = _page(run_lua, _tab_specs("Rift", "<b>x</b> & \"q\" 'a'"), None, 1)

        assert "&lt;b&gt;x&lt;/b&gt; &amp; &quot;q&quot; &#39;a&#39;" in page
        assert "<b>x</b>" not in page

    def test_a_tab_with_no_label_shows_a_question_mark(self, run_lua: RunLua) -> None:
        tabs: list[JsonValue] = [{"label": "Rift"}, {}]

        assert _buttons(_page(run_lua, tabs, None, 1))[1][3] == "?"

    def test_a_panel_is_the_html_it_was_given_and_a_missing_panel_is_empty(
        self, run_lua: RunLua
    ) -> None:
        panels = _list("<h1>kept</h1>", None, "<p>3</p>")

        page = _page(run_lua, _tab_specs("Rift", "A", "B"), panels, 1)

        assert _panels(page) == [(1, True, "<h1>kept</h1>"), (2, False, ""), (3, False, "<p>3</p>")]

    def test_a_panel_without_a_tab_is_not_rendered(self, run_lua: RunLua) -> None:
        page = _page(run_lua, _tab_specs("Rift"), ["a", "extra"], 1)

        assert [number for number, *_ in _panels(page)] == [1]
        assert "extra" not in page

    @pytest.mark.parametrize("tabs", [None, "x", 5, True, []], ids=repr)
    def test_no_tabs_give_a_page_without_buttons_or_panels(
        self, run_lua: RunLua, tabs: JsonValue
    ) -> None:
        page = _page(run_lua, tabs, ["orphan"], 1)

        assert _buttons(page) == []
        assert _panels(page) == []
        assert "orphan" not in page
        assert "var current=1;" in page

    @pytest.mark.parametrize("panels", [None, "x", 5, True], ids=repr)
    def test_panels_that_are_not_a_list_leave_every_panel_empty(
        self, run_lua: RunLua, panels: JsonValue
    ) -> None:
        page = _page(run_lua, _tab_specs("Rift", "A"), panels, 1)

        assert _panels(page) == [(1, True, ""), (2, False, "")]

    def test_the_page_defines_the_functions_the_scripts_call_and_posts_to_its_handler(
        self, run_lua: RunLua
    ) -> None:
        page = _page(run_lua, _tab_specs("Rift"), None, 1)
        handler = _text(_eval(run_lua, "m.MESSAGE_HANDLER"))

        for function in ("selectTab", "setPanel", "scrollPanel", "clickTab"):
            assert f"function {function}(" in page
        assert f"window.webkit.messageHandlers.{handler}.postMessage(n)" in page
        assert handler == "keysHelp"

    def test_a_button_calls_click_tab_with_its_own_number(self, run_lua: RunLua) -> None:
        page = _page(run_lua, _tab_specs("Rift", "A", "B"), None, 1)

        numbers = [int(found[1]) for found in re.finditer(r'onclick="clickTab\((\d+)\)"', page)]

        assert numbers == [1, 2, 3]

    def test_the_hint_names_the_keys_the_help_handles(self, run_lua: RunLua) -> None:
        page = _page(run_lua, _tab_specs("Rift"), None, 1)

        found = HINT.search(page)

        assert found is not None
        for word in ("Tab", "Esc", "PgUp", "PgDn"):
            assert word in found[1]

    def test_the_numbered_limit_and_the_kitty_bundle_are_what_the_help_relies_on(
        self, run_lua: RunLua
    ) -> None:
        assert _eval(run_lua, "m.NUMBERED") == 9
        assert _eval(run_lua, "m.KITTY_BUNDLE") == KITTY_ID


class TestJavaScript:
    @pytest.mark.parametrize(
        ("text", "literal"),
        [
            ("", '""'),
            ("abc", '"abc"'),
            ('say "hi"', '"say \\"hi\\""'),
            ("back\\slash", '"back\\\\slash"'),
            ("a\nb", '"a\\nb"'),
            ("a\rb", '"a\\rb"'),
            ("a\tb", '"a\\tb"'),
            ("<b>", '"\\u003cb>"'),
            ("</script>", '"\\u003c/script>"'),
            ("\u2028", '"\\u2028"'),
            ("\u2029", '"\\u2029"'),
            ("a\u2028b\u2029c", '"a\\u2028b\\u2029c"'),
            ("\x00", '"\\u0000"'),
            ("\x01", '"\\u0001"'),
            ("\x08", '"\\u0008"'),
            ("\x0b", '"\\u000b"'),
            ("\x0c", '"\\u000c"'),
            ("\x1f", '"\\u001f"'),
            ("é€😀", '"é€😀"'),
            ("'single'", "\"'single'\""),
            ('\\"', '"\\\\\\""'),
            ("\\n", '"\\\\n"'),
        ],
        ids=repr,
    )
    def test_a_string_literal_escapes_what_could_end_or_break_the_script(
        self, run_lua: RunLua, text: str, literal: str
    ) -> None:
        assert _eval(run_lua, "m.js_string(DATA.text)", text=text) == literal

    def test_a_literal_of_every_ascii_character_reads_back_as_the_same_text(
        self, run_lua: RunLua
    ) -> None:
        text = "".join(chr(code) for code in range(128)) + "é€😀\u2028\u2029 end"

        literal = _text(_eval(run_lua, "m.js_string(DATA.text)", text=text))

        assert json.loads(literal) == text
        assert not any(char in literal for char in "\n\r\t<\u2028\u2029")
        assert not any(ord(char) < 32 for char in literal)

    def test_a_literal_stays_on_one_line_for_html_with_newlines_and_quotes(
        self, run_lua: RunLua
    ) -> None:
        html = '<div class="a">\n\t<p>it\'s</p>\r\n</div>'

        literal = _text(_eval(run_lua, "m.js_string(DATA.text)", text=html))

        assert "\n" not in literal
        assert json.loads(literal) == html

    @pytest.mark.parametrize(
        ("number", "script"),
        [
            (1, "selectTab(1)"),
            (9, "selectTab(9)"),
            (12, "selectTab(12)"),
            (2.0, "selectTab(2)"),
            (2.9, "selectTab(2)"),
        ],
    )
    def test_select_js_calls_select_tab_with_a_whole_number(
        self, run_lua: RunLua, number: float, script: str
    ) -> None:
        assert _eval(run_lua, "m.select_js(DATA.n)", n=number) == script

    def test_set_panel_js_passes_the_tab_number_and_the_html_as_a_literal(
        self, run_lua: RunLua
    ) -> None:
        html = '<h1 class="x">a\nb</h1>'

        script = _text(_eval(run_lua, "m.set_panel_js(DATA.n, DATA.html)", n=3, html=html))

        found = re.fullmatch(r"setPanel\(3,(\".*\")\)", script, re.DOTALL)
        assert found is not None
        assert json.loads(found[1]) == html
        assert "\n" not in script
        assert "<" not in script

    @pytest.mark.parametrize(
        ("lines", "pages", "script"),
        [
            (1, 0, "scrollPanel(1,0)"),
            (-1, 0, "scrollPanel(-1,0)"),
            (0, 1, "scrollPanel(0,1)"),
            (0, -1, "scrollPanel(0,-1)"),
            (None, None, "scrollPanel(0,0)"),
            (3, None, "scrollPanel(3,0)"),
            (None, -2, "scrollPanel(0,-2)"),
        ],
    )
    def test_scroll_js_gives_signed_whole_counts_and_zero_for_a_missing_one(
        self, run_lua: RunLua, lines: int | None, pages: int | None, script: str
    ) -> None:
        value = _eval(run_lua, "m.scroll_js(DATA.lines, DATA.pages)", lines=lines, pages=pages)

        assert value == script
