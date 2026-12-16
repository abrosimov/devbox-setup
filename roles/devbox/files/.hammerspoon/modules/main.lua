local M = {}

-- Every module is isolated, so one that fails to load neither stops the others
-- nor the reload that picks up the fix. A failure is still reported the way an
-- uncaught error is (notification, Console, traceback).
local function start(name)
	local ok, result = xpcall(function()
		local module = require(name)
		module.start()
		return module
	end, debug.traceback)
	if not ok then
		hs.showError("modules.main: " .. name .. " failed to start: " .. tostring(result))
		return nil
	end
	return result
end

function M.start()
	start("modules.input_source")
	start("modules.keys_help")

	-- start("modules.hyper")

	local bar = start("modules.bar")
	if bar ~= nil then
		hs.shutdownCallback = bar.stop
	end
end

return M
