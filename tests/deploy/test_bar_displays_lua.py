"""bar.lua replaces a stale display index.

A stale index that lacks a display Rift names is read again on the next tick; one that still
covers them all is read again by the slow poll. bar.lua runs against the fake `hs` of
lua/bar_hs.lua with both bars present. The test answers `sketchybar --query displays` and
`rift-cli query workspaces`, runs the module's timers, and reads which workspaces and window
slots the last push to each bar draws, and on which display.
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


HERE: Final = Path(__file__).resolve().parent
HAMMERSPOON: Final = HERE.parents[1] / "roles/devbox/files/.hammerspoon"
DRIVER: Final = (HERE / "lua/bar_hs.lua").read_text(encoding="utf-8")

TICK: Final = 2
SLOW_POLL: Final = 60

# `steps` holds, per timer run, its interval and the document that answers a display query made
# during that run.
BODY: Final = """
local function tasks(first, second)
  local found = {}
  for _, task in ipairs(world.tasks) do
    if task.args[1] == first and task.args[2] == second then found[#found + 1] = task end
  end
  return found
end
local function answer_latest(found, output) found[#found].callback(0, output) end
local function display_queries() return tasks("--query", "displays") end
local function answer_workspaces() answer_latest(tasks("query", "workspaces"), "workspaces") end

local function drawn()
  local last = {}
  for _, task in ipairs(world.tasks) do
    if task.args[1] == "--set" then last[task.path:match("[^/]+$")] = task.args end
  end
  local items = {}
  for _, args in pairs(last) do
    local item, settings
    local function keep()
      if item == nil or settings.drawing ~= "on" then return end
      if item:match("^ws%.") or item:match("^win%.") then items[item] = settings.display end
    end
    local i = 1
    while i <= #args do
      if args[i] == "--set" then
        keep()
        item, settings = args[i + 1], {}
        i = i + 2
      else
        local key, value = args[i]:match("^([^=]+)=(.*)$")
        if key ~= nil then settings[key] = value end
        i = i + 1
      end
    end
    keep()
  end
  return items
end

answer_latest(display_queries(), "first")
answer_workspaces()
local report = { before = drawn(), queries = {} }
for i, step in ipairs(DATA.steps) do
  local seconds, document = step[1], step[2]
  local asked = #display_queries()
  world.repeating[seconds]()
  report.queries[i] = #display_queries() - asked
  if report.queries[i] > 0 then answer_latest(display_queries(), document) end
  -- Only the tick queries Rift.
  if seconds == 2 then answer_workspaces() end
end
report.after = drawn()
print(encode(report))
"""


def _workspace(name: str, display: str, *, active: bool, wsid: int) -> Mapping[str, JsonValue]:
    window = {
        "window_server_id": wsid,
        "id": {"pid": 100, "idx": wsid},
        "bundle_id": "com.example.app",
        "title": "",
    }
    return {"name": name, "display_uuid": display, "is_active": active, "windows": [window]}


def _displays(*uuids: str) -> Sequence[JsonValue]:
    return [{"UUID": uuid, "arrangement-id": n} for n, uuid in enumerate(uuids, start=1)]


def _report(
    run_lua: RunLua,
    tmp_path: Path,
    *,
    stale: tuple[str, ...],
    current: tuple[str, ...],
    workspace_displays: tuple[str, ...],
    steps: Sequence[tuple[int, str]],
) -> JsonValue:
    """Start bar.lua on the stale display set, then run the timers in `steps`.

    Workspace n is active on the n-th of `workspace_displays` and holds one window. A step's
    document is "stale" or "current".
    """
    (tmp_path / ".local/state/inbox").mkdir(parents=True)
    docs: Mapping[str, JsonValue] = {
        "first": _displays(*stale),
        "stale": _displays(*stale),
        "current": _displays(*current),
        "workspaces": [
            _workspace(str(n), display, active=True, wsid=n)
            for n, display in enumerate(workspace_displays, start=1)
        ],
    }
    data: Mapping[str, JsonValue] = {
        "root": str(HAMMERSPOON),
        "home": str(tmp_path),
        "docs": docs,
        "bottom_bar": True,
        "steps": [list(step) for step in steps],
    }
    return run_lua(DRIVER + BODY, data)


class TestStaleDisplayAnswer:
    @pytest.mark.parametrize(
        ("stale", "current", "second_display", "before"),
        [
            pytest.param(("OLD",), ("D1", "D2"), "D2", {}, id="every-display-replaced"),
            pytest.param(
                ("D1",),
                ("D1", "D2"),
                "D2",
                {"ws.1": "1", "win.1": "1"},
                id="second-display-not-listed-yet",
            ),
        ],
    )
    def test_the_displays_are_asked_for_until_the_answer_names_every_display_of_rift(
        self,
        run_lua: RunLua,
        tmp_path: Path,
        stale: tuple[str, ...],
        current: tuple[str, ...],
        second_display: str,
        before: Mapping[str, str],
    ) -> None:
        report = _report(
            run_lua,
            tmp_path,
            stale=stale,
            current=current,
            workspace_displays=("D1", second_display),
            steps=[(TICK, "stale"), (TICK, "current"), (TICK, "current"), (TICK, "current")],
        )

        assert report == {
            # An empty Lua table encodes as a JSON array.
            "before": before or [],
            "queries": [1, 1, 0, 0],
            "after": {"ws.1": "1", "ws.2": "2", "win.1": "1", "win.2": "2"},
        }

    @pytest.mark.parametrize(
        ("stale", "current", "workspace_displays", "before", "after"),
        [
            pytest.param(
                ("EXTERNAL", "D1"),
                ("D1",),
                ("D1",),
                {"ws.1": "2", "win.1": "2"},
                {"ws.1": "1", "win.1": "1"},
                id="disconnect-renumbers-the-remaining-display",
            ),
            pytest.param(
                ("D1", "D2"),
                ("D2", "D1"),
                ("D1", "D2"),
                {"ws.1": "1", "ws.2": "2", "win.1": "1", "win.2": "2"},
                {"ws.1": "2", "ws.2": "1", "win.1": "2", "win.2": "1"},
                id="arrangement-numbers-swapped",
            ),
        ],
    )
    def test_the_slow_poll_replaces_an_index_that_still_covers_every_display_of_rift(
        self,
        run_lua: RunLua,
        tmp_path: Path,
        stale: tuple[str, ...],
        current: tuple[str, ...],
        workspace_displays: tuple[str, ...],
        before: Mapping[str, str],
        after: Mapping[str, str],
    ) -> None:
        report = _report(
            run_lua,
            tmp_path,
            stale=stale,
            current=current,
            workspace_displays=workspace_displays,
            steps=[(TICK, "current"), (SLOW_POLL, "current"), (TICK, "current")],
        )

        # The ticks ask nothing, so only the slow poll can have corrected the numbers.
        assert report == {"before": before, "queries": [0, 1, 0], "after": after}
