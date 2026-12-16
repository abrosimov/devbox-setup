-- Driver of tests/deploy/test_keys_help_lua.py: runs modules/keys_help.lua against a fake `hs`.
-- DATA: root, home, clock, glyphs ([[code, text], ...]), main_frame, other_frame, focused, steps.
-- The fake records what the module asked Hammerspoon to do; every step ends with a snapshot.
-- Application events ("activate" steps) and timers ("fire_timers" steps) happen only when a step says so.

package.path = DATA.root .. "/?.lua"
package.cpath = ""

local printed, views, hotkeys, by_key = {}, {}, {}, {}
print = function(...)
	local parts = {}
	for i = 1, select("#", ...) do
		parts[i] = tostring((select(i, ...)))
	end
	printed[#printed + 1] = table.concat(parts, "\t")
end

local real_getenv = os.getenv
os.getenv = function(name)
	if name == "HOME" then
		return DATA.home
	end
	return real_getenv(name)
end

-- The one clock of a run: os.time() is the fake, every instant is an offset from DATA.clock.
local clock, clock_raises = DATA.clock, false
local real_time = os.time
os.time = function(spec)
	if spec ~= nil then
		return real_time(spec)
	end
	if clock_raises then
		error("clock unavailable", 0)
	end
	return clock
end

local renames = {}
local real_rename = os.rename
os.rename = function(from, to)
	local file = io.open(from, "r")
	local content
	if file ~= nil then
		content = file:read("a")
		file:close()
	end
	renames[#renames + 1] = { from = from, to = to, content = content }
	return real_rename(from, to)
end

local function json_decode(text)
	local pos = 1
	local escapes = { ['"'] = '"', ["\\"] = "\\", ["/"] = "/", b = "\b", f = "\f", n = "\n", r = "\r", t = "\t" }
	local function fail(message)
		error("json: " .. message .. " at " .. pos, 0)
	end
	local function skip()
		pos = text:find("%S", pos) or #text + 1
	end
	local value
	local function string_value()
		local out = {}
		pos = pos + 1
		while true do
			local char = text:sub(pos, pos)
			if char == "" then
				fail("unterminated string")
			elseif char == '"' then
				pos = pos + 1
				return table.concat(out)
			elseif char == "\\" then
				local escape = text:sub(pos + 1, pos + 1)
				if escape == "u" then
					out[#out + 1] = utf8.char(tonumber(text:sub(pos + 2, pos + 5), 16))
					pos = pos + 6
				elseif escapes[escape] ~= nil then
					out[#out + 1] = escapes[escape]
					pos = pos + 2
				else
					fail("bad escape")
				end
			else
				out[#out + 1] = char
				pos = pos + 1
			end
		end
	end
	local function collection(close, member)
		local result = {}
		pos = pos + 1
		skip()
		if text:sub(pos, pos) == close then
			pos = pos + 1
			return result
		end
		while true do
			member(result)
			skip()
			local delimiter = text:sub(pos, pos)
			pos = pos + 1
			if delimiter == close then
				return result
			elseif delimiter ~= "," then
				fail("expected , or " .. close)
			end
		end
	end
	function value()
		skip()
		local char = text:sub(pos, pos)
		if char == "{" then
			return collection("}", function(result)
				skip()
				if text:sub(pos, pos) ~= '"' then
					fail("expected a key")
				end
				local key = string_value()
				skip()
				if text:sub(pos, pos) ~= ":" then
					fail("expected :")
				end
				pos = pos + 1
				result[key] = value()
			end)
		elseif char == "[" then
			return collection("]", function(result)
				result[#result + 1] = value()
			end)
		elseif char == '"' then
			return string_value()
		elseif text:find("^true", pos) then
			pos = pos + 4
			return true
		elseif text:find("^false", pos) then
			pos = pos + 5
			return false
		elseif text:find("^null", pos) then
			pos = pos + 4
			return nil
		end
		local number = text:match("^-?%d+%.?%d*[eE]?[+-]?%d*", pos)
		if number == nil then
			fail("unexpected character")
		end
		pos = pos + #number
		return tonumber(number)
	end
	local result = value()
	skip()
	if pos <= #text then
		fail("trailing text")
	end
	return result
end

-- hs.fs: the real file system, except that the config's modification time and the answer of
-- attributes() on it are the test's to set.
local config_path = DATA.home .. "/.config/rift/config.toml"
local config_mtime, attributes_mode = 1, "ok"

local function file_mode(path)
	local file = io.open(path, "r")
	if file == nil then
		return nil
	end
	local first, err = file:read(0)
	file:close()
	if first == nil and err ~= nil then
		return "directory"
	end
	return "file"
end

local function file_size(path)
	local file = assert(io.open(path, "r"))
	local size = file:seek("end")
	file:close()
	return size
end

local function attributes(path, key)
	if path == config_path then
		if attributes_mode == "raise" then
			error("hs.fs is unavailable", 0)
		elseif attributes_mode == "nil" then
			return nil, "no such file"
		end
	end
	local mode = file_mode(path)
	if mode == nil then
		return nil, "No such file or directory"
	end
	local attrs = { mode = mode, modification = path == config_path and config_mtime or 0 }
	if mode == "file" then
		attrs.size = file_size(path)
	end
	if key ~= nil then
		return attrs[key]
	end
	return attrs
end

local function mkdir(path)
	if os.execute("mkdir '" .. path .. "' 2>/dev/null") then
		return true
	end
	return nil, "cannot create " .. path
end

local function new_hotkey(mods, key, callback, enabled)
	local hotkey = { mods = mods, key = key, callback = callback, enabled = enabled, deleted = false }
	function hotkey:enable()
		self.enabled = true
		return self
	end
	function hotkey:disable()
		self.enabled = false
		return self
	end
	function hotkey:delete()
		self.enabled = false
		self.deleted = true
	end
	hotkeys[#hotkeys + 1] = hotkey
	by_key[key] = hotkey
	return hotkey
end

local function new_view(frame)
	local view = { frame = frame, deleted = false, shown = false, pages = {} }
	function view:windowStyle(style)
		self.style = style
		return self
	end
	function view:level(level)
		self.window_level = level
		return self
	end
	function view:allowTextEntry(allowed)
		self.text_entry = allowed
		return self
	end
	function view:shadow(on)
		self.has_shadow = on
		return self
	end
	function view:html(page)
		self.page = page
		self.pages[#self.pages + 1] = page
		return self
	end
	function view:show()
		self.shown = true
		return self
	end
	function view:delete()
		self.deleted = true
	end
	views[#views + 1] = view
	return view
end

-- Apps: the frontmost one is set by a "front" step; getMenuItems parks its callback until a
-- "deliver" step answers it.
local fetch_log, pending, infos = {}, {}, {}
local front_app

local function new_app(spec)
	local app = {}
	function app:bundleID()
		if spec.bundle_id_error ~= nil then
			error(spec.bundle_id_error, 0)
		end
		return spec.bundle_id
	end
	function app:name()
		return spec.name
	end
	function app:path()
		return spec.path
	end
	function app:getMenuItems(callback)
		fetch_log[#fetch_log + 1] = spec.bundle_id
		if spec.fetch_error ~= nil then
			error(spec.fetch_error, 0)
		end
		pending[#pending + 1] = { bundle_id = spec.bundle_id, callback = callback, delivered = false }
	end
	return app
end

-- hs.application.watcher: events go only to watchers that were started and not stopped since.
local WATCHER_EVENTS = {
	launching = 0,
	launched = 1,
	terminated = 2,
	hidden = 3,
	unhidden = 4,
	activated = 5,
	deactivated = 6,
}
local watchers = {}

local function new_watcher(callback)
	local watcher = { callback = callback, running = false, starts = 0, stops = 0 }
	function watcher:start()
		self.running = true
		self.starts = self.starts + 1
		return self
	end
	function watcher:stop()
		self.running = false
		self.stops = self.stops + 1
		return self
	end
	watchers[#watchers + 1] = watcher
	return watcher
end

-- hs.timer.doAfter: a timer fires only on a "fire_timers" step, unless it was stopped first.
local timers = {}
local timers_raise = false

local function new_timer(delay, callback)
	if timers_raise then
		error("no timers", 0)
	end
	local timer = { delay = delay, callback = callback, stopped = false, fired = false }
	function timer:stop()
		self.stopped = true
		return self
	end
	timers[#timers + 1] = timer
	return timer
end

local function fire_timers()
	local due = {}
	for _, timer in ipairs(timers) do
		if not timer.stopped and not timer.fired then
			due[#due + 1] = timer
		end
	end
	for _, timer in ipairs(due) do
		if not timer.stopped then
			timer.fired = true
			timer.callback()
		end
	end
end

local function glyph_table(list)
	local glyphs = {}
	for _, pair in ipairs(list) do
		glyphs[pair[1]] = pair[2]
	end
	return glyphs
end

local main_screen = {
	frame = function()
		return DATA.main_frame
	end,
}
local other_screen = {
	frame = function()
		return DATA.other_frame
	end,
}

hs = {
	hotkey = {
		new = function(mods, key, callback)
			return new_hotkey(mods, key, callback, false)
		end,
		bind = function(mods, key, callback)
			return new_hotkey(mods, key, callback, true)
		end,
	},
	webview = { new = new_view },
	window = {
		focusedWindow = function()
			if DATA.focused then
				return {
					screen = function()
						return other_screen
					end,
				}
			end
			return nil
		end,
	},
	screen = {
		mainScreen = function()
			return main_screen
		end,
	},
	geometry = {
		rect = function(x, y, w, h)
			return { x = x, y = y, w = w, h = h }
		end,
	},
	drawing = { windowLevels = { floating = "floating-level" } },
	timer = { doAfter = new_timer },
	fnutils = {
		contains = function(list, value)
			for _, item in ipairs(list) do
				if item == value then
					return true
				end
			end
			return false
		end,
	},
	application = {
		frontmostApplication = function()
			return front_app
		end,
		infoForBundlePath = function(path)
			return infos[path]
		end,
		menuGlyphs = glyph_table(DATA.glyphs or {}),
		watcher = {
			new = new_watcher,
			activated = WATCHER_EVENTS.activated,
			deactivated = WATCHER_EVENTS.deactivated,
			launched = WATCHER_EVENTS.launched,
			terminated = WATCHER_EVENTS.terminated,
			hidden = WATCHER_EVENTS.hidden,
		},
	},
	fs = { attributes = attributes, mkdir = mkdir },
	json = { encode = encode, decode = json_decode },
}

local build_calls = 0
local keys_help

local function load_modules()
	for _, name in ipairs({ "keys_help", "keys_help_menus", "keys_help_model" }) do
		package.loaded["modules." .. name] = nil
	end
	local model = require("modules.keys_help_model")
	local real_build = model.build
	model.build = function(...)
		build_calls = build_calls + 1
		return real_build(...)
	end
	keys_help = require("modules.keys_help")
end

load_modules()

local function hotkey_state(hotkey)
	if hotkey == nil then
		return nil
	end
	return { enabled = hotkey.enabled, deleted = hotkey.deleted }
end

local function snapshot()
	local live, html_calls, undelivered = 0, 0, 0
	for _, view in ipairs(views) do
		html_calls = html_calls + #view.pages
		if not view.deleted then
			live = live + 1
		end
	end
	for _, call in ipairs(pending) do
		if not call.delivered then
			undelivered = undelivered + 1
		end
	end
	local pending_timers, stopped_timers, running_watchers, starts, stops = 0, 0, 0, 0, 0
	for _, timer in ipairs(timers) do
		if timer.stopped then
			stopped_timers = stopped_timers + 1
		elseif not timer.fired then
			pending_timers = pending_timers + 1
		end
	end
	for _, watcher in ipairs(watchers) do
		starts, stops = starts + watcher.starts, stops + watcher.stops
		if watcher.running then
			running_watchers = running_watchers + 1
		end
	end
	return {
		pending_timers = pending_timers,
		stopped_timers = stopped_timers,
		timers_created = #timers,
		watchers_created = #watchers,
		running_watchers = running_watchers,
		watcher_starts = starts,
		watcher_stops = stops,
		live_views = live,
		created_views = #views,
		html_calls = html_calls,
		fetches = #fetch_log,
		undelivered = undelivered,
		build_calls = build_calls,
		last_page = views[#views] and views[#views].page or nil,
		escape = hotkey_state(by_key["escape"]),
		toggle = hotkey_state(by_key["/"]),
	}
end

local function deliver(step)
	local index = step.index
	if index == nil then
		for i, call in ipairs(pending) do
			if not call.delivered then
				index = i
				break
			end
		end
	end
	local call = assert(pending[index], "nothing to deliver")
	call.delivered = true
	call.callback(step.tree)
end

-- Delivers one application event to every running watcher. An "activated" event also makes the
-- app frontmost, as Hammerspoon does, unless the step says "front = false".
local function activate(step)
	local handle = step.app and new_app(step.app) or nil
	local event = step.event or "activated"
	if event == "activated" and step.front ~= false then
		front_app = handle
		if step.app and step.app.path then
			infos[step.app.path] = step.app.info
		end
	end
	for _, watcher in ipairs(watchers) do
		if watcher.running then
			watcher.callback(step.app and step.app.name or nil, WATCHER_EVENTS[event], handle)
		end
	end
end

local snaps = {}
for _, step in ipairs(DATA.steps) do
	local op = step.op
	if op == "start" then
		keys_help.start()
	elseif op == "stop" then
		keys_help.stop()
	elseif op == "toggle" then
		by_key["/"].callback()
	elseif op == "escape" then
		by_key["escape"].callback()
	elseif op == "write" then
		local file = assert(io.open(config_path, "w"))
		file:write(step.text)
		file:close()
	elseif op == "break_build" then
		require("modules.keys_help_model").build = function()
			error("boom", 0)
		end
	elseif op == "front" then
		front_app = step.app and new_app(step.app) or nil
		if step.app and step.app.path then
			infos[step.app.path] = step.app.info
		end
	elseif op == "activate" then
		activate(step)
	elseif op == "timers_raise" then
		timers_raise = step.on
	elseif op == "fire_timers" then
		fire_timers()
	elseif op == "deliver" then
		deliver(step)
	elseif op == "advance" then
		clock = clock + step.seconds
	elseif op == "clock_raises" then
		clock_raises = step.on
	elseif op == "attributes" then
		attributes_mode = step.mode
	elseif op == "mtime" then
		config_mtime = step.value
	elseif op == "reload" then
		keys_help.stop()
		load_modules()
		keys_help.start()
	else
		error("unknown step " .. tostring(op))
	end
	snaps[#snaps + 1] = snapshot()
end

local views_out, hotkeys_out = {}, {}
for i, view in ipairs(views) do
	views_out[i] = {
		frame = view.frame,
		style = view.style,
		level = view.window_level,
		text_entry = view.text_entry,
		shadow = view.has_shadow,
		page = view.page,
		pages = view.pages,
		shown = view.shown,
		deleted = view.deleted,
	}
end
for i, hotkey in ipairs(hotkeys) do
	hotkeys_out[i] = {
		mods = hotkey.mods,
		key = hotkey.key,
		enabled = hotkey.enabled,
		deleted = hotkey.deleted,
	}
end
local timer_delays = {}
for i, timer in ipairs(timers) do
	timer_delays[i] = timer.delay
end

io.write(encode({
	snaps = snaps,
	views = views_out,
	hotkeys = hotkeys_out,
	printed = printed,
	fetch_log = fetch_log,
	renames = renames,
	timer_delays = timer_delays,
}))
