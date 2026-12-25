"""What the bar does with the inbox when the user acts on an entry (modules/bar.lua).

bar.lua runs against the fake `hs` of lua/bar_hs.lua with a real inbox directory: the tests pick
rows in the chooser, answer the detail alert and let a writer replace files meanwhile, then read
which files are left and which app has the focus. The decisions themselves are covered by
test_bar_inbox_lua.py; this file covers that bar.lua applies them.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final, Protocol

import pytest

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None
type Doc = dict[str, JsonValue]


class RunLua(Protocol):
    def __call__(self, script: str, data: object = None, /) -> JsonValue: ...


HERE: Final = Path(__file__).resolve().parent
HAMMERSPOON: Final = HERE.parents[1] / "roles/devbox/files/.hammerspoon"
DRIVER: Final = (HERE / "lua/bar_hs.lua").read_text(encoding="utf-8")

LOG: Final = "/Users/me/Library/Logs/job.log"
PREVIOUS_APP: Final = "terminal"


def _report(
    title: str,
    *,
    severity: str = "warning",
    last_seen: int = 1_000,
    count: int = 1,
    log: str | None = None,
) -> Doc:
    document: Doc = {
        "version": 1,
        "source": "job",
        "key": title,
        "severity": severity,
        "title": title,
        "body": f"body of {title}",
        "first_seen": 900,
        "last_seen": last_seen,
        "count": count,
    }
    if log is not None:
        document["log"] = log
    return document


DOCS: Final[dict[str, Doc]] = {
    "a": _report("alpha", log=LOG),
    "a-again": _report("alpha", severity="critical", last_seen=1_060, count=2, log=LOG),
    "b": _report("bravo", last_seen=1_001),
    "b-again": _report("bravo", last_seen=1_090, count=2),
    "c": _report("charlie", last_seen=1_100),
}


def _run(
    run_lua: RunLua,
    tmp_path: Path,
    body: str,
    *,
    no_frontmost: bool = False,
    button: str | None = None,
    front_at_open: str | None = None,
    front_at_choice: str | None = None,
    front_at_reopen: str | None = None,
) -> dict[str, JsonValue]:
    (tmp_path / ".local/state/inbox").mkdir(parents=True)
    data = {
        "root": str(HAMMERSPOON),
        "home": str(tmp_path),
        "docs": DOCS,
        "no_frontmost": no_frontmost,
        "button": button,
        "front_at_open": front_at_open,
        "front_at_choice": front_at_choice,
        "front_at_reopen": front_at_reopen,
    }
    result = run_lua(DRIVER + body, data)
    assert isinstance(result, dict)
    return result


HAMMERSPOON_APP: Final = "hammerspoon"
EXITS: Final = pytest.mark.parametrize(
    ("button", "opened"),
    [
        pytest.param(None, [], id="close-or-escape"),
        pytest.param("Dismiss", [], id="dismiss"),
        pytest.param("Open log", [LOG], id="open-log"),
    ],
)


class TestDetailAlert:
    BODY: Final = """
put("a.json", "a")
if DATA.front_at_open then world.front = DATA.front_at_open end
open_list()
world.answer = DATA.button
if DATA.front_at_choice then world.front = DATA.front_at_choice end
choose({ file = "a.json" })
print(encode({
  activations = world.activations,
  front = world.front,
  front_during_alert = world.front_during_alert,
  alerts_shown = #world.scripts,
  opened = world.opened,
  files = remaining(),
}))
"""

    @EXITS
    @pytest.mark.parametrize(
        "front_at_choice",
        [
            pytest.param(None, id="terminal-in-front"),
            pytest.param(HAMMERSPOON_APP, id="hammerspoon-in-front"),
        ],
    )
    def test_the_app_in_front_when_the_list_opened_gets_the_focus_back_after_every_way_out(
        self,
        run_lua: RunLua,
        tmp_path: Path,
        button: str | None,
        opened: list[str],
        front_at_choice: str | None,
    ) -> None:
        result = _run(run_lua, tmp_path, self.BODY, button=button, front_at_choice=front_at_choice)

        assert result["alerts_shown"] == 1
        assert result["front_during_alert"] == HAMMERSPOON_APP
        assert result["activations"] == [PREVIOUS_APP]
        assert result["front"] == PREVIOUS_APP
        assert result["opened"] == opened

    @EXITS
    def test_with_hammerspoon_in_front_when_the_list_opened_nothing_is_activated(
        self, run_lua: RunLua, tmp_path: Path, button: str | None, opened: list[str]
    ) -> None:
        result = _run(run_lua, tmp_path, self.BODY, button=button, front_at_open=HAMMERSPOON_APP)

        assert result["alerts_shown"] == 1
        assert result["activations"] == []
        assert result["opened"] == opened

    @EXITS
    def test_with_no_app_in_front_when_the_list_opened_nothing_is_activated(
        self, run_lua: RunLua, tmp_path: Path, button: str | None, opened: list[str]
    ) -> None:
        result = _run(run_lua, tmp_path, self.BODY, no_frontmost=True, button=button)

        assert result["alerts_shown"] == 1
        assert result["activations"] == []
        assert result["opened"] == opened

    @pytest.mark.parametrize(
        ("button", "files"),
        [(None, ["a.json"]), ("Open log", ["a.json"]), ("Dismiss", [])],
    )
    def test_only_dismiss_deletes_the_entry(
        self, run_lua: RunLua, tmp_path: Path, button: str | None, files: list[str]
    ) -> None:
        result = _run(run_lua, tmp_path, self.BODY, button=button)

        assert result["files"] == files

    def test_with_no_app_in_front_a_dismissed_entry_is_still_deleted(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        result = _run(run_lua, tmp_path, self.BODY, no_frontmost=True, button="Dismiss")

        assert result["alerts_shown"] == 1
        assert result["files"] == []

    REOPENED: Final = """
