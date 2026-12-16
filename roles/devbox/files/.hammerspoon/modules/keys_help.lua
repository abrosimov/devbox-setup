-- The keys help: Super+/ shows, in one overlay, the bindings of the deployed
-- ~/.config/rift/config.toml and the menu shortcuts of the app that was
-- frontmost when the keys were pressed; Escape or the same keys close it.
--
-- Both parts are cached, because reading them is the slow part of a show.
-- The Rift part is rebuilt only when the config's modification time or size
-- changes. An app's menus are read with the asynchronous getMenuItems (an
-- Accessibility walk of the whole menu bar) and kept per bundle id and
-- version, in memory and as JSON under ~/.local/state/hammerspoon/keys-help/,
-- so that a reload does not lose them. A show renders from the cache at once;
-- without one it says the menus are loading and fills them in when they
-- arrive. A cached app is read again in the background at most every
-- REFRESH_SECONDS, so menus that change while it runs catch up.
--
-- The cache is also warmed before the first show: WARM_DELAY_SECONDS after an
-- app is activated, and once for the frontmost app at start, its menus are read
-- through the same fetch when it has no usable record or the record is due.
-- The delay is a debounce: an activation cancels the warm-up still pending, so
-- Cmd+Tab through several apps reads only the one it stops on.

local model = require("modules.keys_help_model")
local menus = require("modules.keys_help_menus")

local M = {}

local HOME = os.getenv("HOME")
local CONFIG = HOME .. "/.config/rift/config.toml"
local CACHE_DIR = HOME .. "/.local/state/hammerspoon/keys-help"
local TOGGLE_KEY = "/"
local WIDTH, HEIGHT = 0.7, 0.8
local REFRESH_SECONDS = 600
-- A menu read that has not answered by then (the app quit, the Accessibility
-- walk hung) no longer blocks a new one.
local FETCH_TIMEOUT_SECONDS = 30
local WARM_DELAY_SECONDS = 1.5
-- Its menus are the overlay's own, never the ones the help is asked about.
local HAMMERSPOON_BUNDLE_ID = "org.hammerspoon.Hammerspoon"

-- Used only when the config cannot be read at start, so that the help can
-- still say why: Ctrl+Opt is the Super this repository deploys
-- (devbox_rift_super).
local FALLBACK_SUPER = { "ctrl", "alt" }

local view, toggle_hotkey, escape_hotkey
-- The application watcher, and the one warm-up waiting for its delay.
local app_watcher, warm_timer
-- The app the open view shows: { bundle_id, name, version }, or nil; and its
-- groups, nil while the view shows a message instead.
local shown_app, shown_groups
-- The Rift part: { modification, size, body }.
local rift_cache
-- bundle id -> cache record (see keys_help_menus.record).
local app_cache = {}
-- bundle id -> the start time of the read in flight; a fresh table each time,
-- so a late answer to an abandoned read cannot clear a newer one.
local fetching = {}

-- The file's text, or nil and the reason.
local function read_file(path)
	local file, err = io.open(path, "r")
	if file == nil then
		return nil, err
	end
	local content, read_err = file:read("a")
	file:close()
	if content == nil then
		return nil, read_err
	end
	return content
end

local function build_rift_body()
	local text, err = read_file(CONFIG)
	if text == nil then
		return model.body(model.error_model("Cannot read the Rift config: " .. tostring(err)))
	end
	local ok, result = pcall(function()
		return model.body(model.build(text))
	end)
	if not ok then
		return model.body(model.error_model("Cannot show the keys of " .. CONFIG .. ": " .. tostring(result)))
	end
	return result
end

-- The Rift part, rebuilt only when the config changed. Without file
-- attributes (no file, or no hs.fs) nothing is cached, so the error it shows
-- goes away as soon as the file is back.
local function rift_body()
	local ok, attrs = pcall(function()
		return hs.fs.attributes(CONFIG)
	end)
	if not ok or type(attrs) ~= "table" or attrs.mode ~= "file" then
		rift_cache = nil
		return build_rift_body()
	end
	if rift_cache ~= nil and rift_cache.modification == attrs.modification and rift_cache.size == attrs.size then
		return rift_cache.body
	end
	rift_cache = { modification = attrs.modification, size = attrs.size, body = build_rift_body() }
	return rift_cache.body
end

-- Disk cache -------------------------------------------------------------------

