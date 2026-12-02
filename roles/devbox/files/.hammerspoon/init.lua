-- A stable loader: the deploy swaps ~/.hammerspoon/modules in one rename, so
-- whatever changes between deploys belongs in modules/main.lua, not here.
hs.loadSpoon("SpoonInstall")
spoon.SpoonInstall.use_syncinstall = true

-- Generate API annotations before starting filesystem watchers.
spoon.SpoonInstall:andUse("EmmyLua")

spoon.SpoonInstall:andUse("KSheet", { hotkeys = { toggle = { { "ctrl", "alt" }, "/" } } })
spoon.SpoonInstall:andUse("RecursiveBinder")
spoon.SpoonInstall:andUse("Cherry")
spoon.SpoonInstall:andUse("Seal", {
	fn = function(seal)
		seal:loadPlugins({ "apps", "calc", "pasteboard", "useractions" })
	end,
	hotkeys = { toggle = { { "cmd" }, "space" } },
	start = true,
})
spoon.SpoonInstall:andUse("ReloadConfiguration")

local ok, err = xpcall(function()
	require("modules.main").start()
end, debug.traceback)
if not ok then
	hs.showError("init.lua: modules.main failed to start: " .. tostring(err))
end

-- Last, so that the installs above do not trigger a reload, and whatever
-- modules.main did, so that a fix to it is picked up.
if spoon.ReloadConfiguration then
	spoon.ReloadConfiguration:start()
end