put("a.json", "a")
open_list()
choose(nil)
if DATA.front_at_reopen then world.front = DATA.front_at_reopen end
open_list()
choose({ file = "a.json" })
print(encode({ activations = world.activations, alerts_shown = #world.scripts }))
"""

    @pytest.mark.parametrize(
        ("front_at_reopen", "activations"),
        [
            pytest.param("editor", ["editor"], id="another-app"),
            pytest.param(HAMMERSPOON_APP, [], id="hammerspoon"),
        ],
    )
    def test_the_next_list_returns_to_the_app_in_front_when_it_opened_not_to_the_one_before(
        self, run_lua: RunLua, tmp_path: Path, front_at_reopen: str, activations: list[str]
    ) -> None:
        result = _run(run_lua, tmp_path, self.REOPENED, front_at_reopen=front_at_reopen)

        assert result == {"activations": activations, "alerts_shown": 1}


class TestDismiss:
    def test_an_entry_its_writer_replaced_while_the_detail_was_open_stays_and_is_listed_again(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        body = """
put("a.json", "a")
open_list()
world.answer = "Dismiss"
world.during = function() put("a.json", "a-again") end
choose({ file = "a.json" })
local files = remaining()
open_list()
print(encode({ files = files, rows = world.rows }))
"""

        result = _run(run_lua, tmp_path, body)

        assert result["files"] == ["a.json"]
        rows = result["rows"]
        assert isinstance(rows, list)
        first, last = rows[0], rows[-1]
        assert isinstance(first, dict)
        assert isinstance(last, dict)
        assert first["file"] == "a.json"
        assert str(first["subText"]).endswith("2\u00d7")
        assert last["action"] == "dismiss_all"
        assert len(rows) == 2

    def test_an_entry_dismissed_elsewhere_while_the_detail_was_open_leaves_the_rest(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        body = """
put("a.json", "a")
put("b.json", "b")
open_list()
world.answer = "Dismiss"
world.during = function() os.remove(DATA.home .. "/.local/state/inbox/a.json") end
choose({ file = "a.json" })
print(encode({ files = remaining() }))
"""

        assert _run(run_lua, tmp_path, body)["files"] == ["b.json"]

    def test_dismissing_one_entry_leaves_the_others(self, run_lua: RunLua, tmp_path: Path) -> None:
        body = """
put("a.json", "a")
put("b.json", "b")
open_list()
world.answer = "Dismiss"
choose({ file = "a.json" })
print(encode({ files = remaining() }))
"""

        assert _run(run_lua, tmp_path, body)["files"] == ["b.json"]

    def test_the_bar_forgets_a_dismissed_entry_at_once(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        body = """
put("a.json", "a")
open_list()
world.answer = "Dismiss"
choose({ file = "a.json" })
open_list()
print(encode({ alerts = world.alerts }))
"""

        assert _run(run_lua, tmp_path, body)["alerts"] == ["Inbox is empty"]


class TestDismissAll:
    def test_it_deletes_the_entries_the_list_showed_and_keeps_a_replaced_one_and_a_new_one(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        body = """
put("a.json", "a")
put("b.json", "b")
open_list()
put("b.json", "b-again")
put("c.json", "c")
choose(world.rows[#world.rows])
local files = remaining()
open_list()
print(encode({ files = files, rows = world.rows }))
"""

        result = _run(run_lua, tmp_path, body)

        assert result["files"] == ["b.json", "c.json"]
        rows = result["rows"]
        assert isinstance(rows, list)
        shown = [row["file"] for row in rows if isinstance(row, dict) and "file" in row]
        assert shown == ["c.json", "b.json"]

    def test_it_empties_an_inbox_nothing_changed_in(self, run_lua: RunLua, tmp_path: Path) -> None:
        body = """
put("a.json", "a")
put("b.json", "b")
put("garbage.json", "not an entry")
open_list()
choose(world.rows[#world.rows])
local files = remaining()
open_list()
print(encode({ files = files, alerts = world.alerts }))
"""

        result = _run(run_lua, tmp_path, body)

        assert result["files"] == []
        assert result["alerts"] == ["Inbox is empty"]

    def test_a_file_that_is_not_an_entry_is_left_alone(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        body = """
put("a.json", "a")
put(".staging.tmp", "a-again")
put("notes.txt", "keep")
open_list()
choose(world.rows[#world.rows])
print(encode({ files = remaining() }))
"""

        assert _run(run_lua, tmp_path, body)["files"] == [".staging.tmp", "notes.txt"]


class TestChoosing:
    def test_a_row_for_an_entry_that_arrived_after_the_list_was_shown_does_nothing(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        body = """
put("a.json", "a")
open_list()
put("c.json", "c")
choose({ file = "c.json" })
print(encode({ scripts = #world.scripts, activations = world.activations, files = remaining() }))
"""

        result = _run(run_lua, tmp_path, body)

        assert result == {"scripts": 0, "activations": [], "files": ["a.json", "c.json"]}

    def test_a_closed_list_does_nothing(self, run_lua: RunLua, tmp_path: Path) -> None:
        body = """
put("a.json", "a")
open_list()
choose(nil)
print(encode({ scripts = #world.scripts, activations = world.activations, files = remaining() }))
"""

        result = _run(run_lua, tmp_path, body)

        assert result == {"scripts": 0, "activations": [], "files": ["a.json"]}