local function cache_path(bundle_id)
	local name = menus.file_name(bundle_id)
	return name and (CACHE_DIR .. "/" .. name) or nil
end

local function read_record(bundle_id)
	local path = cache_path(bundle_id)
	if path == nil then
		return nil
	end
	local text = read_file(path)
	if text == nil then
		return nil
	end
	local ok, record = pcall(function()
		return hs.json.decode(text)
	end)
	return ok and record or nil
end

local function ensure_dir(path)
	local sofar = ""
	for part in path:gmatch("[^/]+") do
		sofar = sofar .. "/" .. part
		if hs.fs.attributes(sofar, "mode") == nil then
			local ok, err = hs.fs.mkdir(sofar)
			if not ok then
				return nil, err
			end
		end
	end
	return true
end

-- Writes beside the file, then renames, so a reader never sees half a file.
local function write_record(record)
	local path = cache_path(record.bundle_id)
	if path == nil then
		return
	end
	local ok, err = pcall(function()
		local made, mkdir_err = ensure_dir(CACHE_DIR)
		if not made then
			error(mkdir_err, 0)
		end
		local tmp = path .. ".tmp"
		local file = assert(io.open(tmp, "w"))
		file:write(hs.json.encode(record))
		file:close()
		assert(os.rename(tmp, path))
	end)
	if not ok then
		print("keys_help: cannot cache the menus of " .. record.bundle_id .. ": " .. tostring(err))
	end
end

-- The usable record of the app, from memory or disk, or nil.
local function cached(app)
	local record = app_cache[app.bundle_id]
	if not menus.usable(record, app.bundle_id, app.version) then
		record = read_record(app.bundle_id)
		if not menus.usable(record, app.bundle_id, app.version) then
			return nil
		end
		app_cache[app.bundle_id] = record
	end
	return record
end

-- The page ---------------------------------------------------------------------

local function page(section)
	return model.page("Keys", rift_body() .. menus.html(section))
end

local function showing(app)
	return view ~= nil and shown_app ~= nil and shown_app.bundle_id == app.bundle_id
end

-- Reads the app's menus in the background and caches them. The open view is
-- updated only while it still shows this app: with the menus when they differ
-- from the groups it shows, so a refresh that finds nothing new leaves the
-- page and its scroll alone; with the failure only when it shows no groups.
local function fetch(app, handle)
	local now = os.time()
	local running = fetching[app.bundle_id]
	if running ~= nil and now >= running.started and now - running.started < FETCH_TIMEOUT_SECONDS then
		return
	end
	local this = { started = now }
	fetching[app.bundle_id] = this
	local function finish()
		if fetching[app.bundle_id] == this then
			fetching[app.bundle_id] = nil
		end
	end
	local function fail(reason)
		-- A newer read in flight still answers for the page.
		if showing(app) and shown_groups == nil and fetching[app.bundle_id] == nil then
			view:html(page(menus.failed(app.name, reason)))
		end
	end
	local function done(tree)
		finish()
		if type(tree) ~= "table" then
			fail("the app did not answer")
			return
		end
		local groups = menus.groups(tree, hs.application.menuGlyphs)
		local record = menus.record(app.bundle_id, app.version, app.name, groups, os.time())
		app_cache[app.bundle_id] = record
		write_record(record)
		if showing(app) and not menus.same_groups(shown_groups, groups) then
			shown_groups = groups
			view:html(page({ app = app.name, groups = groups }))
		end
	end
	local ok, err = pcall(function()
		handle:getMenuItems(function(tree)
			local done_ok, done_err = pcall(done, tree)
			if not done_ok then
				finish()
				fail(tostring(done_err))
			end
		end)
	end)
	if not ok then
		finish()
		fail(tostring(err))
	end
end

-- The app as { bundle_id, name, version }, or nil and its name when it has no
-- bundle id.
local function describe(handle)
	local app = { bundle_id = handle:bundleID(), name = handle:name() }
	if app.bundle_id == nil then
		return nil, app.name
	end
	local path = handle:path()
	if path ~= nil then
		app.version = menus.version(hs.application.infoForBundlePath(path))
	end
	return app
end

-- The frontmost app as { bundle_id, name, version } and its hs.application,
-- or nil and the reason.
local function frontmost()
	local handle = hs.application.frontmostApplication()
	if handle == nil then
		return nil, "No app is frontmost."
	end
	local app, name = describe(handle)
	if app == nil then
		return nil, (name or "The frontmost app") .. " has no bundle id, so its menus are not read."
	end
	return app, handle
