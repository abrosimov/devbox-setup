-- The bottom bar (~/.config/bottom_bar/sketchybarrc): the windows of the
-- workspace each display shows, and the pub lease.
--
-- Pure Lua (no hs.*), so it runs under plain `lua` in the tests.

local M = {}

-- The slots declared in ~/.config/bottom_bar/sketchybarrc.
M.WINDOW_SLOTS = 12

-- Kanagawa, as in modules/bar_render.lua.
local C = {
	slot = "0xff2a2a37", -- sumiInk2
	fg = "0xffdcd7ba", -- fujiWhite
	bg = "0xff1f1f28", -- sumiInk1
	accent = "0xff7e9cd8", -- crystalBlue
	warn = "0xffff9e3b", -- roninYellow
	alert = "0xffe46876", -- waveRed
}

local RIFT_CLI = '"$HOME/.local/bin/rift-cli"'

-- A pid or window index: a whole number that `%d` can format.
local function integer(value)
	return type(value) == "number" and value == math.floor(value) and value >= 0 and value < 2 ^ 53
end

local function text(value)
	return type(value) == "string" and value or ""
end

local function window_label(win)
	local app = text(win.app_name)
	if app == "" then
		app = text(win.bundle_id)
	end
	local title = text(win.title)
	if title == "" or title == app then
		return app ~= "" and app or "?"
	end
	if app == "" then
		return title
	end
	return app .. " · " .. title
end

-- Rift's window ID as `rift-cli execute window focus --window-id` takes it.
local function focus_script(win)
	local id = win.id
	if type(id) ~= "table" or not integer(id.pid) or not integer(id.idx) then
		return nil
	end
	return string.format(
		"click_script=%s execute window focus --window-id '{\"pid\":%d,\"idx\":%d}'",
		RIFT_CLI,
		math.floor(id.pid),
		math.floor(id.idx)
	)
end

-- Put before the label of a window Rift does not tile, so a window floated by
-- accident is seen at once; "F" is the letter the top bar uses for floating.
M.FLOATING_MARK = "[F] "

-- `workspaces` is the decoded `rift-cli query workspaces`; `display_index`
-- maps a display UUID to SketchyBar's arrangement index. Returns the windows
-- of every visible workspace whose display is known, in Rift's order, at most
-- WINDOW_SLOTS of them.
function M.window_slots(workspaces, display_index)
	local slots = {}
	for _, ws in ipairs(workspaces or {}) do
		local index = display_index and display_index[ws.display_uuid]
		if ws.is_active == true and index ~= nil then
			for _, win in ipairs(ws.windows or {}) do
				if #slots >= M.WINDOW_SLOTS then
					return slots
				end
				local click = focus_script(win)
				if click ~= nil then
					local floating = win.is_floating == true
					local label = window_label(win)
					slots[#slots + 1] = {
						display = index,
						label = floating and M.FLOATING_MARK .. label or label,
						focused = win.is_focused == true,
						floating = floating,
						click = click,
					}
				end
			end
		end
	end
	return slots
end

function M.window_args(slots)
	local args = {}
	local function add(...)
		for _, v in ipairs({ ... }) do
			args[#args + 1] = v
		end
	end
	for n = 1, M.WINDOW_SLOTS do
		local item = "win." .. n
		local slot = slots and slots[n]
		if slot == nil then
			add("--set", item, "drawing=off")
		else
			add(
				"--set",
				item,
				"drawing=on",
				"display=" .. tostring(slot.display),
				"label=" .. slot.label,
				"label.color=" .. (slot.focused and C.bg or slot.floating and C.warn or C.fg),
				"background.color=" .. (slot.focused and C.accent or C.slot),
				slot.click
			)
		end
	end
	return args
end

-- nf-fa-shield (U+F132), written as UTF-8 bytes: a private-use glyph is
-- invisible in most editors.
M.PUB_ICON = "\239\132\178"

-- The pub lease (~/.local/state/pub-lease/lease.json), read as the fish
-- greeting reads it: the phase the file records, never "the tunnel is on" from
-- its mere existence. `lease` is nil without a file, false when it cannot be
-- decoded, otherwise the decoded table; `now` is seconds since the epoch.
-- Returns nil when there is nothing to show, else { label, level }.
function M.pub_state(lease, now)
	if lease == nil then
		return nil
	end
	if type(lease) ~= "table" then
		return { label = "?", level = "alert" }
	end
	if lease.phase == "activating" then
		return { label = "…", level = "warn" }
	end
	if lease.phase == "restoring" then
		return { label = "↺", level = "warn" }
	end
	if lease.phase ~= "active" or type(lease.expires_at) ~= "number" or type(now) ~= "number" then
		return { label = "?", level = "alert" }
	end
	local remaining = math.floor(lease.expires_at - now)
	if remaining <= 0 then
		return { label = "expired", level = "warn" }
	end
	return {
		label = string.format("%dh%02dm", remaining // 3600, remaining % 3600 // 60),
		level = "ok",
	}
end

local PUB_COLOURS = { ok = C.accent, warn = C.warn, alert = C.alert }

function M.pub_args(state)
	if state == nil then
		return { "--set", "pub", "drawing=off" }
	end
	local colour = PUB_COLOURS[state.level] or C.fg
	return {
		"--set",
		"pub",
		"drawing=on",
		"icon=" .. M.PUB_ICON,
		"icon.color=" .. colour,
		"label=" .. state.label,
		"label.color=" .. colour,
	}
end

return M
