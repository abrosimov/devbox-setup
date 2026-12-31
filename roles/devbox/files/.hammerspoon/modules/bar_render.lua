-- Builds the `sketchybar` arguments for the whole bar from the workspace view
-- (modules/bar_model.lua) and the system readings. Item names match the ones
-- declared in ~/.config/sketchybar/sketchybarrc.
--
-- Pure Lua (no hs.*), so it runs under plain `lua` in the tests.

local M = {}

-- Kanagawa, as in the kitty theme and bordersrc; SketchyBar wants 0xAARRGGBB.
M.COLOURS = {
	bg = "0xff1f1f28", -- sumiInk1
	selection = "0xff363646", -- sumiInk3
	fg = "0xffdcd7ba", -- fujiWhite
	dim = "0xff727169", -- fujiGray
	accent = "0xff7e9cd8", -- crystalBlue
	warn = "0xffff9e3b", -- roninYellow
	alert = "0xffe46876", -- waveRed
	transparent = "0x00000000",
}

local C = M.COLOURS

-- Memory in use as Activity Monitor counts it: app memory (anonymous minus
-- purgeable) plus wired plus compressed, as a share of physical memory.
function M.memory_percent(vm)
	if type(vm) ~= "table" or not vm.memSize or vm.memSize <= 0 or not vm.pageSize then
		return nil
	end
	local app = (vm.anonymousPages or 0) - (vm.pagesPurgeable or 0)
	if app < 0 then
		app = 0
	end
	local pages = app + (vm.pagesWiredDown or 0) + (vm.pagesUsedByVMCompressor or 0)
	local percent = pages * vm.pageSize * 100 / vm.memSize
	return math.max(0, math.min(100, math.floor(percent + 0.5)))
end

local function load_colour(percent)
	if percent == nil then
		return C.dim
	end
	if percent >= 85 then
		return C.alert
	end
	if percent >= 60 then
		return C.warn
	end
	return C.fg
end

local function percent_label(percent)
	if percent == nil then
		return "--"
	end
	return string.format("%d%%", math.floor(percent + 0.5))
end

-- Nerd Font glyphs, written as UTF-8 bytes: a private-use glyph is invisible
-- in most editors. nf-oct-cpu (U+F4BC) and nf-fa-memory (U+EFC5).
M.CPU_ICON = "\239\146\188"
M.RAM_ICON = "\238\191\133"

local function workspace_colours(ws)
	if ws.focused then
		return C.bg, C.accent
	end
	if ws.marked then
		return C.warn, ws.visible and C.selection or C.transparent
	end
	if ws.visible then
		return C.fg, C.selection
	end
	if ws.occupied then
		return C.fg, C.transparent
	end
	return C.dim, C.transparent
end

