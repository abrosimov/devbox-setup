"""Behaviour of bar_badges, the pure half of the unread counters of apps on the bar.

The module has no hs.* calls, so it runs under the `lua` interpreters that
tests/deploy/conftest.py finds. The `lsappinfo` outputs are the shapes the tool prints
for `info -only StatusLabel <bundle ID>`.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Final, Protocol

import pytest

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

type JsonValue = bool | int | float | str | Sequence[JsonValue] | Mapping[str, JsonValue] | None


class RunLua(Protocol):
    def __call__(self, script: str, data: Mapping[str, JsonValue]) -> JsonValue: ...


BADGES: Final = str(
    Path(__file__).resolve().parents[2] / "roles/devbox/files/.hammerspoon/modules/bar_badges.lua"
)

TELEGRAM: Final = "ru.keepcoder.Telegram"
TEAMS: Final = "com.microsoft.teams2"


def _settings(run_lua: RunLua, decoded: JsonValue) -> JsonValue:
    script = "local badges = dofile(DATA.badges)\nprint(encode(badges.settings(DATA.decoded)))"
    return run_lua(script, {"badges": BADGES, "decoded": decoded})


class TestSettings:
    def test_the_interval_and_the_apps_are_read_in_order(self, run_lua: RunLua) -> None:
        decoded = {"badge_poll_seconds": 5, "badge_apps": [TEAMS, TELEGRAM]}

        assert _settings(run_lua, decoded) == {"poll": 5, "apps": [TEAMS, TELEGRAM]}

    @pytest.mark.parametrize(
        "decoded",
        [
            pytest.param(None, id="no-file"),
            pytest.param({}, id="empty-document"),
            pytest.param("badge_apps", id="string-document"),
            pytest.param(42, id="number-document"),
            pytest.param(True, id="boolean-document"),
        ],
    )
    def test_without_settings_the_defaults_hold(self, run_lua: RunLua, decoded: JsonValue) -> None:
        assert _settings(run_lua, decoded) == {"poll": 30, "apps": []}

    @pytest.mark.parametrize("poll", [0, 1, 1.5, 3600])
    def test_a_non_negative_interval_is_kept_and_zero_means_off(
        self, run_lua: RunLua, poll: float
    ) -> None:
        decoded = {"badge_poll_seconds": poll}

        assert _settings(run_lua, decoded) == {"poll": poll, "apps": []}

    @pytest.mark.parametrize(
        "poll",
        [
            pytest.param(-1, id="negative"),
            pytest.param(-0.001, id="just-below-zero"),
            pytest.param("5", id="numeric-string"),
            pytest.param(False, id="boolean"),
            pytest.param({"seconds": 5}, id="table"),
        ],
    )
    def test_an_unusable_interval_falls_back_to_the_default(
        self, run_lua: RunLua, poll: JsonValue
    ) -> None:
        decoded = {"badge_poll_seconds": poll, "badge_apps": [TEAMS]}

        assert _settings(run_lua, decoded) == {"poll": 30, "apps": [TEAMS]}

    def test_a_nan_interval_falls_back_to_the_default(self, run_lua: RunLua) -> None:
        script = """
