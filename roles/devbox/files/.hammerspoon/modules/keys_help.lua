-- The keys help: Super+/ shows an overlay with one tab for the bindings of the
-- deployed ~/.config/rift/config.toml and one tab per app with a window on the
-- current workspace (the active workspace on the display of the focused
-- window), in Rift's window order with floating windows last. An app tab lists
-- the app's windows there and its menu shortcuts; kitty's tab shows the maps of
-- ~/.config/kitty/kitty.conf instead, since that config clears every default.
-- The tab of the focused window's app is selected first. While the overlay is
-- open, ← / → and Tab / Shift+Tab switch tabs, 1–9 pick one, ↑ / ↓ and
-- PgUp / PgDn scroll it, and Escape or the same Super+/ close it.
--
-- The workspace comes from `rift-cli query workspaces`, run asynchronously;
-- the overlay opens when it answers, or after RIFT_TIMEOUT_SECONDS with the
-- frontmost app as the only app tab.
--
-- Every part is cached, because reading them is the slow part of a show. The
-- Rift and kitty parts are rebuilt only when their file's modification time or
-- size changes. An app's menus are read with the asynchronous getMenuItems (an
-- Accessibility walk of the whole menu bar) and kept per bundle id and
-- version, in memory and as JSON under ~/.local/state/hammerspoon/keys-help/,
-- so that a reload does not lose them. A show renders from the cache at once;
-- a tab without one says the menus are loading, and its panel alone is filled
-- in when they arrive, without reloading the page, so the selected tab and the
-- scroll survive. A cached app is read again in the background at most every
-- REFRESH_SECONDS, so menus that change while it runs catch up.
--
-- The cache is also warmed before the first show: WARM_DELAY_SECONDS after an
-- app is activated, and once for the frontmost app at start, its menus are read
-- through the same fetch when it has no usable record or the record is due.
-- The delay is a debounce: an activation cancels the warm-up still pending, so
-- Cmd+Tab through several apps reads only the one it stops on.

local model = require("modules.keys_help_model")
local menus = require("modules.keys_help_menus")
local kitty = require("modules.keys_help_kitty")
local tabs = require("modules.keys_help_tabs")

local M = {}

local HOME = os.getenv("HOME")
local CONFIG = HOME .. "/.config/rift/config.toml"
local KITTY_CONFIG = HOME .. "/.config/kitty/kitty.conf"
local RIFT_CLI = HOME .. "/.local/bin/rift-cli"
local CACHE_DIR = HOME .. "/.local/state/hammerspoon/keys-help"
local TOGGLE_KEY = "/"
local WIDTH, HEIGHT = 0.7, 0.8
local REFRESH_SECONDS = 600
-- A menu read that has not answered by then (the app quit, the Accessibility
-- walk hung) no longer blocks a new one.
local FETCH_TIMEOUT_SECONDS = 30
local WARM_DELAY_SECONDS = 1.5
-- Rift answers a query in milliseconds; one that has not answered by then is
-- not running, and the overlay opens without it.
local RIFT_TIMEOUT_SECONDS = 0.5
-- Its menus are the overlay's own, never the ones the help is asked about.
local HAMMERSPOON_BUNDLE_ID = "org.hammerspoon.Hammerspoon"

-- Used only when the config cannot be read at start, so that the help can
-- still say why: Ctrl+Opt is the Super this repository deploys
-- (devbox_rift_super).
local FALLBACK_SUPER = { "ctrl", "alt" }

local view, view_content, toggle_hotkey, escape_hotkey
-- The tab and scroll keys, enabled only while the overlay is visible.
local nav_hotkeys = {}
-- The application watcher, and the one warm-up waiting for its delay.
local app_watcher, warm_timer
-- The open view's tabs: { tabs, selected, by_bundle = { bundle id -> tab
-- index }, groups = { tab index -> the menu groups its panel shows, nil while
-- it shows a message } }, or nil.
local shown
-- The show waiting for Rift's answer: { front, display, frame, task, timer }.
local opening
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

-- A value built from the file at `path`, rebuilt only when the file's
-- modification time or size changed. Without file attributes (no file, or no
-- hs.fs) nothing is cached, so the error it shows goes away as soon as the
-- file is back.
local function file_cache(path, build)
	local cache
	return function()
		local ok, attrs = pcall(function()
			return hs.fs.attributes(path)
		end)
		if not ok or type(attrs) ~= "table" or attrs.mode ~= "file" then
			cache = nil
			return build()
		end
		if cache ~= nil and cache.modification == attrs.modification and cache.size == attrs.size then
			return cache.value
		end
		cache = { modification = attrs.modification, size = attrs.size, value = build() }
		return cache.value
	end
