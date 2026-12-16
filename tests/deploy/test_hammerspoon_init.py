"""Hammerspoon start-up after a deploy: the stable init.lua loader and modules/main.lua.

Hammerspoon reloads on any change under ~/.hammerspoon (the ReloadConfiguration Spoon), so the
deploy swaps `modules` in one rename and init.lua stays a loader that rarely changes. Both files
run here against a fake `hs` and `spoon`.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Final, cast

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable

type RunLua = Callable[..., object]
type Doc = dict[str, object]

HAMMERSPOON: Final = Path(__file__).resolve().parents[2] / "roles/devbox/files/.hammerspoon"
MAIN: Final = str(HAMMERSPOON / "modules/main.lua")
INIT: Final = str(HAMMERSPOON / "init.lua")

INIT_SCRIPT: Final = """
package.path = ""
package.cpath = ""
local events, errors, installs = {}, {}, {}
local function log(event) events[#events + 1] = event end

local mode = DATA.main
if mode ~= "missing" then
  package.preload["modules.main"] = function()
    log("require:modules.main")
    if mode == "require_error" then error("boom in main require", 0) end
    return { start = function()
      log("start:modules.main")
      if mode == "start_error" then error("boom in main start", 0) end
    end }
  end
end

local sync_at_first_install
local install_manager = { use_syncinstall = false }
function install_manager:andUse(name, args)
  if sync_at_first_install == nil then sync_at_first_install = self.use_syncinstall end
  log("andUse:" .. name)
  installs[name] = args or false
  if name == "ReloadConfiguration" and not DATA.reload_absent then
    spoon.ReloadConfiguration = { start = function() log("reload:start") end }
  end
end

spoon = {}
hs = {
  loadSpoon = function(name)
    log("loadSpoon:" .. name)
    spoon[name] = install_manager
  end,
  showError = function(message) errors[#errors + 1] = message end,
}

dofile(DATA.init)

local seal = installs.Seal
local seal_loads = {}
local fake_seal
fake_seal = {
  loadPlugins = function(self, plugins)
    seal_loads[#seal_loads + 1] = { receiver_is_seal = self == fake_seal, plugins = plugins }
  end,
}
if seal and seal.fn then seal.fn(fake_seal) end

io.write(encode({
  events = events,
  errors = errors,
  sync_at_first_install = sync_at_first_install,
  ksheet_installed = installs.KSheet ~= nil,
  seal_toggle = seal and seal.hotkeys and seal.hotkeys.toggle or nil,
  seal_start = seal and seal.start or nil,
  seal_loads = seal_loads,
  options_of = {
    EmmyLua = installs.EmmyLua,
    RecursiveBinder = installs.RecursiveBinder,
    Cherry = installs.Cherry,
    ReloadConfiguration = installs.ReloadConfiguration,
  },
}))
"""

MAIN_SCRIPT: Final = """
package.path = ""
package.cpath = ""
local events, errors, stops = {}, {}, {}
local function log(event) events[#events + 1] = event end

local modes = DATA.modes
for _, name in ipairs({ "input_source", "keys_help", "hyper", "bar" }) do
  local mode = modes[name] or "ok"
  if mode ~= "missing" then
    package.preload["modules." .. name] = function()
      log("require:" .. name)
      if mode == "require_error" then error("boom in " .. name .. " require", 0) end
      local module = {}
      stops[name] = function() end
      module.stop = stops[name]
      module.start = function()
        log("start:" .. name)
        if mode == "start_error" then error("boom in " .. name .. " start", 0) end
      end
      return module
    end
  end
end

hs = { showError = function(message) errors[#errors + 1] = message end }

dofile(DATA.main).start()

io.write(encode({
  events = events,
  errors = errors,
  shutdown_is_bar_stop = stops.bar ~= nil and hs.shutdownCallback == stops.bar,
  shutdown_is_nil = hs.shutdownCallback == nil,
}))
"""

SPOONS: Final = ["EmmyLua", "RecursiveBinder", "Cherry", "Seal", "ReloadConfiguration"]
MAIN_FAILURES: Final = ["require_error", "start_error", "missing"]


def _load(run_lua: RunLua, main: str = "ok", *, reload_absent: bool = False) -> Doc:
    data = {"init": INIT, "main": main, "reload_absent": reload_absent}
    return cast("Doc", run_lua(INIT_SCRIPT, data))


def _start(run_lua: RunLua, modes: dict[str, str] | None = None) -> Doc:
    return cast("Doc", run_lua(MAIN_SCRIPT, {"main": MAIN, "modes": modes or {}}))


def _events(result: Doc) -> list[str]:
    return cast("list[str]", result["events"])


def _errors(result: Doc) -> list[str]:
    return cast("list[str]", result["errors"])


class TestInitLoader:
    def test_it_installs_the_spoons_then_starts_the_modules_and_reloads_last(
        self, run_lua: RunLua
    ) -> None:
        result = _load(run_lua)

        assert _events(result) == [
            "loadSpoon:SpoonInstall",
            *[f"andUse:{name}" for name in SPOONS],
            "require:modules.main",
            "start:modules.main",
            "reload:start",
        ]
        assert _errors(result) == []

    def test_emmylua_is_the_first_spoon_installed_so_its_annotations_exist_before_the_rest(
        self, run_lua: RunLua
    ) -> None:
        installs = [event for event in _events(_load(run_lua)) if event.startswith("andUse:")]

        assert installs[0] == "andUse:EmmyLua"

    def test_spoons_are_installed_synchronously_because_the_modules_need_them_at_once(
        self, run_lua: RunLua
    ) -> None:
        result = _load(run_lua)

        assert result["sync_at_first_install"] is True

    def test_ksheet_is_not_installed_because_the_keys_help_module_replaces_it(
        self, run_lua: RunLua
    ) -> None:
        result = _load(run_lua)

        assert result["ksheet_installed"] is False
        assert "andUse:KSheet" not in _events(result)

    def test_seal_is_installed_between_cherry_and_reload_configuration(
        self, run_lua: RunLua
    ) -> None:
        installs = [event for event in _events(_load(run_lua)) if event.startswith("andUse:")]

        assert installs[-3:] == ["andUse:Cherry", "andUse:Seal", "andUse:ReloadConfiguration"]

    def test_seal_loads_exactly_the_apps_calc_pasteboard_and_useractions_plugins_once(
        self, run_lua: RunLua
    ) -> None:
        loads = cast("list[Doc]", _load(run_lua)["seal_loads"])

        assert loads == [
            {
                "receiver_is_seal": True,
                "plugins": ["apps", "calc", "pasteboard", "useractions"],
            }
        ]

    def test_seal_is_toggled_by_cmd_space(self, run_lua: RunLua) -> None:
        result = _load(run_lua)

        assert result.get("seal_toggle") == [["cmd"], "space"]

    def test_seal_is_started_so_its_hotkey_is_bound(self, run_lua: RunLua) -> None:
        result = _load(run_lua)

        assert result.get("seal_start") is True

    def test_every_other_spoon_is_installed_with_its_defaults(self, run_lua: RunLua) -> None:
        options = cast("Doc", _load(run_lua)["options_of"])

        assert options == dict.fromkeys(
            ["EmmyLua", "RecursiveBinder", "Cherry", "ReloadConfiguration"], False
        )

    def test_reload_configuration_is_installed_before_the_modules_but_started_after(
        self, run_lua: RunLua
    ) -> None:
        events = _events(_load(run_lua))

        assert events.index("andUse:ReloadConfiguration") < events.index("require:modules.main")
        assert events.count("reload:start") == 1
        assert events[-1] == "reload:start"

    @pytest.mark.parametrize("failure", MAIN_FAILURES)
    def test_reload_configuration_still_starts_last_when_modules_main_fails(
        self, run_lua: RunLua, failure: str
    ) -> None:
        events = _events(_load(run_lua, failure))

        assert events[-1] == "reload:start"
        assert events.count("reload:start") == 1

    @pytest.mark.parametrize(
        ("failure", "message"),
        [
            ("require_error", "boom in main require"),
            ("start_error", "boom in main start"),
            ("missing", "not found"),
        ],
    )
    def test_a_failing_modules_main_is_shown_once_with_its_cause_and_a_traceback(
        self, run_lua: RunLua, failure: str, message: str
    ) -> None:
        result = _load(run_lua, failure)

        (shown,) = _errors(result)
        assert shown.startswith("init.lua: modules.main failed to start: ")
        assert message in shown
        assert "stack traceback" in shown

    @pytest.mark.parametrize("main", ["ok", *MAIN_FAILURES])
    def test_without_the_reload_spoon_nothing_is_started_and_no_error_is_added(
        self, run_lua: RunLua, main: str
    ) -> None:
        result = _load(run_lua, main, reload_absent=True)

        assert "reload:start" not in _events(result)
        assert len(_errors(result)) == (0 if main == "ok" else 1)

    def test_without_the_reload_spoon_the_modules_still_start(self, run_lua: RunLua) -> None:
        events = _events(_load(run_lua, reload_absent=True))

        assert events[-2:] == ["require:modules.main", "start:modules.main"]


class TestMain:
    def test_every_module_loads_and_starts_in_order(self, run_lua: RunLua) -> None:
        result = _start(run_lua)

        assert _events(result) == [
            "require:input_source",
            "start:input_source",
            "require:keys_help",
            "start:keys_help",
            "require:bar",
            "start:bar",
        ]
        assert _errors(result) == []

    def test_a_module_that_is_commented_out_is_never_loaded(self, run_lua: RunLua) -> None:
        assert "require:hyper" not in _events(_start(run_lua))

    def test_the_shutdown_callback_is_the_bars_stop_when_it_started(self, run_lua: RunLua) -> None:
        result = _start(run_lua)

        assert result["shutdown_is_bar_stop"] is True

    @pytest.mark.parametrize("failure", MAIN_FAILURES)
    def test_a_failing_input_source_does_not_stop_the_bar(
        self, run_lua: RunLua, failure: str
    ) -> None:
        result = _start(run_lua, {"input_source": failure})

        assert "start:bar" in _events(result)
        assert result["shutdown_is_bar_stop"] is True
        assert len(_errors(result)) == 1
        assert "modules.input_source" in _errors(result)[0]

    @pytest.mark.parametrize("failure", MAIN_FAILURES)
    def test_a_failing_bar_does_not_stop_the_input_source_and_leaves_no_shutdown_callback(
        self, run_lua: RunLua, failure: str
    ) -> None:
        result = _start(run_lua, {"bar": failure})

        assert "start:input_source" in _events(result)
        assert result["shutdown_is_nil"] is True
        assert len(_errors(result)) == 1
        assert "modules.bar" in _errors(result)[0]

    def test_keys_help_starts_between_the_input_source_and_the_bar(self, run_lua: RunLua) -> None:
        starts = [event for event in _events(_start(run_lua)) if event.startswith("start:")]

        assert starts == ["start:input_source", "start:keys_help", "start:bar"]

    @pytest.mark.parametrize("failure", MAIN_FAILURES)
    def test_a_failing_keys_help_does_not_stop_the_other_modules(
        self, run_lua: RunLua, failure: str
    ) -> None:
        result = _start(run_lua, {"keys_help": failure})

        assert "start:input_source" in _events(result)
        assert "start:bar" in _events(result)
        assert result["shutdown_is_bar_stop"] is True
        assert len(_errors(result)) == 1
        assert "modules.keys_help" in _errors(result)[0]

    @pytest.mark.parametrize("failure", MAIN_FAILURES)
    @pytest.mark.parametrize("module", ["input_source", "bar"])
    def test_a_failing_neighbour_does_not_stop_keys_help(
        self, run_lua: RunLua, module: str, failure: str
    ) -> None:
        result = _start(run_lua, {module: failure})

        assert "start:keys_help" in _events(result)
        assert len(_errors(result)) == 1
        assert f"modules.{module}" in _errors(result)[0]

    @pytest.mark.parametrize(
        ("failure", "message"),
        [
            ("require_error", "boom in keys_help require"),
            ("start_error", "boom in keys_help start"),
        ],
    )
    def test_a_keys_help_failure_is_shown_once_with_its_cause_and_a_traceback(
        self, run_lua: RunLua, failure: str, message: str
    ) -> None:
        result = _start(run_lua, {"keys_help": failure})

        (shown,) = _errors(result)
        assert shown.startswith("modules.main: modules.keys_help failed to start: ")
        assert message in shown
        assert "stack traceback" in shown

    def test_a_keys_help_module_missing_while_a_deploy_is_still_copying_is_shown_not_raised(
        self, run_lua: RunLua
    ) -> None:
        result = _start(run_lua, {"keys_help": "missing"})

        (shown,) = _errors(result)
        assert "modules.keys_help" in shown
        assert "not found" in shown
        assert "start:bar" in _events(result)

    def test_every_module_failing_shows_one_error_each(self, run_lua: RunLua) -> None:
        failing = dict.fromkeys(["input_source", "keys_help", "bar"], "start_error")

        result = _start(run_lua, failing)

        assert len(_errors(result)) == 3
        assert result["shutdown_is_nil"] is True

    @pytest.mark.parametrize(
        ("failure", "message"),
        [
            ("require_error", "boom in bar require"),
            ("start_error", "boom in bar start"),
        ],
    )
    def test_the_error_is_shown_once_naming_the_module_with_the_cause_and_a_traceback(
        self, run_lua: RunLua, failure: str, message: str
    ) -> None:
        result = _start(run_lua, {"bar": failure})

        (shown,) = _errors(result)
        assert shown.startswith("modules.main: modules.bar failed to start: ")
        assert message in shown
        assert "stack traceback" in shown
        assert "start:input_source" in _events(result)

    def test_a_module_missing_while_a_deploy_is_still_copying_is_shown_not_raised(
        self, run_lua: RunLua
    ) -> None:
        result = _start(run_lua, {"bar": "missing"})

        (shown,) = _errors(result)
        assert "modules.bar" in shown
        assert "not found" in shown
        assert "stack traceback" in shown

    def test_when_every_module_fails_each_error_is_shown_and_start_still_returns(
        self, run_lua: RunLua
    ) -> None:
        result = _start(run_lua, {"input_source": "start_error", "bar": "require_error"})

        assert len(_errors(result)) == 2
        assert result["shutdown_is_nil"] is True

    def test_a_bar_whose_start_raised_is_not_registered_for_shutdown(self, run_lua: RunLua) -> None:
        result = _start(run_lua, {"bar": "start_error"})

        assert "start:bar" in _events(result)
        assert result["shutdown_is_bar_stop"] is False
        assert result["shutdown_is_nil"] is True
