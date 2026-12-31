-- Sole source of what both SketchyBar bars show: the top bar (sketchybar) and
-- the bottom bar (bottom_bar, a second instance), whose scripts only draw
-- hover outlines and send clicks and scrolls to Rift. Both bars are re-pushed
-- and Rift re-queried every TICK, so a restarted bar or a missed Rift event
-- heals within one tick.

local model = require("modules.bar_model")
local render = require("modules.bar_render")
local edge_model = require("modules.bar_edge")
local inbox_model = require("modules.bar_inbox")
local bottom = require("modules.bar_bottom")
local system = require("modules.bar_system")
local badges = require("modules.bar_badges")

local M = {}

local TICK = 2
-- The disk fills slowly, and the Bluetooth battery API is private and costly;
-- a change of the output device re-reads the headphones at once.
local SLOW_POLL = 60
local CPU_SAMPLE = 1.0
local REFRESH_DELAY = 0.05
local RESTART_MIN, RESTART_MAX = 2, 60

local HOME = os.getenv("HOME")
local RIFT_CLI = HOME .. "/.local/bin/rift-cli"
local RIFT_BUNDLE = "git.acsandmann.rift"

local EDGE_ITEM = "edge"
local EDGE_POLL = 15
local EDGE_METRICS_URL = "http://127.0.0.1:8888/metrics"
local EDGE_WATCH_STATE = HOME .. "/.local/state/otelbox/watch.json"

local INBOX_ITEM = "inbox"
local INBOX_DIR = HOME .. "/.local/state/inbox"
-- The item's click_script opens hammerspoon://inbox (sketchybarrc).
local INBOX_URL_EVENT = "inbox"
local HAMMERSPOON_BUNDLE_ID = "org.hammerspoon.Hammerspoon"

-- Written by configure_sketchybar.yml; re-read before every badge poll.
local BAR_SETTINGS = HOME .. "/.config/hammerspoon/bar.json"
local BADGE_STATE_DIR = HOME .. "/.local/state/bar"
local BADGE_STATE = BADGE_STATE_DIR .. "/badges.json"
local LSAPPINFO = "/usr/bin/lsappinfo"
-- A poll whose lsappinfo runs have not all answered by then is cut short.
local BADGE_TIMEOUT = 10

-- The symlink that names the second SketchyBar instance (configure_sketchybar.yml).
local BOTTOM_BAR = HOME .. "/.local/bin/bottom_bar"
local PUB_LEASE = HOME .. "/.local/state/pub-lease/lease.json"

-- Messengers never raise an activity mark: they signal on their own. Apps that
-- declare the social-networking category are caught by category; this list
-- holds the ones that declare another (Slack and Teams say "business").
local QUIET_BUNDLES = {
	["com.tinyspeck.slackmacgap"] = true,
	["com.microsoft.teams2"] = true,
	["com.hnc.Discord"] = true,
	["ru.keepcoder.Telegram"] = true,
	["org.telegram.desktop"] = true,
	["net.whatsapp.WhatsApp"] = true,
	["org.whispersystems.signal-desktop"] = true,
	["com.apple.MobileSMS"] = true,
}
local QUIET_CATEGORY = "public.app-category.social-networking"

local function find_sketchybar()
	for _, path in ipairs({ "/opt/homebrew/bin/sketchybar", "/usr/local/bin/sketchybar" }) do
		if hs.fs.attributes(path, "mode") == "file" then
			return path
		end
	end
	return nil
end

local sketchybar, bottom_bar
local state = model.new()
local view = {}
local snapshot = {}
local pub
local display_index = {}
local status = {}
-- nil until SketchyBar has answered. The rc declares the item only where the
-- edge runs, and a --set on an undeclared item must not reach the push.
local edge_declared
local edge
-- Likewise for the inbox item, which an rc older than this module lacks.
local inbox_declared
local inbox_entries = {}
local network, disk, headphones
local privacy = {}

local quiet_cache = {}
local function is_quiet(bundle_id)
	if bundle_id == nil then
		return false
	end
	local cached = quiet_cache[bundle_id]
	if cached ~= nil then
		return cached
	end
	local quiet = QUIET_BUNDLES[bundle_id] == true
	if not quiet then
		local info = hs.application.infoForBundleID(bundle_id)
		quiet = info ~= nil and info.LSApplicationCategoryType == QUIET_CATEGORY
	end
	quiet_cache[bundle_id] = quiet
	return quiet
