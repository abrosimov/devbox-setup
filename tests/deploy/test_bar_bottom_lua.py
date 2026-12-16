"""Behaviour of bar_bottom, the pure-Lua half of the bottom bar's feed.

The module is plain Lua with no hs.* calls, so it runs under the `lua` interpreters that
tests/deploy/conftest.py finds. A snapshot shaped like `rift-cli query workspaces` and the
pub lease file go in, the `bottom_bar` arguments come out as JSON.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING, Final, cast

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable

type RunLua = Callable[..., object]
type Doc = dict[str, object]

MODULES: Final = Path(__file__).resolve().parents[2] / "roles/devbox/files/.hammerspoon/modules"
BOTTOM: Final = str(MODULES / "bar_bottom.lua")
RENDER: Final = str(MODULES / "bar_render.lua")

SLOT: Final = "0xff2a2a37"
BG: Final = "0xff1f1f28"
FG: Final = "0xffdcd7ba"
ACCENT: Final = "0xff7e9cd8"
WARN: Final = "0xffff9e3b"
ALERT: Final = "0xffe46876"
FLOATING_MARK: Final = "[F] "
SLOTS: Final = 12
PUB_GLYPH: Final = ""
NOW: Final = 1_700_000_000
INDEX: Final = {"D1": 1, "D2": 2}
FOCUS: Final = (
    'click_script="$HOME/.local/bin/rift-cli" execute window focus '
    '--window-id \'{"pid":%d,"idx":%d}\''
)


def _win(
    pid: object = 100,
    idx: object = 1,
    app: object = "Kitty",
    title: object = "",
    *,
    bundle: object = "net.kovidgoyal.kitty",
    focused: bool = False,
) -> Doc:
    return {
        "id": {"pid": pid, "idx": idx},
        "window_server_id": 1000 + (idx if isinstance(idx, int) else 0),
        "app_name": app,
        "bundle_id": bundle,
        "title": title,
        "is_focused": focused,
    }


def _ws(name: str, *windows: Doc, display: str | None = "D1", active: object = True) -> Doc:
    return {"name": name, "display_uuid": display, "is_active": active, "windows": list(windows)}


def _numbered(count: int, *, first: int = 1) -> list[Doc]:
    return [_win(pid=1000 + n, idx=n, title=f"window {n}") for n in range(first, first + count)]


def _slots(run_lua: RunLua, workspaces: object, index: object = INDEX) -> list[dict[str, object]]:
    script = (
        "local b = dofile(DATA.bottom)\nprint(encode(b.window_slots(DATA.workspaces, DATA.index)))"
    )
    data = {"bottom": BOTTOM, "workspaces": workspaces, "index": index}
    return cast("list[dict[str, object]]", run_lua(script, data))


def _labels(run_lua: RunLua, workspaces: object, index: object = INDEX) -> list[object]:
    return [slot["label"] for slot in _slots(run_lua, workspaces, index)]


def _window_args(run_lua: RunLua, slots: object) -> list[str]:
    script = "local b = dofile(DATA.bottom)\nprint(encode(b.window_args(DATA.slots)))"
    return cast("list[str]", run_lua(script, {"bottom": BOTTOM, "slots": slots}))


def _pub_state(run_lua: RunLua, lease: object, now: object = NOW) -> Doc | None:
    script = "local b = dofile(DATA.bottom)\nprint(encode(b.pub_state(DATA.lease, DATA.now)))"
    data = {"bottom": BOTTOM, "lease": lease, "now": now}
    return cast("Doc | None", run_lua(script, data))


def _pub_label(run_lua: RunLua, lease: object, now: object = NOW) -> object:
    state = _pub_state(run_lua, lease, now)
    assert state is not None
    return state["label"]


def _pub_args(run_lua: RunLua, state: object) -> list[str]:
    script = "local b = dofile(DATA.bottom)\nprint(encode(b.pub_args(DATA.state)))"
    return cast("list[str]", run_lua(script, {"bottom": BOTTOM, "state": state}))


def _settings(args: list[str]) -> dict[str, dict[str, str]]:
    settings: dict[str, dict[str, str]] = {}
    item = ""
    position = 0
    while position < len(args):
        if args[position] == "--set":
            item = args[position + 1]
            assert item not in settings, f"{item} is set twice"
            settings[item] = {}
            position += 2
            continue
        key, separator, value = args[position].partition("=")
        assert separator == "=", f"argument {args[position]!r} is not key=value"
        settings[item][key] = value
        position += 1
    return settings


def _slot(label: str, *, focused: bool = False, display: int = 1) -> Doc:
    return {
        "display": display,
        "label": label,
        "focused": focused,
        "click": f"click_script={label}",
    }


class TestConstants:
    def test_the_slot_count_is_the_number_of_win_items_the_rc_declares(
        self, run_lua: RunLua
    ) -> None:
        script = "local b = dofile(DATA.bottom)\nprint(encode(b.WINDOW_SLOTS))"

        assert run_lua(script, {"bottom": BOTTOM}) == SLOTS

    def test_the_pub_icon_is_the_nerd_font_shield_glyph(self, run_lua: RunLua) -> None:
        script = "local b = dofile(DATA.bottom)\nprint(encode(b.PUB_ICON))"

        icon = cast("str", run_lua(script, {"bottom": BOTTOM}))

        assert [hex(ord(char)) for char in icon] == ["0xf132"]
        assert icon == PUB_GLYPH

    def test_the_floating_mark_is_the_top_bars_letter_in_brackets_and_a_trailing_space(
        self, run_lua: RunLua
    ) -> None:
        script = "local b = dofile(DATA.bottom)\nprint(encode(b.FLOATING_MARK))"

        assert run_lua(script, {"bottom": BOTTOM}) == FLOATING_MARK

    def test_the_colours_are_the_top_bars_kanagawa_values(self, run_lua: RunLua) -> None:
        script = "local r = dofile(DATA.render)\nprint(encode(r.COLOURS))"
        colours = cast("dict[str, str]", run_lua(script, {"render": RENDER}))

        assert (colours["bg"], colours["fg"], colours["accent"]) == (BG, FG, ACCENT)
        assert (colours["warn"], colours["alert"]) == (WARN, ALERT)


class TestWindowSlots:
    @pytest.mark.parametrize("workspaces", [None, []], ids=["missing", "empty"])
    def test_no_workspaces_means_no_slots(self, run_lua: RunLua, workspaces: object) -> None:
        assert _slots(run_lua, workspaces) == []

    def test_a_missing_display_index_means_no_slots(self, run_lua: RunLua) -> None:
        assert _slots(run_lua, [_ws("1", _win())], None) == []

    def test_an_active_workspace_without_windows_has_none(self, run_lua: RunLua) -> None:
        workspace = {"name": "1", "display_uuid": "D1", "is_active": True}

        assert _slots(run_lua, [workspace]) == []

    def test_the_windows_of_a_visible_workspace_become_slots_in_rifts_order(
        self, run_lua: RunLua
    ) -> None:
        workspaces = [
            _ws(
                "1",
                _win(pid=11, idx=2, app="Kitty", title="zsh"),
                _win(pid=12, idx=1, app="Zen", title="docs"),
                _win(pid=13, idx=9, app="Slack"),
            )
        ]

        slots = _slots(run_lua, workspaces)

        assert [slot["label"] for slot in slots] == ["Kitty · zsh", "Zen · docs", "Slack"]
        assert [slot["display"] for slot in slots] == [1, 1, 1]

    def test_only_active_workspaces_contribute(self, run_lua: RunLua) -> None:
        workspaces = [
            _ws("1", _win(idx=1, app="Hidden"), active=False),
            _ws("2", _win(idx=2, app="Shown")),
            _ws("3", _win(idx=3, app="AlsoHidden"), active=False),
        ]

        assert _labels(run_lua, workspaces) == ["Shown"]

    @pytest.mark.parametrize(
        "active", ["true", 1, "yes", None], ids=["string", "one", "yes", "nil"]
    )
    def test_only_a_boolean_true_marks_a_workspace_visible(
        self, run_lua: RunLua, active: object
    ) -> None:
        assert _slots(run_lua, [_ws("1", _win(), active=active)]) == []

    def test_each_displays_visible_workspace_is_listed_on_its_own_display(
        self, run_lua: RunLua
    ) -> None:
        workspaces = [
            _ws("1", _win(idx=1, app="Left"), display="D1"),
            _ws("2", _win(idx=2, app="Right"), display="D2"),
        ]

        slots = _slots(run_lua, workspaces)

        assert [(slot["label"], slot["display"]) for slot in slots] == [("Left", 1), ("Right", 2)]

    def test_the_display_is_the_one_the_index_maps_the_uuid_to(self, run_lua: RunLua) -> None:
        workspaces = [
            _ws("1", _win(app="A"), display="D2"),
            _ws("2", _win(idx=2, app="B"), display="D1"),
        ]

        slots = _slots(run_lua, workspaces)

        assert [(slot["label"], slot["display"]) for slot in slots] == [("A", 2), ("B", 1)]

    @pytest.mark.parametrize("display", ["UNKNOWN", None], ids=["unknown-uuid", "no-uuid"])
    def test_a_workspace_on_an_unknown_display_is_skipped_not_drawn_on_a_guess(
        self, run_lua: RunLua, display: str | None
    ) -> None:
        workspaces = [
            _ws("1", _win(idx=1, app="Lost"), display=display),
            _ws("2", _win(idx=2, app="Known")),
        ]

        assert _labels(run_lua, workspaces) == ["Known"]

    def test_a_display_that_maps_to_zero_is_still_a_known_display(self, run_lua: RunLua) -> None:
        slots = _slots(run_lua, [_ws("1", _win())], {"D1": 0})

        assert [slot["display"] for slot in slots] == [0]

    def test_only_the_focused_window_is_marked_focused(self, run_lua: RunLua) -> None:
        workspaces = [_ws("1", _win(idx=1), _win(idx=2, focused=True), _win(idx=3))]

        assert [slot["focused"] for slot in _slots(run_lua, workspaces)] == [False, True, False]

    @pytest.mark.parametrize("flag", ["true", 1, None], ids=["string", "one", "nil"])
    def test_a_non_boolean_focus_flag_does_not_mark_the_window_focused(
        self, run_lua: RunLua, flag: object
    ) -> None:
        window = {**_win(), "is_focused": flag}

        assert [slot["focused"] for slot in _slots(run_lua, [_ws("1", window)])] == [False]

    def test_a_floating_window_is_marked_floating_and_its_label_starts_with_the_mark(
        self, run_lua: RunLua
    ) -> None:
        window = {**_win(app="Kitty", title="zsh"), "is_floating": True}

        slots = _slots(run_lua, [_ws("1", window)])

        assert [(slot["floating"], slot["label"]) for slot in slots] == [
            (True, f"{FLOATING_MARK}Kitty · zsh")
        ]

    def test_only_the_floating_window_among_tiled_ones_gets_the_mark(self, run_lua: RunLua) -> None:
        workspaces = [
            _ws(
                "1",
                _win(idx=1, app="Kitty"),
                {**_win(idx=2, app="Zen"), "is_floating": True},
                {**_win(idx=3, app="Slack"), "is_floating": False},
            )
        ]

        slots = _slots(run_lua, workspaces)

        assert [(slot["floating"], slot["label"]) for slot in slots] == [
            (False, "Kitty"),
            (True, f"{FLOATING_MARK}Zen"),
            (False, "Slack"),
        ]

    @pytest.mark.parametrize(
        "flag",
        ["true", 1, 0, "", {}, False],
        ids=["string", "one", "zero", "empty", "table", "false"],
    )
    def test_a_floating_flag_that_is_not_boolean_true_leaves_the_window_tiled(
        self, run_lua: RunLua, flag: object
    ) -> None:
        window = {**_win(app="Kitty"), "is_floating": flag}

        slots = _slots(run_lua, [_ws("1", window)])

        assert [(slot["floating"], slot["label"]) for slot in slots] == [(False, "Kitty")]

    def test_a_window_without_the_floating_key_is_tiled(self, run_lua: RunLua) -> None:
        window = _win(app="Kitty")
        assert "is_floating" not in window

        slots = _slots(run_lua, [_ws("1", window)])

        assert [(slot["floating"], slot["label"]) for slot in slots] == [(False, "Kitty")]

    @pytest.mark.parametrize(
        ("app", "bundle", "title", "label"),
        [
            pytest.param("", None, "Untitled", "Untitled", id="title-only"),
            pytest.param(None, "app.zen.browser", "", "app.zen.browser", id="bundle-fallback"),
            pytest.param(None, None, None, "?", id="nothing-known"),
        ],
    )
    def test_the_mark_goes_before_whatever_label_the_window_falls_back_to(
        self, run_lua: RunLua, app: object, bundle: object, title: object, label: str
    ) -> None:
        window = {**_win(app=app, bundle=bundle, title=title), "is_floating": True}

        assert _labels(run_lua, [_ws("1", window)]) == [FLOATING_MARK + label]

    def test_a_floating_window_keeps_its_focus_flag_and_click_script(self, run_lua: RunLua) -> None:
        window = {**_win(pid=4321, idx=7, focused=True), "is_floating": True}

        (slot,) = _slots(run_lua, [_ws("1", window)])

        assert slot["focused"] is True
        assert slot["click"] == FOCUS % (4321, 7)

    def test_a_floating_window_without_a_usable_id_still_gets_no_slot(
        self, run_lua: RunLua
    ) -> None:
        window = {**_win(), "id": None, "is_floating": True}

        assert _slots(run_lua, [_ws("1", window)]) == []

    @pytest.mark.parametrize(
        ("app", "bundle", "title", "label"),
        [
            pytest.param("Kitty", "k.b", "zsh", "Kitty · zsh", id="app-and-title"),
            pytest.param("Kitty", "k.b", "", "Kitty", id="empty-title"),
            pytest.param("Kitty", "k.b", None, "Kitty", id="no-title"),
            pytest.param("Kitty", "k.b", "Kitty", "Kitty", id="title-repeats-app"),
            pytest.param("Kitty", "k.b", "kitty", "Kitty · kitty", id="title-differs-in-case"),
            pytest.param("Kitty", "k.b", "k.b", "Kitty · k.b", id="title-equal-to-bundle-only"),
            pytest.param("Kitty", None, "zsh", "Kitty · zsh", id="no-bundle-needed"),
            pytest.param("", None, "Untitled", "Untitled", id="no-app-name-no-bundle"),
            pytest.param(None, None, "Untitled", "Untitled", id="nil-app-name-nil-bundle"),
            pytest.param("", "", "Untitled", "Untitled", id="empty-app-name-empty-bundle"),
            pytest.param("", None, "", "?", id="nothing-known"),
            pytest.param(None, None, None, "?", id="nothing-at-all"),
            pytest.param(7, 9, 8, "?", id="numbers-are-not-names"),
            pytest.param(
                "Zen", "o.z", "A · B = C 100% $HOME", "Zen · A · B = C 100% $HOME", id="symbols"
            ),
        ],
    )
    def test_the_label_names_the_app_and_adds_the_title_only_when_it_says_more(
        self, run_lua: RunLua, app: object, bundle: object, title: object, label: str
    ) -> None:
        window = _win(app=app, bundle=bundle, title=title)

        assert _labels(run_lua, [_ws("1", window)]) == [label]

    @pytest.mark.parametrize(
        ("bundle", "title", "label"),
        [
            pytest.param("app.zen.browser", "", "app.zen.browser", id="bundle-alone"),
            pytest.param("app.zen.browser", None, "app.zen.browser", id="bundle-no-title"),
            pytest.param(
                "app.zen.browser", "docs", "app.zen.browser · docs", id="bundle-and-title"
            ),
            pytest.param(
                "app.zen.browser", "app.zen.browser", "app.zen.browser", id="title-repeats-it"
            ),
            pytest.param("", "docs", "docs", id="empty-bundle-uses-the-title"),
            pytest.param(5, "docs", "docs", id="a-number-is-not-a-bundle"),
            pytest.param("", "", "?", id="empty-bundle-and-title"),
        ],
    )
    def test_a_window_without_an_app_name_falls_back_to_its_bundle_id(
        self, run_lua: RunLua, bundle: object, title: object, label: str
    ) -> None:
        window = _win(app="", bundle=bundle, title=title)

        assert _labels(run_lua, [_ws("1", window)]) == [label]

    def test_the_app_name_wins_over_the_bundle_id_when_both_are_there(
        self, run_lua: RunLua
    ) -> None:
        window = _win(app="Zen", bundle="app.zen.browser", title="docs")

        assert _labels(run_lua, [_ws("1", window)]) == ["Zen · docs"]

    def test_a_window_without_the_app_name_key_at_all_falls_back_to_its_bundle_id(
        self, run_lua: RunLua
    ) -> None:
        window = {k: v for k, v in _win(bundle="app.zen.browser").items() if k != "app_name"}

        assert _labels(run_lua, [_ws("1", window)]) == ["app.zen.browser"]

    def test_the_click_script_focuses_the_window_by_its_rift_id(self, run_lua: RunLua) -> None:
        slots = _slots(run_lua, [_ws("1", _win(pid=4321, idx=7))])

        assert [slot["click"] for slot in slots] == [FOCUS % (4321, 7)]

    def test_a_zero_index_is_still_a_window_id(self, run_lua: RunLua) -> None:
        slots = _slots(run_lua, [_ws("1", _win(pid=5, idx=0))])

        assert [slot["click"] for slot in slots] == [FOCUS % (5, 0)]

    @pytest.mark.parametrize("big", [2**53 - 1, 2**52])
    def test_ids_up_to_the_largest_exactly_representable_whole_number_are_kept(
        self, run_lua: RunLua, big: int
    ) -> None:
        slots = _slots(run_lua, [_ws("1", _win(pid=big, idx=big))])

        assert [slot["click"] for slot in slots] == [FOCUS % (big, big)]

    @pytest.mark.parametrize(
        ("pid", "idx"),
        [
            pytest.param(-1, 1, id="negative-pid"),
            pytest.param(1, -1, id="negative-idx"),
            pytest.param(-0.5, 1, id="negative-fraction"),
            pytest.param(1e300, 1, id="huge-pid"),
            pytest.param(1, 1e300, id="huge-idx"),
            pytest.param(2.0**53, 1, id="pid-at-two-to-the-53"),
            pytest.param(1, 2.0**53, id="idx-at-two-to-the-53"),
            pytest.param(1e16, 1, id="pid-above-the-exact-range"),
        ],
    )
    def test_an_id_that_percent_d_cannot_format_skips_the_window_without_raising(
        self, run_lua: RunLua, pid: float, idx: float
    ) -> None:
        workspaces = [_ws("1", _win(pid=pid, idx=idx, app="Bad"), _win(pid=7, idx=8, app="Good"))]

        assert _labels(run_lua, workspaces) == ["Good"]

    def test_a_whole_number_float_id_is_written_as_an_integer(self, run_lua: RunLua) -> None:
        slots = _slots(run_lua, [_ws("1", _win(pid=12.0, idx=3.0))])

        assert [slot["click"] for slot in slots] == [FOCUS % (12, 3)]

    @pytest.mark.parametrize(
        "window",
        [
            pytest.param({"app_name": "A", "title": "t"}, id="no-id"),
            pytest.param({"id": "12:3", "app_name": "A"}, id="id-is-a-string"),
            pytest.param({"id": {"idx": 3}, "app_name": "A"}, id="no-pid"),
            pytest.param({"id": {"pid": 12}, "app_name": "A"}, id="no-idx"),
            pytest.param({"id": {"pid": "12", "idx": 3}, "app_name": "A"}, id="pid-is-a-string"),
            pytest.param({"id": {"pid": 12, "idx": "3"}, "app_name": "A"}, id="idx-is-a-string"),
            pytest.param({"id": {"pid": 12.5, "idx": 3}, "app_name": "A"}, id="pid-is-fractional"),
            pytest.param({"id": {"pid": 12, "idx": 3.5}, "app_name": "A"}, id="idx-is-fractional"),
            pytest.param({"id": {"pid": True, "idx": 3}, "app_name": "A"}, id="pid-is-boolean"),
            pytest.param({"id": {"pid": 12, "idx": False}, "app_name": "A"}, id="idx-is-boolean"),
        ],
    )
    def test_a_window_without_a_usable_rift_id_gets_no_slot_because_it_could_not_be_focused(
        self, run_lua: RunLua, window: Doc
    ) -> None:
        workspaces = [_ws("1", window, _win(pid=1, idx=1, app="Good"))]

        assert _labels(run_lua, workspaces) == ["Good"]

    def test_a_window_without_an_id_does_not_use_up_a_slot(self, run_lua: RunLua) -> None:
        invalid: Doc = {"app_name": "Bad"}
        windows = [
            *_numbered(11),
            invalid,
            _win(pid=1, idx=100, app="Last"),
            _win(pid=1, idx=101, app="Over"),
        ]

        slots = _slots(run_lua, [_ws("1", *windows)])

        assert len(slots) == SLOTS
        assert slots[-1]["label"] == "Last"

    @pytest.mark.parametrize(("count", "shown"), [(11, 11), (12, 12), (13, 12), (40, 12)])
    def test_at_most_twelve_windows_are_listed_in_order(
        self, run_lua: RunLua, count: int, shown: int
    ) -> None:
        labels = _labels(run_lua, [_ws("1", *_numbered(count))])

        assert labels == [f"Kitty · window {n}" for n in range(1, shown + 1)]

    def test_the_cap_holds_across_displays_and_keeps_rifts_order(self, run_lua: RunLua) -> None:
        workspaces = [
            _ws("1", *_numbered(8), display="D1"),
            _ws("2", *_numbered(8, first=9), display="D2"),
        ]

        slots = _slots(run_lua, workspaces)

        assert [slot["display"] for slot in slots] == [1] * 8 + [2] * 4
        assert slots[-1]["label"] == "Kitty · window 12"

    def test_windows_of_hidden_workspaces_do_not_use_up_slots(self, run_lua: RunLua) -> None:
        workspaces = [_ws("1", *_numbered(20), active=False), _ws("2", *_numbered(3, first=21))]

        labels = _labels(run_lua, workspaces)

        assert labels == [f"Kitty · window {n}" for n in (21, 22, 23)]


class TestWindowArgs:
    @pytest.mark.parametrize("slots", [None, []], ids=["missing", "empty"])
    def test_without_slots_every_item_is_hidden_in_order(
        self, run_lua: RunLua, slots: object
    ) -> None:
        expected = [
            word for n in range(1, SLOTS + 1) for word in ("--set", f"win.{n}", "drawing=off")
        ]

        assert _window_args(run_lua, slots) == expected

    def test_a_slot_shows_its_item_with_the_display_label_colours_and_click(
        self, run_lua: RunLua
    ) -> None:
        click = FOCUS % (4321, 7)
        slot = {"display": 2, "label": "Kitty · zsh", "focused": False, "click": click}

        args = _window_args(run_lua, [slot])

        assert args[:10] == [
            "--set",
            "win.1",
            "drawing=on",
            "display=2",
            "label=Kitty · zsh",
            f"label.color={FG}",
            f"background.color={SLOT}",
            click,
            "--set",
            "win.2",
        ]

    def test_the_focused_window_is_drawn_inverted_on_the_accent(self, run_lua: RunLua) -> None:
        settings = _settings(_window_args(run_lua, [_slot("A"), _slot("B", focused=True)]))

        assert (settings["win.1"]["label.color"], settings["win.1"]["background.color"]) == (
            FG,
            SLOT,
        )
        assert (settings["win.2"]["label.color"], settings["win.2"]["background.color"]) == (
            BG,
            ACCENT,
        )

    def test_an_unfocused_floating_window_has_a_warning_coloured_label_on_the_plain_slot(
        self, run_lua: RunLua
    ) -> None:
        floating = {**_slot(f"{FLOATING_MARK}A"), "floating": True}

        settings = _settings(_window_args(run_lua, [_slot("B"), floating]))

        assert settings["win.1"]["label.color"] == FG
        assert settings["win.2"]["label.color"] == WARN
        assert settings["win.2"]["background.color"] == SLOT
        assert settings["win.2"]["label"] == f"{FLOATING_MARK}A"

    def test_a_focused_floating_window_keeps_the_focused_colours(self, run_lua: RunLua) -> None:
        slot = {**_slot(f"{FLOATING_MARK}A", focused=True), "floating": True}

        settings = _settings(_window_args(run_lua, [slot]))

        assert settings["win.1"]["label.color"] == BG
        assert settings["win.1"]["background.color"] == ACCENT

    @pytest.mark.parametrize("floating", [False, None], ids=["false", "nil"])
    def test_a_slot_not_marked_floating_keeps_the_plain_label_colour(
        self, run_lua: RunLua, floating: object
    ) -> None:
        slot = {**_slot("A"), "floating": floating}

        settings = _settings(_window_args(run_lua, [slot]))

        assert settings["win.1"]["label.color"] == FG

    def test_unused_items_are_hidden_and_every_item_is_set_exactly_once(
        self, run_lua: RunLua
    ) -> None:
        settings = _settings(_window_args(run_lua, [_slot("A")] * 3))

        assert list(settings) == [f"win.{n}" for n in range(1, SLOTS + 1)]
        drawing = [settings[f"win.{n}"]["drawing"] for n in range(1, SLOTS + 1)]
        assert drawing == ["on"] * 3 + ["off"] * 9
        assert [len(settings[f"win.{n}"]) for n in range(4, SLOTS + 1)] == [1] * 9

    def test_slots_beyond_the_twelfth_are_ignored(self, run_lua: RunLua) -> None:
        settings = _settings(_window_args(run_lua, [_slot(f"w{n}") for n in range(1, 16)]))

        assert list(settings) == [f"win.{n}" for n in range(1, SLOTS + 1)]
        assert settings["win.12"]["label"] == "w12"

    @pytest.mark.parametrize(
        "label", ["A=B", "50% $HOME `x`", 'it\'s "quoted"', "Café · naïve", "a b  c"]
    )
    def test_a_label_is_passed_as_one_untouched_argument(self, run_lua: RunLua, label: str) -> None:
        args = _window_args(run_lua, [_slot(label)])

        assert f"label={label}" in args
        assert _settings(args)["win.1"]["label"] == label


class TestWindowPipeline:
    def test_a_snapshot_drives_the_visible_workspaces_items_and_hides_the_rest(
        self, run_lua: RunLua
    ) -> None:
        script = """
