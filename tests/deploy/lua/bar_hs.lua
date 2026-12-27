-- Driver of test_bar_inbox_actions_lua.py, test_bar_displays_lua.py and of the badge poll tests of
-- test_bar_badges_lua.py: loads modules/bar.lua against a fake `hs` and starts it, so a test can
-- drive the inbox list and an entry's detail as the user does, or answer the commands the module
-- runs.
-- `world.tasks` lists every hs.task as { path, callback, args }, `world.timers` every one-shot
-- timer as { seconds, fn } and `world.repeating` maps the interval of a repeating timer to its
-- function; none of them runs until a test calls it.
-- DATA: root (the .hammerspoon directory), home (HOME for the run, with .local/state/inbox in it),
-- docs (file content -> the document hs.json.decode returns for it; any other content does not
-- decode), no_frontmost (hs.application.frontmostApplication() returns nil), bottom_bar (the
-- bottom bar's binary exists).
-- The test body follows this file and uses: `world` (what the module asked Hammerspoon to do; its
-- fields `answer` and `during` script the alert), put(name, content), exists(name), remaining(),
-- open_list() (the URL event of the bar item), choose(row) (a row picked in the chooser).
-- `world.front` names the app in front ("terminal" at the start; "hammerspoon" is Hammerspoon
-- itself, which hs.focus() brings to the front); `world.activations` lists the apps activated.
-- The alert returns false (Close is the cancel button, so it and Escape both end the script with an
-- error, as hs.osascript reports it) unless `world.answer` names another button;
-- `world.during()` runs while the alert is open.

package.path = DATA.root .. "/?.lua"
package.cpath = ""

local real_getenv = os.getenv
os.getenv = function(name)
	if name == "HOME" then
		return DATA.home
	end
	return real_getenv(name)
end

local inbox_dir = DATA.home .. "/.local/state/inbox"

local world = {
	front = "terminal",
	activations = {},
	opened = {},
	alerts = {},
	scripts = {},
	handlers = {},
	rows = nil,
	on_choice = nil,
	answer = nil,
	during = nil,
	front_during_alert = nil,
	tasks = {},
	timers = {},
	repeating = {},
}

local HAMMERSPOON_APP = "hammerspoon"

local function application(name)
	return {
		bundleID = function()
			if name == HAMMERSPOON_APP then
				return "org.hammerspoon.Hammerspoon"
			end
			return "com.example." .. name
		end,
		activate = function()
			world.activations[#world.activations + 1] = name
			world.front = name
		end,
	}
end

local function inert()
	local object = {}
	for _, method in ipairs({ "start", "stop", "terminate", "setCallback", "isRunning", "running" }) do
		object[method] = function()
			return method == "start"
		end
	end
	object.finished = function()
		return true
	end
	return object
end

local function names_in(directory)
	local names = {}
	local listing = io.popen('ls -A "' .. directory .. '"')
	for name in listing:lines() do
		names[#names + 1] = name
	end
	listing:close()
	return names
end

hs = {
	fs = {
		mkdir = function() end,
		attributes = function(path, key)
			if key == "mode" and (path:match("/sketchybar$") or DATA.bottom_bar and path:match("/bottom_bar$")) then
				return "file"
			end
			if key == "modification" then
				return 1000
			end
			return nil
		end,
		dir = function(path)
			local names, position = names_in(path), 0
			return function()
				position = position + 1
				return names[position]
			end, {}
		end,
	},
	json = {
		decode = function(content)
			local document = DATA.docs[content]
			if document == nil then
				error("not JSON", 0)
			end
			return document
		end,
	},
	application = {
		frontmostApplication = function()
			if DATA.no_frontmost then
				return nil
			end
			return application(world.front)
		end,
		applicationsForBundleID = function()
			return {}
		end,
		infoForBundleID = function()
			return nil
		end,
	},
	focus = function()
		world.front = HAMMERSPOON_APP
	end,
	osascript = {
		applescript = function(script)
			world.scripts[#world.scripts + 1] = script
			world.front_during_alert = world.front
			if world.during ~= nil then
				world.during()
			end
			if world.answer == nil then
				return false, nil, { OSAScriptErrorMessageKey = "User canceled." }
			end
			return true, world.answer, {}
		end,
	},
	open = function(path)
		world.opened[#world.opened + 1] = path
	end,
	alert = {
		show = function(message)
			world.alerts[#world.alerts + 1] = message
		end,
	},
	chooser = {
		new = function(callback)
			world.on_choice = callback
			return {
				placeholderText = function() end,
				choices = function(_, rows)
					world.rows = rows
				end,
				show = function() end,
			}
		end,
	},
	urlevent = {
		bind = function(name, handler)
			world.handlers[name] = handler
		end,
	},
	task = {
		-- A streaming task passes its stream callback before the arguments.
		new = function(path, callback, stream_or_args, args)
			world.tasks[#world.tasks + 1] = { path = path, callback = callback, args = args or stream_or_args }
			return inert()
		end,
	},
	timer = {
		doEvery = function(seconds, fn)
			world.repeating[seconds] = fn
			return inert()
		end,
		doAfter = function(seconds, fn)
			world.timers[#world.timers + 1] = { seconds = seconds, fn = fn }
			return inert()
		end,
		secondsSinceEpoch = function()
			return 0
		end,
		delayed = { new = inert },
	},
	host = {
		vmStat = function()
			return { memSize = 16, pageSize = 1 }
		end,
		cpuUsage = inert,
		volumeInformation = function()
			return {}
		end,
	},
	-- Offline, with no camera, microphone or output device.
	network = {
		primaryInterfaces = function()
			return false, false
		end,
	},
	wifi = {
		interfaces = function()
			return nil
		end,
	},
	camera = {
		allCameras = function()
			return {}
		end,
	},
	audiodevice = {
		allInputDevices = function()
			return {}
		end,
		defaultOutputDevice = function()
			return nil
		end,
		watcher = {
			setCallback = function() end,
			start = function() end,
			stop = function() end,
		},
	},
	battery = {
		percentage = function()
			return nil
		end,
		isCharging = function()
			return false
		end,
	},
	keycodes = {
		currentSourceID = function()
			return "com.apple.keylayout.US"
		end,
	},
	distributednotifications = { new = inert },
	screen = { watcher = { new = inert } },
	http = {
		asyncGet = function() end,
	},
}

local function put(name, content)
	local file = assert(io.open(inbox_dir .. "/" .. name, "w"))
	file:write(content)
	file:close()
end

local function exists(name)
	local file = io.open(inbox_dir .. "/" .. name, "r")
	if file == nil then
		return false
	end
	file:close()
	return true
end

local function remaining()
	local names = names_in(inbox_dir)
	table.sort(names)
	return names
end

require("modules.bar").start()

local function open_list()
	world.handlers.inbox()
end

local function choose(row)
	world.on_choice(row)
end