-- `display_index` maps a display UUID to SketchyBar's arrangement index. A
-- workspace whose display is unknown is hidden rather than drawn on a guess.
function M.workspace_args(view, display_index)
	local args = {}
	local function add(...)
		for _, v in ipairs({ ... }) do
			args[#args + 1] = v
		end
	end
	for _, ws in ipairs(view or {}) do
		local item = "ws." .. ws.name
		local index = display_index and display_index[ws.display_uuid]
		if index == nil then
			add("--set", item, "drawing=off")
		else
			local fg, bg = workspace_colours(ws)
			add(
				"--set",
				item,
				"drawing=on",
				"display=" .. tostring(index),
				"label=" .. ws.name .. " " .. ws.layout,
				"label.color=" .. fg,
				"background.color=" .. bg
			)
		end
	end
	return args
end

-- `s` holds the readings; any of them may be nil when not yet known.
--   cpu, ram: percent; battery: { percent, charging } or nil without one;
--   clock, input: strings.
function M.status_args(s)
	s = s or {}
	-- The colour is judged on the rounded value the label shows.
	local cpu = s.cpu and math.floor(s.cpu + 0.5)
	local ram = s.ram and math.floor(s.ram + 0.5)
	local args = {
		"--set",
		"cpu",
		"icon=" .. M.CPU_ICON,
		"icon.color=" .. load_colour(cpu),
		"label=" .. percent_label(cpu),
		"label.color=" .. load_colour(cpu),
		"--set",
		"ram",
		"icon=" .. M.RAM_ICON,
		"icon.color=" .. load_colour(ram),
		"label=" .. percent_label(ram),
		"label.color=" .. load_colour(ram),
		"--set",
		"clock",
		"label=" .. (s.clock or ""),
		"--set",
		"input",
		"label=" .. (s.input or ""),
	}
	local b = s.battery
	if b == nil or b.percent == nil then
		args[#args + 1] = "--set"
		args[#args + 1] = "battery"
		args[#args + 1] = "drawing=off"
	else
		local percent = math.floor(b.percent + 0.5)
		local colour = C.fg
		if not b.charging and percent <= 20 then
			colour = C.alert
		end
		args[#args + 1] = "--set"
		args[#args + 1] = "battery"
		args[#args + 1] = "drawing=on"
		args[#args + 1] = "icon=" .. M.battery_icon(percent, b.charging)
		args[#args + 1] = "icon.color=" .. colour
		args[#args + 1] = string.format("label=%d%%", percent)
		args[#args + 1] = "label.color=" .. colour
	end
	return args
end

-- Nerd Font battery glyphs, as UTF-8 bytes for the same reason as CPU_ICON:
-- nf-fa-battery_empty .. battery_full (U+F244 .. U+F240), and nf-fa-bolt
-- (U+F0E7) while charging, since the label already gives the level.
M.BATTERY_ICONS = {
	empty = "\239\137\132",
	quarter = "\239\137\131",
	half = "\239\137\130",
	three_quarters = "\239\137\129",
	full = "\239\137\128",
}
M.BATTERY_CHARGING_ICON = "\239\131\167"

-- `percent` is the rounded level the label shows.
function M.battery_icon(percent, charging)
	if charging then
		return M.BATTERY_CHARGING_ICON
	end
	local I = M.BATTERY_ICONS
	if percent >= 88 then
		return I.full
	end
	if percent >= 63 then
		return I.three_quarters
	end
	if percent >= 38 then
		return I.half
	end
	if percent >= 13 then
		return I.quarter
	end
	return I.empty
end

-- nf-fa-upload (U+F093) from the bar's Nerd Font. Written as UTF-8 bytes: a
-- private-use glyph is invisible in most editors.
M.EDGE_ICON = "\239\130\147"

local EDGE_COLOURS = { ok = C.fg, warning = C.warn, critical = C.alert }

-- `e` is bar_edge.summarise's result, or nil before the first poll.
function M.edge_args(e)
	local label, colour = "--", C.dim
	if e ~= nil and e.state == "down" then
		label = "✕"
	elseif e ~= nil and e.state == "ok" then
		label = string.format("%d%%", e.percent)
		for _, marker in ipairs(e.markers or {}) do
			label = label .. " " .. marker
		end
		colour = EDGE_COLOURS[e.level] or C.fg
	end
	return {
		"--set",
		"edge",
		"icon=" .. M.EDGE_ICON,
		"icon.color=" .. colour,
		"label=" .. label,
		"label.color=" .. colour,
	}
end

-- nf-fa-inbox (U+F01C), as UTF-8 bytes for the same reason as EDGE_ICON.
M.INBOX_ICON = "\239\128\156"

local INBOX_COLOURS = { info = C.fg, warning = C.warn, critical = C.alert }

-- `s` is bar_inbox.summarise's result. The item is always shown; an empty inbox
-- shows the glyph alone, in the neutral colour.
function M.inbox_args(s)
	if s == nil or s.count == nil or s.count == 0 then
		return { "--set", "inbox", "icon=" .. M.INBOX_ICON, "icon.color=" .. C.fg, "label.drawing=off" }
	end
	local colour = INBOX_COLOURS[s.level] or C.fg
	return {
		"--set",
		"inbox",
		"icon=" .. M.INBOX_ICON,
		"icon.color=" .. colour,
		"label.drawing=on",
		"label=" .. string.format("%d", s.count),
		"label.color=" .. colour,
	}
end

-- SketchyBar's `--query displays` output decoded from JSON: UUID → arrangement-id.
function M.display_index(displays)
	local index = {}
	for _, d in ipairs(displays or {}) do
		if d.UUID and d["arrangement-id"] then
			index[d.UUID] = d["arrangement-id"]
		end
	end
	return index
end

-- Whether `display_index` covers every display the decoded `rift-cli query
-- workspaces` names. An empty index is never complete. A query made while
-- macOS is still rearranging displays can return the old set, and an index
-- built from it hides every workspace on the new ones until it is read again.
function M.displays_complete(display_index, workspaces)
	if display_index == nil or next(display_index) == nil then
		return false
	end
	for _, ws in ipairs(workspaces or {}) do
		if type(ws.display_uuid) == "string" and display_index[ws.display_uuid] == nil then
			return false
		end
	end
	return true
end

-- Short name of the current input source, from its source ID
-- ("com.apple.keylayout.Russian" → "RU", "com.apple.keylayout.ABC" → "EN").
function M.input_label(source_id)
	if type(source_id) ~= "string" or source_id == "" then
		return ""
	end
	local name = source_id:match("([^.]+)$") or source_id
	local known = { ABC = "EN", US = "EN", British = "EN", Russian = "RU", RussianWin = "RU" }
	if known[name] then
		return known[name]
	end
	if name:match("^Russian") then
		return "RU"
	end
	return name:sub(1, 2):upper()
end

return M