local b = dofile(DATA.bottom)
print(encode(b.window_args(b.window_slots(DATA.workspaces, DATA.index))))
"""
        workspaces = [
            _ws("1", _win(idx=1, app="Kitty", title="zsh", focused=True), _win(idx=2, app="Zen")),
            _ws("2", _win(idx=3, app="Hidden"), active=False),
            _ws("3", _win(idx=4, app="Slack"), display="D2"),
        ]

        args = cast(
            "list[str]",
            run_lua(script, {"bottom": BOTTOM, "workspaces": workspaces, "index": INDEX}),
        )
        settings = _settings(args)

        assert [settings[f"win.{n}"].get("label") for n in range(1, 5)] == [
            "Kitty · zsh",
            "Zen",
            "Slack",
            None,
        ]
        assert [settings[f"win.{n}"].get("display") for n in range(1, 4)] == ["1", "1", "2"]
        assert settings["win.1"]["background.color"] == ACCENT

    def test_a_floating_window_from_a_snapshot_is_marked_and_warning_coloured_unless_focused(
        self, run_lua: RunLua
    ) -> None:
        workspaces = [
            _ws(
                "1",
                {**_win(idx=1, app="Kitty", title="zsh"), "is_floating": True},
                {**_win(idx=2, app="Zen", focused=True), "is_floating": True},
                _win(idx=3, app="Slack"),
            )
        ]

        settings = _settings(_window_args(run_lua, _slots(run_lua, workspaces)))

        assert [settings[f"win.{n}"]["label"] for n in range(1, 4)] == [
            f"{FLOATING_MARK}Kitty · zsh",
            f"{FLOATING_MARK}Zen",
            "Slack",
        ]
        assert [settings[f"win.{n}"]["label.color"] for n in range(1, 4)] == [WARN, BG, FG]
        assert [settings[f"win.{n}"]["background.color"] for n in range(1, 4)] == [
            SLOT,
            ACCENT,
            SLOT,
        ]

    @pytest.mark.parametrize(("pid", "idx"), [(4321, 7), (1, 0), (99999, 123456)])
    def test_the_click_script_runs_rift_cli_with_the_window_id_as_valid_json(
        self, run_lua: RunLua, tmp_path: Path, pid: int, idx: int
    ) -> None:
        script = cast("str", _slots(run_lua, [_ws("1", _win(pid=pid, idx=idx))])[0]["click"])
        home = tmp_path / "home with spaces"
        (home / ".local/bin").mkdir(parents=True)
        record = tmp_path / "record"
        fake = home / ".local/bin/rift-cli"
        fake.write_text(
            '#!/bin/sh\nfor a in "$@"; do printf \'%s\\n\' "$a"; done >"$RECORD"\n',
            encoding="utf-8",
        )
        fake.chmod(0o755)

        subprocess.run(
            ["/bin/sh", "-c", script.removeprefix("click_script=")],
            env={"HOME": str(home), "RECORD": str(record), "PATH": "/usr/bin:/bin"},
            check=True,
            timeout=30,
        )

        words = record.read_text(encoding="utf-8").splitlines()
        assert words[:4] == ["execute", "window", "focus", "--window-id"]
        assert json.loads(words[4]) == {"pid": pid, "idx": idx}
        assert len(words) == 5


class TestPubState:
    def test_no_lease_file_means_nothing_to_show(self, run_lua: RunLua) -> None:
        assert _pub_state(run_lua, None) is None

    @pytest.mark.parametrize(
        "lease",
        [False, "garbage", 7, True],
        ids=["undecodable", "string", "number", "true"],
    )
    def test_a_lease_that_is_not_a_table_is_shown_as_an_alert_question_mark(
        self, run_lua: RunLua, lease: object
    ) -> None:
        assert _pub_state(run_lua, lease) == {"label": "?", "level": "alert"}

    @pytest.mark.parametrize(
        ("phase", "label"),
        [("activating", "…"), ("restoring", "↺")],
        ids=["activating", "restoring"],
    )
    @pytest.mark.parametrize("expires_in", [None, -500, 500], ids=["no-expiry", "past", "future"])
    def test_a_transitional_phase_is_a_warning_whatever_the_expiry(
        self, run_lua: RunLua, phase: str, label: str, expires_in: int | None
    ) -> None:
        lease: Doc = {"phase": phase}
        if expires_in is not None:
            lease["expires_at"] = NOW + expires_in

        assert _pub_state(run_lua, lease) == {"label": label, "level": "warn"}

    @pytest.mark.parametrize(
        ("remaining", "label"),
        [
            pytest.param(1, "0h00m", id="one-second"),
            pytest.param(59, "0h00m", id="just-under-a-minute"),
            pytest.param(60, "0h01m", id="one-minute"),
            pytest.param(1_800, "0h30m", id="half-an-hour"),
            pytest.param(3_599, "0h59m", id="just-under-an-hour"),
            pytest.param(3_600, "1h00m", id="one-hour"),
            pytest.param(2 * 3_600 + 5 * 60 + 59, "2h05m", id="minutes-are-zero-padded"),
            pytest.param(43_200, "12h00m", id="the-maximum-lease"),
            pytest.param(100 * 3_600, "100h00m", id="more-hours-than-two-digits"),
        ],
    )
    def test_an_active_lease_shows_the_hours_and_minutes_left(
        self, run_lua: RunLua, remaining: int, label: str
    ) -> None:
        lease = {"phase": "active", "expires_at": NOW + remaining}

        assert _pub_state(run_lua, lease) == {"label": label, "level": "ok"}

    @pytest.mark.parametrize(
        "remaining", [0, -1, -3_600], ids=["exactly-now", "just-past", "long-past"]
    )
    def test_an_active_lease_that_has_run_out_is_a_warning_awaiting_the_reconciler(
        self, run_lua: RunLua, remaining: int
    ) -> None:
        lease = {"phase": "active", "expires_at": NOW + remaining}

        assert _pub_state(run_lua, lease) == {"label": "expired", "level": "warn"}

    @pytest.mark.parametrize(
        ("fraction", "expired"), [(0.5, True), (0.999, True), (1.0, False), (1.5, False)]
    )
    def test_fractional_seconds_round_down_so_a_lease_with_under_a_second_is_expired(
        self, run_lua: RunLua, fraction: float, *, expired: bool
    ) -> None:
        state = _pub_state(run_lua, {"phase": "active", "expires_at": NOW + fraction})

        assert state is not None
        assert (state["level"] == "warn") is expired

    def test_a_later_now_shortens_the_remaining_time(self, run_lua: RunLua) -> None:
        lease = {"phase": "active", "expires_at": NOW + 7_200}

        assert [_pub_label(run_lua, lease, NOW + elapsed) for elapsed in (0, 3_600, 7_200)] == [
            "2h00m",
            "1h00m",
            "expired",
        ]

    @pytest.mark.parametrize(
        "lease",
        [
            pytest.param({}, id="empty-table"),
            pytest.param({"expires_at": NOW + 600}, id="no-phase"),
            pytest.param({"phase": "paused", "expires_at": NOW + 600}, id="unknown-phase"),
            pytest.param({"phase": "ACTIVE", "expires_at": NOW + 600}, id="phase-in-capitals"),
            pytest.param({"phase": 1, "expires_at": NOW + 600}, id="phase-is-a-number"),
            pytest.param({"phase": "active"}, id="active-without-expiry"),
            pytest.param(
                {"phase": "active", "expires_at": str(NOW + 600)}, id="expiry-is-a-string"
            ),
            pytest.param({"phase": "active", "expires_at": True}, id="expiry-is-a-boolean"),
        ],
    )
    def test_a_lease_the_reader_cannot_make_sense_of_is_an_alert_question_mark(
        self, run_lua: RunLua, lease: Doc
    ) -> None:
        assert _pub_state(run_lua, lease) == {"label": "?", "level": "alert"}

    def test_an_active_lease_without_a_clock_reading_is_an_alert_not_a_crash(
        self, run_lua: RunLua
    ) -> None:
        state = _pub_state(run_lua, {"phase": "active", "expires_at": NOW + 600}, None)

        assert state == {"label": "?", "level": "alert"}


class TestPubArgs:
    def test_no_state_hides_the_item(self, run_lua: RunLua) -> None:
        assert _pub_args(run_lua, None) == ["--set", "pub", "drawing=off"]

    @pytest.mark.parametrize(
        ("level", "colour"), [("ok", ACCENT), ("warn", WARN), ("alert", ALERT)]
    )
    def test_the_icon_and_label_take_the_colour_of_the_level(
        self, run_lua: RunLua, level: str, colour: str
    ) -> None:
        args = _pub_args(run_lua, {"label": "1h30m", "level": level})

        assert args == [
            "--set",
            "pub",
            "drawing=on",
            f"icon={PUB_GLYPH}",
            f"icon.color={colour}",
            "label=1h30m",
            f"label.color={colour}",
        ]

    def test_an_unknown_level_falls_back_to_the_foreground(self, run_lua: RunLua) -> None:
        settings = _settings(_pub_args(run_lua, {"label": "x", "level": "mystery"}))

        assert (settings["pub"]["icon.color"], settings["pub"]["label.color"]) == (FG, FG)

    def test_a_label_with_symbols_is_one_untouched_argument(self, run_lua: RunLua) -> None:
        args = _pub_args(run_lua, {"label": "a=b 50% $x", "level": "ok"})

        assert "label=a=b 50% $x" in args

    @pytest.mark.parametrize(
        ("lease", "label", "colour"),
        [
            pytest.param(
                {"phase": "active", "expires_at": NOW + 5_400}, "1h30m", ACCENT, id="active"
            ),
            pytest.param({"phase": "active", "expires_at": NOW - 1}, "expired", WARN, id="expired"),
            pytest.param({"phase": "activating"}, "…", WARN, id="activating"),
            pytest.param({"phase": "restoring"}, "↺", WARN, id="restoring"),
            pytest.param("garbage", "?", ALERT, id="broken"),
        ],
    )
    def test_a_lease_goes_from_the_file_to_the_item_through_both_functions(
        self, run_lua: RunLua, lease: object, label: str, colour: str
    ) -> None:
        script = """
local b = dofile(DATA.bottom)
print(encode(b.pub_args(b.pub_state(DATA.lease, DATA.now))))
"""

        args = cast("list[str]", run_lua(script, {"bottom": BOTTOM, "lease": lease, "now": NOW}))

        assert _settings(args) == {
            "pub": {
                "drawing": "on",
                "icon": PUB_GLYPH,
                "icon.color": colour,
                "label": label,
                "label.color": colour,
            }
        }

    def test_no_lease_file_hides_the_item_through_both_functions(self, run_lua: RunLua) -> None:
        script = """
local b = dofile(DATA.bottom)
print(encode(b.pub_args(b.pub_state(nil, DATA.now))))
"""

        args = cast("list[str]", run_lua(script, {"bottom": BOTTOM, "now": NOW}))

        assert args == ["--set", "pub", "drawing=off"]