end

-- One push at a time per bar; a push asked for meanwhile runs once after it,
-- with the state of that moment.
local function pusher(binary, build)
	local task, again
	local function run()
		if task ~= nil and task:isRunning() then
			again = true
			return
		end
		again = false
		task = hs.task.new(binary(), function()
			task = nil
			if again then
				run()
			end
		end, build())
		if not task:start() then
			task = nil
		end
	end
	return run
end

local function append(args, more)
	for _, v in ipairs(more) do
		args[#args + 1] = v
	end
	return args
end

local push_top = pusher(function()
	return sketchybar
end, function()
	local args = render.workspace_args(view, display_index)
	append(args, render.status_args(status))
	append(args, system.network_args(network))
	append(args, system.disk_args(disk))
	append(args, system.headphones_args(headphones))
	if edge_declared then
		append(args, render.edge_args(edge))
	end
	if inbox_declared then
		append(args, render.inbox_args(inbox_model.summarise(inbox_entries)))
	end
	return args
end)

local push_bottom = pusher(function()
	return bottom_bar
end, function()
	local args = bottom.window_args(bottom.window_slots(snapshot, display_index))
	append(args, system.privacy_args(privacy))
	return append(args, bottom.pub_args(pub))
end)

local function push()
	if sketchybar ~= nil then
		push_top()
	end
	if bottom_bar ~= nil then
		push_bottom()
	end
end

local displays_task
local function refresh_displays()
	if sketchybar == nil or (displays_task ~= nil and displays_task:isRunning()) then
		return
	end
	displays_task = hs.task.new(sketchybar, function(code, out)
		displays_task = nil
		if code ~= 0 then
			return
		end
		local ok, decoded = pcall(hs.json.decode, out)
		if ok and type(decoded) == "table" then
			display_index = render.display_index(decoded)
			push()
		end
	end, { "--query", "displays" })
	if not displays_task:start() then
		displays_task = nil
	end
end

local query_task, query_again
local function refresh_workspaces()
	if query_task ~= nil and query_task:isRunning() then
		query_again = true
		return
	end
	query_again = false
	query_task = hs.task.new(RIFT_CLI, function(code, out)
		query_task = nil
		if code == 0 then
			local ok, decoded = pcall(hs.json.decode, out)
			if ok and type(decoded) == "table" then
				view = model.update(state, decoded, is_quiet)
				snapshot = decoded
				push()
			end
		end
		if query_again then
			refresh_workspaces()
		end
	end, { "query", "workspaces" })
	if not query_task:start() then
		query_task = nil
	end
end

-- Leading-edge debounce: a burst of events yields one query REFRESH_DELAY
-- after its first event, and a steady stream cannot postpone it.
local refresh_timer = hs.timer.delayed.new(REFRESH_DELAY, refresh_workspaces)
local function schedule_refresh()
	if not refresh_timer:running() then
		refresh_timer:start()
	end
end

-- The subscriber never exits when Rift dies: rift-cli blocks on its Mach port
-- with no timeout and no dead-name notification. Rift's pid is therefore
-- checked every tick, and a new Rift gets a new subscriber.
local subscriber, restart_timer, rift_pid
local restart_delay = RESTART_MIN
local subscribe

local function schedule_subscribe()
	restart_timer = hs.timer.doAfter(restart_delay, subscribe)
	restart_delay = math.min(restart_delay * 2, RESTART_MAX)
end

subscribe = function()
	restart_timer = nil
	subscriber = hs.task.new(RIFT_CLI, function()
		subscriber = nil
		schedule_subscribe()
	end, function(_, out)
		if out ~= nil and out ~= "" then
			restart_delay = RESTART_MIN
			schedule_refresh()
		end
		return true
	end, { "subscribe", "mach", "*" })
	if subscriber:start() then
		schedule_refresh()
	else
		subscriber = nil
		schedule_subscribe()
	end
end

local function current_rift_pid()
	local app = hs.application.applicationsForBundleID(RIFT_BUNDLE)[1]
	return app and app:pid() or nil
end

local function check_rift()
	local pid = current_rift_pid()
	if pid == rift_pid then
		return
	end
	rift_pid = pid
	if pid == nil then
		return
	end
	restart_delay = RESTART_MIN
	if subscriber ~= nil then
		-- Its exit callback schedules the new subscriber.
		subscriber:terminate()
	elseif restart_timer ~= nil then
		restart_timer:stop()
		subscribe()
	end
end

local function read_battery()
	local percent = hs.battery.percentage()
	if percent == nil then
		return nil
	end
	return { percent = percent, charging = hs.battery.isCharging() == true }
end

local function read_network()
	local primary = hs.network.primaryInterfaces()
	local wifi = (hs.wifi.interfaces() or {})[1]
	local n = { primary = primary, wifi = wifi }
	if wifi ~= nil then
		-- nil while Hammerspoon has no Location Services access.
		n.ssid = hs.wifi.currentNetwork(wifi)
	end
	-- Only a tunnel hides the link under it, and listing every interface's
	-- addresses is not free.
	if system.is_tunnel(primary) then
		n.interfaces = {}
		for _, name in ipairs(hs.network.interfaces() or {}) do
			local details = hs.network.interfaceDetails(name)
			if details ~= nil and details.IPv4 ~= nil then
				n.interfaces[#n.interfaces + 1] = name
			end
		end
	end
	return system.network_state(n)
end

local function read_privacy()
	local p = { camera = false, mic = false }
	for _, camera in ipairs(hs.camera.allCameras() or {}) do
		if camera:isInUse() then
			p.camera = true
			break
		end
	end
	for _, device in ipairs(hs.audiodevice.allInputDevices() or {}) do
		if device:inUse() then
			p.mic = true
			break
		end
	end
	return p
end

local function read_headphones()
	local output = hs.audiodevice.defaultOutputDevice()
	if output == nil or output:transportType() ~= "Bluetooth" then
		return nil
	end
	local ok, devices = pcall(hs.battery.privateBluetoothBatteryInfo)
	return system.headphones_percent({ name = output:name(), bluetooth = true }, ok and devices or nil)
end

local function read_json(path)
	local file = io.open(path, "r")
	if file == nil then
		return nil
	end
	local content = file:read("a")
	file:close()
	local ok, decoded = pcall(hs.json.decode, content or "")
	return ok and decoded or nil
end

-- Replaced by a rename, so a reader never sees half a file.
local function write_badge_state(labels)
	hs.fs.mkdir(BADGE_STATE_DIR)
	local tmp = BADGE_STATE .. ".tmp"
	local file = io.open(tmp, "w")
	if file == nil then
		return
	end
	file:write(hs.json.encode(badges.document(labels, os.time()), true))
	file:close()
	os.rename(tmp, BADGE_STATE)
end

-- nil until the first poll of the current list has answered: the baseline.
local badge_labels
local badge_timer, badge_watchdog
local badge_tasks = {}

local poll_badges
local function schedule_badges(seconds)
	badge_timer = hs.timer.doAfter(seconds, poll_badges)
end

poll_badges = function()
	local settings = badges.settings(read_json(BAR_SETTINGS))
	if settings.poll == 0 or #settings.apps == 0 then
		-- Off: forget the baseline, and look at the settings again later.
		badge_labels = nil
		schedule_badges(badges.DEFAULT_POLL)
		return
	end
	local labels, pending = {}, #settings.apps
	local function done()
		pending = pending - 1
		if pending > 0 then
			return
		end
		badge_watchdog:stop()
		badge_tasks = {}
		local grown = badges.grown(badge_labels, labels)
		badge_labels = labels
		write_badge_state(labels)
		if next(grown) ~= nil and model.mark_apps(state, snapshot, grown) then
			refresh_workspaces()
		end
		schedule_badges(settings.poll)
	end
	badge_watchdog = hs.timer.doAfter(BADGE_TIMEOUT, function()
		for _, task in ipairs(badge_tasks) do
			if task:isRunning() then
				task:terminate()
			end
		end
	end)
	-- A read that tells nothing keeps the app's last label: a failed or cut
	-- lsappinfo, or empty output, which is what an app that is not running
	-- gives. Counting it as "no unread" would make the next read look like
	-- growth. An app first read that way starts from "".
	local function unknown(app)
		return badge_labels and badge_labels[app] or ""
	end
	for _, app in ipairs(settings.apps) do
		local task = hs.task.new(LSAPPINFO, function(code, out)
			if code ~= 0 or out == nil or not out:match("%S") then
				labels[app] = unknown(app)
			else
				labels[app] = badges.parse_label(out) or ""
			end
			done()
		end, { "info", "-only", "StatusLabel", app })
		if task:start() then
			badge_tasks[#badge_tasks + 1] = task
		else
			labels[app] = unknown(app)
			done()
		end
	end
end

local function slow_poll()
	disk = system.disk_percent(hs.host.volumeInformation())
	headphones = read_headphones()
	-- A stale answer can also look complete: after a disconnect it still lists
	-- the remaining display, under the arrangement number it had before.
	refresh_displays()
	push()
end

local function read_input()
	status.input = render.input_label(hs.keycodes.currentSourceID())
end

-- nil without a lease file, false when it cannot be decoded (bar_bottom.pub_state).
local function read_pub_lease()
	local file = io.open(PUB_LEASE, "r")
	if file == nil then
		return nil
	end
	local content = file:read("a")
	file:close()
	local ok, decoded = pcall(hs.json.decode, content or "")
	return ok and type(decoded) == "table" and decoded or false
end

local function read_watch_alerts()
	local file = io.open(EDGE_WATCH_STATE, "r")
	if file == nil then
		return {}
	end
	local content = file:read("a")
	file:close()
	local ok, decoded = pcall(hs.json.decode, content or "")
	-- The same epoch as watch.py's time.time().
	return edge_model.watch_alerts(ok and decoded or nil, hs.timer.secondsSinceEpoch())
end

-- hs.http cannot cancel a request: one still outstanding at the next poll
-- counts as no answer, and its late answer is ignored.
local edge_request_since
local function fetch_edge()
	local now = hs.timer.secondsSinceEpoch()
	if edge_request_since ~= nil then
		edge = edge_model.summarise(nil, {})
		push()
	end
	edge_request_since = now
	hs.http.asyncGet(EDGE_METRICS_URL, nil, function(code, body)
		if edge_request_since ~= now then
			return
		end
		edge_request_since = nil
		edge = edge_model.summarise(code == 200 and body or nil, read_watch_alerts())
		push()
	end)
end

-- SketchyBar is asked every poll which items exist, so a reloaded rc that adds
-- or drops one is followed, and a machine without the edge item never polls :8888.
local bar_task
local function poll_bar()
	if sketchybar == nil or (bar_task ~= nil and bar_task:isRunning()) then
		return
	end
	bar_task = hs.task.new(sketchybar, function(code, out)
		bar_task = nil
		if code ~= 0 then
			return
		end
		local ok, decoded = pcall(hs.json.decode, out)
		if not ok or type(decoded) ~= "table" then
			return
		end
		inbox_declared = edge_model.declared(decoded, INBOX_ITEM)
		edge_declared = edge_model.declared(decoded, EDGE_ITEM)
		if edge_declared then
			fetch_edge()
		end
	end, { "--query", "bar" })
	if not bar_task:start() then
		bar_task = nil
	end
end

local function read_inbox_file(name)
	local path = INBOX_DIR .. "/" .. name
	local file = io.open(path, "r")
	if file == nil then
		return nil
	end
	local content = file:read("a")
	file:close()
	local ok, decoded = pcall(hs.json.decode, content or "")
	return { document = ok and decoded or nil, mtime = hs.fs.attributes(path, "modification") }
end

local function read_inbox()
	local names = {}
	-- hs.fs.dir raises while the directory does not exist.
	local ok, iterator, dir = pcall(hs.fs.dir, INBOX_DIR)
	if ok and iterator ~= nil then
		for name in iterator, dir do
			names[#names + 1] = name
		end
	end
	return inbox_model.read_entries(names, read_inbox_file)
end

local function refresh_inbox()
	inbox_entries = read_inbox()
	push()
end

local function format_time(seconds)
	return os.date("%a %d %b %H:%M", math.floor(seconds))
end

local function dismiss(shown)
	for _, entry in ipairs(inbox_model.unchanged(shown, read_inbox_file)) do
		os.remove(INBOX_DIR .. "/" .. entry.file)
	end
	refresh_inbox()
end

-- The app in front when the list opened: inside the chooser's callback the
-- chooser may not have handed focus back to it yet.
local inbox_return_app

-- Blocks Hammerspoon while the alert is open, as hs.dialog.blockAlert would;
-- that one offers only two buttons.
local function show_entry(entry)
	hs.focus()
	local ok, button = hs.osascript.applescript(inbox_model.detail_script(entry, format_time))
	if inbox_return_app ~= nil then
		inbox_return_app:activate()
	end
	if not ok then
		return
	end
	if button == inbox_model.DISMISS then
		dismiss({ entry })
	elseif button == inbox_model.OPEN_LOG and entry.log ~= nil then
		hs.open(entry.log)
	end
end

-- The entries the open list shows: a choice acts on what was shown, not on
-- whatever arrived since.
local shown_entries = {}
local function on_inbox_choice(choice)
	local chosen = inbox_model.chosen(shown_entries, choice)
	if chosen == inbox_model.DISMISS_ALL then
		dismiss(shown_entries)
	elseif chosen ~= nil then
		show_entry(chosen)
	end
end

local inbox_chooser
local function open_inbox()
	refresh_inbox()
	if #inbox_entries == 0 then
		hs.alert.show(inbox_model.EMPTY)
		return
	end
	local front = hs.application.frontmostApplication()
	if front ~= nil and front:bundleID() == HAMMERSPOON_BUNDLE_ID then
		front = nil
	end
	inbox_return_app = front
	shown_entries = inbox_entries
	inbox_chooser:choices(inbox_model.choices(shown_entries, format_time))
	inbox_chooser:show()
end

local cpu_sampler
local function tick()
	status.ram = render.memory_percent(hs.host.vmStat())
	status.battery = read_battery()
	status.clock = os.date("%a %d %b %H:%M")
	network = read_network()
	privacy = read_privacy()
	pub = bottom.pub_state(read_pub_lease(), os.time())
	inbox_entries = read_inbox()
	-- The symlink exists only while Rift is the window manager. A push to a
	-- bar that is not running yet fails and is retried on the next tick.
	bottom_bar = hs.fs.attributes(BOTTOM_BAR, "mode") == "file" and BOTTOM_BAR or nil
	if cpu_sampler == nil or cpu_sampler:finished() then
		cpu_sampler = hs.host.cpuUsage(CPU_SAMPLE, function(result)
			local overall = result and result.overall
			if overall and overall.active == overall.active then -- not NaN
				status.cpu = overall.active
			end
		end)
	end
	if not render.displays_complete(display_index, snapshot) then
		refresh_displays()
	end
	check_rift()
	refresh_workspaces()
	push()
end

local tick_timer, edge_timer, slow_timer, screen_watcher, input_watcher

function M.start()
	sketchybar = find_sketchybar()
	if sketchybar == nil then
		return
	end
	read_input()

	inbox_chooser = hs.chooser.new(on_inbox_choice)
	inbox_chooser:placeholderText("Inbox")
	hs.urlevent.bind(INBOX_URL_EVENT, open_inbox)

	input_watcher = hs.distributednotifications.new(function()
		read_input()
		push()
	end, "com.apple.Carbon.TISNotifySelectedKeyboardInputSourceChanged")
	input_watcher:start()

	screen_watcher = hs.screen.watcher.new(function()
		refresh_displays()
		schedule_refresh()
	end)
	screen_watcher:start()

	rift_pid = current_rift_pid()
	refresh_displays()
	subscribe()
	tick_timer = hs.timer.doEvery(TICK, tick)
	tick()
	edge_timer = hs.timer.doEvery(EDGE_POLL, poll_bar)
	poll_bar()
	slow_timer = hs.timer.doEvery(SLOW_POLL, slow_poll)
	slow_poll()
	poll_badges()

	-- hs.audiodevice has one process-wide watcher; this module is its only user.
	hs.audiodevice.watcher.setCallback(function(event)
		if event == "dOut" then
			headphones = read_headphones()
			push()
		end
	end)
	hs.audiodevice.watcher.start()
end

-- Called on reload too (init.lua), so the subscriber process does not outlive
-- the Lua state that reads it.
function M.stop()
	refresh_timer:stop()
	for _, obj in pairs({
		tick_timer,
		edge_timer,
		slow_timer,
		restart_timer,
		screen_watcher,
		input_watcher,
		cpu_sampler,
	}) do
		obj:stop()
	end
	hs.urlevent.bind(INBOX_URL_EVENT, nil)
	hs.audiodevice.watcher.stop()
	hs.audiodevice.watcher.setCallback(nil)
	for _, timer in pairs({ badge_timer, badge_watchdog }) do
		timer:stop()
	end
	for _, task in ipairs(badge_tasks) do
		task:setCallback(nil)
		if task:isRunning() then
			task:terminate()
		end
	end
	badge_tasks = {}
	if subscriber ~= nil then
		local running = subscriber
		subscriber = nil
		running:setCallback(nil)
		running:terminate()
	end
end

return M