local badges = dofile(DATA.badges)
print(encode(badges.settings({ badge_poll_seconds = 0 / 0 }).poll))
"""

        assert run_lua(script, {"badges": BADGES}) == 30

    def test_entries_that_are_not_bundle_ids_are_dropped_and_the_rest_kept(
        self, run_lua: RunLua
    ) -> None:
        decoded = {"badge_apps": ["", 7, TEAMS, True, {"id": TELEGRAM}, "", TELEGRAM]}

        assert _settings(run_lua, decoded) == {"poll": 30, "apps": [TEAMS, TELEGRAM]}

    @pytest.mark.parametrize(
        "apps",
        [
            pytest.param(TEAMS, id="bare-string"),
            pytest.param(1, id="number"),
            pytest.param([], id="empty-list"),
            pytest.param({TEAMS: True}, id="set-shaped-object"),
        ],
    )
    def test_anything_but_a_list_of_apps_reads_no_app(
        self, run_lua: RunLua, apps: JsonValue
    ) -> None:
        assert _settings(run_lua, {"badge_apps": apps}) == {"poll": 30, "apps": []}


def _parse_label(run_lua: RunLua, output: JsonValue) -> JsonValue:
    script = "local badges = dofile(DATA.badges)\nprint(encode(badges.parse_label(DATA.output)))"
    return run_lua(script, {"badges": BADGES, "output": output})


class TestParseLabel:
    @pytest.mark.parametrize(
        ("output", "label"),
        [
            pytest.param('"StatusLabel"={ "label"="3" }\n', "3", id="one-digit"),
            pytest.param('"StatusLabel"={ "label"="128" }\n', "128", id="several"),
            pytest.param('"StatusLabel"={ "label"="•" }\n', "•", id="bullet"),
            pytest.param('"StatusLabel"={"label"="3"}', "3", id="no-spaces"),
        ],
    )
    def test_the_dock_label_is_extracted(self, run_lua: RunLua, output: str, label: str) -> None:
        assert _parse_label(run_lua, output) == label

    @pytest.mark.parametrize(
        "output",
        [
            pytest.param('"StatusLabel"={ "label"="" }\n', id="empty-label"),
            pytest.param('"StatusLabel"=[ NULL ] \n', id="app-without-a-label"),
            pytest.param('"StatusLabel"={ "label"=kCFNULL }\n', id="null-label"),
            pytest.param("", id="app-not-running"),
            pytest.param('"LSDisplayName"="3"\n', id="no-status-label"),
            pytest.param('"label"="3"\n', id="label-outside-status-label"),
            pytest.param(None, id="no-output"),
            pytest.param(3, id="number"),
            pytest.param(True, id="boolean"),
            pytest.param({"label": "3"}, id="table"),
        ],
    )
    def test_anything_without_a_label_is_nil(self, run_lua: RunLua, output: JsonValue) -> None:
        assert _parse_label(run_lua, output) is None


class TestCount:
    @pytest.mark.parametrize(
        ("label", "count"),
        [
            pytest.param(None, 0, id="nil"),
            pytest.param("", 0, id="empty"),
            pytest.param("0", 0, id="zero"),
            pytest.param("3", 3, id="one-digit"),
            pytest.param("10", 10, id="two-digits"),
            pytest.param("007", 7, id="leading-zeros"),
            pytest.param(" 4 ", 4, id="padded"),
            pytest.param("•", 1, id="bullet"),
            pytest.param("!", 1, id="exclamation"),
            pytest.param("3 new", 1, id="number-then-text"),
            pytest.param("v2", 1, id="text-then-number"),
            pytest.param("-5", 1, id="signed"),
            pytest.param("2.5", 1, id="decimal"),
        ],
    )
    def test_a_number_counts_as_itself_and_any_other_mark_as_one(
        self, run_lua: RunLua, label: str | None, count: int
    ) -> None:
        script = "local badges = dofile(DATA.badges)\nprint(encode(badges.count(DATA.label)))"

        assert run_lua(script, {"badges": BADGES, "label": label}) == count


def _grown(
    run_lua: RunLua, previous: Mapping[str, str] | None, current: Mapping[str, str]
) -> JsonValue:
    script = """
local badges = dofile(DATA.badges)
print(encode(badges.grown(DATA.previous, DATA.current)))
"""
    return run_lua(script, {"badges": BADGES, "previous": previous, "current": current})


class TestGrown:
    def test_the_first_reading_is_only_a_baseline(self, run_lua: RunLua) -> None:
        assert _grown(run_lua, None, {TEAMS: "5", TELEGRAM: "•"}) == []

    def test_an_app_just_added_to_the_list_never_counts(self, run_lua: RunLua) -> None:
        previous = {TEAMS: "1"}

        assert _grown(run_lua, previous, {TEAMS: "1", TELEGRAM: "9"}) == []

    @pytest.mark.parametrize(
        ("before", "after", "grew"),
        [
            pytest.param("", "1", True, id="label-appears"),
            pytest.param("", "•", True, id="mark-appears"),
            pytest.param("1", "2", True, id="rises-by-one"),
            pytest.param("9", "10", True, id="compared-as-numbers"),
            pytest.param("•", "2", True, id="mark-becomes-a-higher-number"),
            pytest.param("2", "2", False, id="unchanged"),
            pytest.param("", "", False, id="still-none"),
            pytest.param("", "0", False, id="zero-appears"),
            pytest.param("10", "9", False, id="falls"),
            pytest.param("3", "", False, id="cleared"),
            pytest.param("•", "1", False, id="mark-to-one"),
            pytest.param("1", "!", False, id="one-to-mark"),
            pytest.param("3", "•", False, id="number-to-mark"),
        ],
    )
    def test_an_app_has_grown_only_when_its_count_rises(
        self, run_lua: RunLua, before: str, after: str, *, grew: bool
    ) -> None:
        expected: JsonValue = {TEAMS: True} if grew else []

        assert _grown(run_lua, {TEAMS: before}, {TEAMS: after}) == expected

    def test_exactly_the_apps_that_rose_are_returned(self, run_lua: RunLua) -> None:
        previous = {TEAMS: "1", TELEGRAM: "4", "com.example.mail": "", "com.example.irc": "2"}
        current = {TEAMS: "2", TELEGRAM: "3", "com.example.mail": "1", "com.example.irc": "2"}

        assert _grown(run_lua, previous, current) == {TEAMS: True, "com.example.mail": True}


class TestDocument:
    def test_every_app_is_recorded_with_its_label_and_count(self, run_lua: RunLua) -> None:
        script = """
local badges = dofile(DATA.badges)
print(encode(badges.document(DATA.labels, DATA.read_at)))
"""
        labels = {TEAMS: "12", TELEGRAM: "", "com.example.mail": "•"}

        document = run_lua(script, {"badges": BADGES, "labels": labels, "read_at": 1700000000})

        assert document == {
            "read_at": 1700000000,
            "apps": {
                TEAMS: {"label": "12", "count": 12},
                TELEGRAM: {"label": "", "count": 0},
                "com.example.mail": {"label": "•", "count": 1},
            },
        }