end

-- Warm-up ----------------------------------------------------------------------

-- Reads the app's menus unless its cached record is usable and not yet due.
local function warm(handle)
	local app = describe(handle)
	if app == nil or app.bundle_id == HAMMERSPOON_BUNDLE_ID then
		return
	end
	local record = cached(app)
	if record ~= nil and not menus.due(record, os.time(), REFRESH_SECONDS) then
		return
	end
	fetch(app, handle)
end

local function cancel_warm()
	if warm_timer ~= nil then
		warm_timer:stop()
		warm_timer = nil
	end
end

-- Replaces any warm-up still waiting, so at most one is pending.
local function schedule_warm(handle)
	cancel_warm()
	if handle == nil then
		return
	end
	local this
	this = hs.timer.doAfter(WARM_DELAY_SECONDS, function()
		if warm_timer == this then
			warm_timer = nil
		end
		local ok, err = pcall(warm, handle)
		if not ok then
			print("keys_help: cannot warm the menu cache: " .. tostring(err))
		end
	end)
	warm_timer = this
end

local function on_application_event(_, event, handle)
	local ok, err = pcall(function()
		if event == hs.application.watcher.activated then
			schedule_warm(handle)
		end
	end)
	if not ok then
		print("keys_help: cannot schedule the menu warm-up: " .. tostring(err))
	end
end

-- The app part to show now: the section, the app, and, when its menus must be
-- read (missing from the cache, or due for a refresh), its hs.application.
local function app_section()
	local app, handle = frontmost()
	if app == nil then
		return { message = handle }
	end
	local record = cached(app)
	if record == nil then
		return menus.loading(app.name), app, handle
	end
	local section = { app = app.name, groups = record.groups }
	if menus.due(record, os.time(), REFRESH_SECONDS) then
		return section, app, handle
	end
	return section, app
end

-- The screen of the focused window, else the main screen.
local function target_frame()
	local win = hs.window.focusedWindow()
	local screen = win and win:screen() or hs.screen.mainScreen()
	local frame = screen:frame()
	local w, h = math.floor(frame.w * WIDTH), math.floor(frame.h * HEIGHT)
	return hs.geometry.rect(frame.x + (frame.w - w) // 2, frame.y + (frame.h - h) // 2, w, h)
end

local function hide()
	if escape_hotkey ~= nil then
		escape_hotkey:disable()
	end
	if view ~= nil then
		view:delete()
		view = nil
	end
	shown_app, shown_groups = nil, nil
end

local function show()
	-- First, before the overlay can change which app is frontmost.
	local ok, section, app, handle = pcall(app_section)
	if not ok then
		section, app, handle = menus.failed(nil, tostring(section)), nil, nil
	end
	shown_app, shown_groups = app, section.groups
	view = hs.webview
		.new(target_frame())
		:windowStyle({ "borderless" })
		:level(hs.drawing.windowLevels.floating)
		:allowTextEntry(false)
		:shadow(true)
		:html(page(section))
	view:show()
	escape_hotkey:enable()
	if handle ~= nil then
		fetch(app, handle)
	end
end

local function toggle()
	if view ~= nil then
		hide()
	else
		show()
	end
end

local function super_modifiers()
	local text = read_file(CONFIG)
	local super
	if text ~= nil then
		local ok, built = pcall(model.build, text)
		super = ok and built.super or nil
	end
	local mods = model.hotkey_modifiers(super)
	if mods == nil then
		print("keys_help: no usable Super in " .. CONFIG .. "; binding the help to Ctrl+Opt+/")
		mods = FALLBACK_SUPER
	end
	return mods
end

function M.start()
	escape_hotkey = hs.hotkey.new({}, "escape", hide)
	toggle_hotkey = hs.hotkey.bind(super_modifiers(), TOGGLE_KEY, toggle)
	app_watcher = hs.application.watcher.new(on_application_event)
	app_watcher:start()
	on_application_event(nil, hs.application.watcher.activated, hs.application.frontmostApplication())
end

function M.stop()
	hide()
	cancel_warm()
	if app_watcher ~= nil then
		app_watcher:stop()
		app_watcher = nil
	end
	if toggle_hotkey ~= nil then
		toggle_hotkey:delete()
	end
	if escape_hotkey ~= nil then
		escape_hotkey:delete()
	end
	toggle_hotkey, escape_hotkey = nil, nil
end

return M