end

-- The Rift tab's panel.
local rift_body = file_cache(CONFIG, function()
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
end)

-- kitty's maps: { groups } or { groups = {}, error } (keys_help_kitty.build).
local kitty_model = file_cache(KITTY_CONFIG, function()
	local text, err = read_file(KITTY_CONFIG)
	if text == nil then
		return { groups = {}, error = "Cannot read " .. KITTY_CONFIG .. ": " .. tostring(err) }
	end
	return kitty.build(text)
end)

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

-- The open view ----------------------------------------------------------------

-- WKWebView loads a page asynchronously, so a script sent right after
-- view:html() (a menu read that fails at once, say) would run against the
-- blank document and be lost. Scripts wait here until the page has loaded.
local view_loaded, pending_js = true, {}

local function run_js(script)
	if view == nil then
		return
	end
	if not view_loaded then
		pending_js[#pending_js + 1] = script
		return
	end
	local ok, err = pcall(function()
		view:evaluateJavaScript(script)
	end)
	if not ok then
		print("keys_help: cannot update the overlay: " .. tostring(err))
	end
end

-- The HTML of an app tab's panel: the tab's name and windows around `section`
-- ({ groups } or { message }).
local function app_panel(tab, section)
	local full = {}
	for key, value in pairs(section) do
		full[key] = value
	end
	full.app = tab.name
	full.windows = tab.windows
	return menus.html(full)
end

-- The index of the open view's tab for the app, or nil.
local function showing(app)
	if view == nil or shown == nil then
		return nil
	end
	return shown.by_bundle[app.bundle_id]
end

local function set_panel(index, section)
	run_js(tabs.set_panel_js(index, app_panel(shown.tabs[index], section)))
end

-- Reads the app's menus in the background and caches them. The open view is
-- updated only while it has a tab for this app, and only that tab's panel:
-- with the menus when they differ from the groups it shows, so a refresh that
-- finds nothing new leaves the panel and its scroll alone; with the failure
-- only when it shows no groups.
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
		-- A newer read in flight still answers for the panel.
		local index = showing(app)
		if index ~= nil and shown.groups[index] == nil and fetching[app.bundle_id] == nil then
			set_panel(index, menus.failed(nil, reason))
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
		local index = showing(app)
		if index ~= nil and not menus.same_groups(shown.groups[index], groups) then
			shown.groups[index] = groups
			set_panel(index, { groups = groups })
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

-- Tabs -------------------------------------------------------------------------

local function no_bundle_id(name)
	return { message = (name or "The app") .. " has no bundle id, so its menus are not read." }
end

-- The running app of a tab: the frontmost one when it is that app, else the
-- one with the window's pid, else any with the bundle id.
local function tab_handle(tab, front)
	if front ~= nil and front.handle ~= nil and front.bundle_id == tab.bundle_id then
		return front.handle
	end
	if tab.pid ~= nil then
		local ok, handle = pcall(function()
			local found = hs.application.applicationForPID(tab.pid)
			return found ~= nil and found:bundleID() == tab.bundle_id and found or nil
		end)
		if ok and handle ~= nil then
			return handle
		end
	end
	local ok, handles = pcall(hs.application.applicationsForBundleID, tab.bundle_id)
	if ok and type(handles) == "table" then
		return handles[1]
	end
	return nil
end

-- An app tab's section ({ groups } or { message }) and, when its menus must be
-- read (missing from the cache, or due for a refresh), the app and its
-- hs.application.
local function app_section(tab, front)
	if tab.bundle_id == nil then
		return no_bundle_id(tab.name)
	end
	local handle = tab_handle(tab, front)
	if handle == nil then
		return menus.failed(nil, "the app is not running")
	end
	local app = describe(handle)
	if app == nil then
		return no_bundle_id(tab.name)
	end
	local record = cached(app)
	if record == nil then
		return menus.loading(nil), app, handle
	end
	local section = { groups = record.groups }
	if menus.due(record, os.time(), REFRESH_SECONDS) then
		return section, app, handle
	end
	return section
end

local function kitty_section()
	local parsed = kitty_model()
	return { groups = parsed.groups, message = parsed.error, empty = "kitty.conf has no key maps." }
end

-- The page of a show, the state of its tabs, and the menu reads it needs
-- ({ { app, handle } }).
local function build_show(snapshot, request)
	local built = tabs.build(snapshot, { display_uuid = request.display, front = request.front })
	local state = { tabs = built.tabs, selected = built.selected, by_bundle = {}, groups = {} }
	local panels, reads = {}, {}
	for n, tab in ipairs(built.tabs) do
		if tab.kind == "rift" then
			panels[n] = rift_body()
		elseif tab.kind == "kitty" then
			panels[n] = app_panel(tab, kitty_section())
		else
			local ok, section, app, handle = pcall(app_section, tab, request.front)
			if not ok then
				section, app, handle = menus.failed(nil, tostring(section)), nil, nil
			end
			if tab.bundle_id ~= nil then
				state.by_bundle[tab.bundle_id] = n
			end
			state.groups[n] = section.groups
			panels[n] = app_panel(tab, section)
			if handle ~= nil then
				reads[#reads + 1] = { app = app, handle = handle }
			end
		end
	end
	return tabs.page(built.tabs, panels, built.selected), state, reads
end

local function select_tab(index)
	if shown == nil or shown.tabs[index] == nil then
		return
	end
	shown.selected = index
	run_js(tabs.select_js(index))
end

local function step_tab(step)
	if shown ~= nil then
		select_tab(tabs.step(shown.selected, step, #shown.tabs))
	end
end

local function scroll(lines, pages)
	if shown ~= nil then
		run_js(tabs.scroll_js(lines, pages))
	end
end

-- A tab clicked in the page, posted by its script, so that the keys step from
-- the tab the user sees.
local function on_page_message(message)
	local ok, err = pcall(function()
		local index = type(message) == "table" and tonumber(message.body) or nil
		if shown ~= nil and index ~= nil and shown.tabs[index] ~= nil then
			shown.selected = index
		end
	end)
	if not ok then
		print("keys_help: cannot read the clicked tab: " .. tostring(err))
	end
end

-- Showing ----------------------------------------------------------------------

-- The screen of the focused window, else the main screen.
local function target_frame()
	local win = hs.window.focusedWindow()
	local screen = win and win:screen() or hs.screen.mainScreen()
	local frame = screen:frame()
	local w, h = math.floor(frame.w * WIDTH), math.floor(frame.h * HEIGHT)
	return hs.geometry.rect(frame.x + (frame.w - w) // 2, frame.y + (frame.h - h) // 2, w, h)
end

-- The UUID of the focused window's display, as Rift names displays, or nil.
local function focused_display()
	local ok, uuid = pcall(function()
		local win = hs.window.focusedWindow()
		local screen = win and win:screen()
		return screen and screen:getUUID()
	end)
	return ok and uuid or nil
end

-- The frontmost app as { bundle_id, name, handle }; one without a bundle id
-- as { name } alone; nil when no app is frontmost.
local function frontmost()
	local handle = hs.application.frontmostApplication()
	if handle == nil then
		return nil
	end
	local app, name = describe(handle)
	if app == nil then
		return { name = name or "The frontmost app" }
	end
	return { bundle_id = app.bundle_id, name = app.name, handle = handle }
end

-- A webview whose page can post the clicked tab back; without
-- hs.webview.usercontent, a plain one.
local function new_view(frame)
	view_content = nil
	pcall(function()
		local content = hs.webview.usercontent.new(tabs.MESSAGE_HANDLER)
		content:setCallback(on_page_message)
		view_content = content
	end)
	if view_content ~= nil then
		return hs.webview.new(frame, {}, view_content)
	end
	return hs.webview.new(frame)
end

local function hide()
	if escape_hotkey ~= nil then
		escape_hotkey:disable()
	end
	for _, hotkey in ipairs(nav_hotkeys) do
		hotkey:disable()
	end
	if view ~= nil then
		view:delete()
		view = nil
	end
	view_content = nil
	view_loaded, pending_js = true, {}
	shown = nil
end

local function show(request, snapshot)
	local ok, page, state, reads = pcall(build_show, snapshot, request)
	if not ok then
		local failed = { kind = "app", label = "?", windows = {} }
		local rift = { kind = "rift", label = "Rift" }
		page = tabs.page({ rift, failed }, { rift_body(), menus.html(menus.failed(nil, tostring(page))) }, 2)
		state, reads = { tabs = { rift, failed }, selected = 2, by_bundle = {}, groups = {} }, {}
	end
	shown = state
	view = new_view(request.frame)
		:windowStyle({ "borderless" })
		:level(hs.drawing.windowLevels.floating)
		:allowTextEntry(false)
		:shadow(true)
	-- Without a navigation callback nothing would ever say the page loaded, so
	-- scripts then run at once, as before.
	local this_view = view
	view_loaded, pending_js = true, {}
	if pcall(function()
		this_view:navigationCallback(function(action)
			if action ~= "didFinishNavigation" or view ~= this_view or view_loaded then
				return
			end
			view_loaded = true
			local queued = pending_js
			pending_js = {}
			for _, script in ipairs(queued) do
				run_js(script)
			end
		end)
	end) then
		view_loaded = false
	end
	view:html(page)
	view:show()
	escape_hotkey:enable()
	for _, hotkey in ipairs(nav_hotkeys) do
		hotkey:enable()
	end
	for _, read in ipairs(reads) do
		fetch(read.app, read.handle)
	end
end

local function stop_opening(request)
	if request.timer ~= nil then
		pcall(function()
			request.timer:stop()
		end)
	end
	if request.task ~= nil then
		pcall(function()
			if request.task:isRunning() then
				request.task:terminate()
			end
		end)
	end
end

-- Opens the overlay for the waiting show, with Rift's workspaces or nil.
local function finish_opening(request, snapshot)
	if opening ~= request then
		return
	end
	opening = nil
	stop_opening(request)
	show(request, snapshot)
end

local function cancel_opening()
	if opening ~= nil then
		local request = opening
		opening = nil
		stop_opening(request)
	end
end

local function on_rift_answer(request, code, out)
	if opening ~= request then
		return
	end
	local snapshot
	if code == 0 then
		local ok, decoded = pcall(hs.json.decode, out)
		if ok and type(decoded) == "table" then
			snapshot = decoded
		end
	end
	finish_opening(request, snapshot)
end

-- Captures what is focused, before the overlay can change it, then asks Rift
-- for the workspaces; the overlay opens when Rift answers or is given up on.
-- Without hs.task, or a rift-cli that does not start, it opens at once.
local function begin_show()
	local front_ok, front = pcall(frontmost)
	if not front_ok then
		print("keys_help: cannot read the frontmost app: " .. tostring(front))
		front = nil
	end
	local request = { front = front, display = focused_display(), frame = target_frame() }
	opening = request
	local ok = pcall(function()
		request.task = hs.task.new(RIFT_CLI, function(code, out)
			on_rift_answer(request, code, out)
		end, { "query", "workspaces" })
		if not request.task:start() then
			error("rift-cli did not start", 0)
		end
		request.timer = hs.timer.doAfter(RIFT_TIMEOUT_SECONDS, function()
			finish_opening(request, nil)
		end)
	end)
	if not ok then
		finish_opening(request, nil)
	end
end

-- Super+/ while Rift is being asked cancels the show.
local function toggle()
	if view ~= nil then
		hide()
	elseif opening ~= nil then
		cancel_opening()
	else
		begin_show()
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

-- The tab and scroll keys; scrolling repeats while its key is held.
local function bind_nav_hotkeys()
	local function add(mods, key, action, repeats)
		nav_hotkeys[#nav_hotkeys + 1] = hs.hotkey.new(mods, key, action, nil, repeats and action or nil)
	end
	add({}, "left", function()
		step_tab(-1)
	end)
	add({}, "right", function()
		step_tab(1)
	end)
	add({}, "tab", function()
		step_tab(1)
	end)
	add({ "shift" }, "tab", function()
		step_tab(-1)
	end)
	for n = 1, tabs.NUMBERED do
		add({}, tostring(n), function()
			select_tab(n)
		end)
	end
	add({}, "up", function()
		scroll(-1, 0)
	end, true)
	add({}, "down", function()
		scroll(1, 0)
	end, true)
	add({}, "pageup", function()
		scroll(0, -1)
	end, true)
	add({}, "pagedown", function()
		scroll(0, 1)
	end, true)
end

function M.start()
	escape_hotkey = hs.hotkey.new({}, "escape", hide)
	bind_nav_hotkeys()
	toggle_hotkey = hs.hotkey.bind(super_modifiers(), TOGGLE_KEY, toggle)
	app_watcher = hs.application.watcher.new(on_application_event)
	app_watcher:start()
	on_application_event(nil, hs.application.watcher.activated, hs.application.frontmostApplication())
end

function M.stop()
	cancel_opening()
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
	for _, hotkey in ipairs(nav_hotkeys) do
		hotkey:delete()
	end
	toggle_hotkey, escape_hotkey, nav_hotkeys = nil, nil, {}
end

return M
