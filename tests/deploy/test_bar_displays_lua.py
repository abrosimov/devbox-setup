"""bar.lua re-reads the displays while Rift names one the bar does not know.

bar.lua runs against the fake `hs` of lua/bar_hs.lua with both bars present. The test answers
`sketchybar --query displays` and `rift-cli query workspaces`, runs the tick, and reads which
workspaces and window slots the last push to each bar draws, and on which display.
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

# `ticks` holds, per tick, the document that answers a display query made on that tick.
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
for i, document in ipairs(DATA.ticks) do
  local asked = #display_queries()
  world.repeating[2]()
  report.queries[i] = #display_queries() - asked
  if report.queries[i] > 0 then answer_latest(display_queries(), document) end
  answer_workspaces()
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
        (tmp_path / ".local/state/inbox").mkdir(parents=True)
        docs: Mapping[str, JsonValue] = {
            "first": _displays(*stale),
            "stale": _displays(*stale),
            "current": _displays(*current),
            "workspaces": [
                _workspace("1", "D1", active=True, wsid=1),
                _workspace("2", second_display, active=True, wsid=2),
            ],
        }
        data: Mapping[str, JsonValue] = {
            "root": str(HAMMERSPOON),
            "home": str(tmp_path),
            "docs": docs,
            "bottom_bar": True,
            "ticks": ["stale", "current", "current", "current"],
        }

        report = run_lua(DRIVER + BODY, data)

        assert report == {
            # An empty Lua table encodes as a JSON array.
            "before": before or [],
            "queries": [1, 1, 0, 0],
            "after": {"ws.1": "1", "ws.2": "2", "win.1": "1", "win.2": "2"},
        }
