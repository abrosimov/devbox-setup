-- The app part of the keys help: turns the menu tree of the frontmost app (the
-- shape hs.application:getMenuItems returns) into groups of shortcut rows, one
-- group per top-level menu, renders them like the Rift part, and checks the
-- records the help caches on disk.
--
-- Pure Lua (no hs.*), so it runs under plain `lua` in the tests. The glyph
-- table (hs.application.menuGlyphs) is passed in.

local model = require("modules.keys_help_model")

local M = {}

-- The record layout written to the cache; a record of another layout is
-- ignored and fetched again.
M.CACHE_FORMAT = 1

-- Shown between a submenu's title and its item's: "Font › Bold".
local SUBMENU = " › "

-- Modifiers in the order macOS menus show them, named as the Rift part names
-- them.
local MODIFIER_ORDER = { "ctrl", "alt", "shift", "cmd" }
local MODIFIER_NAMES = { ctrl = "Ctrl", alt = "Opt", shift = "Shift", cmd = "Cmd" }

local KEY_NAMES = { [" "] = "Space" }

local function is_text(value)
	return type(value) == "string" and value ~= ""
end

-- The modifiers of an item, ordered Ctrl, Opt, Shift, Cmd; a name this table
-- does not know follows them as written.
local function modifier_names(modifiers)
	if type(modifiers) ~= "table" then
		return {}
	end
	local present, unknown = {}, {}
	for _, mod in ipairs(modifiers) do
		if type(mod) == "string" then
			local lower = mod:lower()
			if MODIFIER_NAMES[lower] ~= nil then
				present[lower] = true
			elseif not present[lower] then
				present[lower] = true
				unknown[#unknown + 1] = mod
			end
		end
	end
	local names = {}
	for _, mod in ipairs(MODIFIER_ORDER) do
		if present[mod] then
			names[#names + 1] = MODIFIER_NAMES[mod]
		end
	end
	for _, mod in ipairs(unknown) do
		names[#names + 1] = mod
	end
	return names
end

-- The shortcut of one menu item as "Ctrl + Shift + Cmd + S", or nil when it
-- has none. The key is AXMenuItemCmdChar, else the glyph AXMenuItemCmdGlyph
-- names in `glyphs`.
function M.shortcut(item, glyphs)
	if type(item) ~= "table" then
		return nil
	end
	local key = item.AXMenuItemCmdChar
	if is_text(key) then
		key = KEY_NAMES[key] or key
	else
		local glyph = item.AXMenuItemCmdGlyph
		key = type(glyph) == "number" and type(glyphs) == "table" and glyphs[glyph] or nil
		if not is_text(key) then
			return nil
		end
	end
	local parts = modifier_names(item.AXMenuItemCmdModifiers)
	parts[#parts + 1] = key
	return table.concat(parts, " + ")
end

-- The items of a menu bar item or submenu: getMenuItems nests them one level
-- down, in AXChildren[1] (the menu itself).
local function children(node)
	local kids = node.AXChildren
	if type(kids) ~= "table" or type(kids[1]) ~= "table" then
		return nil
	end
	return kids[1]
end

local function collect(items, glyphs, path, rows, seen)
	for _, item in ipairs(items) do
		if type(item) == "table" then
			local title = is_text(item.AXTitle) and item.AXTitle or nil
			local sub = children(item)
			if sub ~= nil then
				collect(sub, glyphs, title and (path .. title .. SUBMENU) or path, rows, seen)
			elseif title ~= nil then
				local key_text = M.shortcut(item, glyphs)
				local action = path .. title
				local id = key_text and (key_text .. "\0" .. action)
				if key_text ~= nil and not seen[id] then
					seen[id] = true
					rows[#rows + 1] = { key_text = key_text, action = action }
				end
			end
		end
	end
end

-- Groups { title, rows = { { key_text, action } } } in menu-bar order, one per
-- top-level menu that has at least one shortcut. Items without a shortcut and
-- separators are left out; a disabled item is kept, since its shortcut still
-- exists. Anything that is not the expected shape is skipped.
function M.groups(tree, glyphs)
	local groups = {}
	if type(tree) ~= "table" then
		return groups
	end
	for _, menu in ipairs(tree) do
		if type(menu) == "table" then
			local items = children(menu)
			if items ~= nil then
				local rows = {}
				collect(items, glyphs, "", rows, {})
				if #rows > 0 then
					groups[#groups + 1] = {
						title = is_text(menu.AXTitle) and menu.AXTitle or "Menu",
						rows = rows,
					}
				end
			end
		end
	end
	return groups
end

-- HTML ---------------------------------------------------------------------------

local function header(app)
	return "<header><h1>" .. model.escape(is_text(app) and app or "Frontmost app") .. "</h1></header>"
end

-- Put before the title of a window Rift does not tile, as the bottom bar does.
M.FLOATING_MARK = "[F] "

-- The app's windows on the workspace, { { title, floating } }, as a list.
local function windows_html(windows)
	local out = { '<ul class="windows">' }
	for _, win in ipairs(windows) do
		if type(win) == "table" then
			local title = is_text(win.title) and win.title or "(untitled)"
			if win.floating == true then
				out[#out + 1] = '<li class="floating">' .. model.escape(M.FLOATING_MARK .. title) .. "</li>"
			else
				out[#out + 1] = "<li>" .. model.escape(title) .. "</li>"
			end
		end
	end
	out[#out + 1] = "</ul>"
	return table.concat(out)
end

-- The app part of the page for { app, groups } or { app, message }: the
-- header, the app's windows when `windows` lists any, and the groups, or the
-- message when there is one or when there are no groups (`empty` overrides
-- what that says).
function M.html(section)
	section = type(section) == "table" and section or { message = "No app to show." }
	local out = { header(section.app) }
	if type(section.windows) == "table" and #section.windows > 0 then
		out[#out + 1] = windows_html(section.windows)
	end
	if is_text(section.message) then
		out[#out + 1] = '<p class="note">' .. model.escape(section.message) .. "</p>"
	elseif type(section.groups) ~= "table" or #section.groups == 0 then
		local empty = is_text(section.empty) and section.empty or "No menu shortcuts."
		out[#out + 1] = '<p class="note">' .. model.escape(empty) .. "</p>"
	else
		out[#out + 1] = model.groups_html(section.groups)
	end
	return table.concat(out)
end

function M.loading(app)
	return { app = app, message = "Loading menu shortcuts…" }
end

function M.failed(app, reason)
	local message = "Cannot read the menus"
	if is_text(reason) then
		message = message .. ": " .. reason
	end
	return { app = app, message = message }
end

-- Cache --------------------------------------------------------------------------

-- A record to store: the groups and what they belong to.
function M.record(bundle_id, version, app, groups, now)
	return {
		format = M.CACHE_FORMAT,
		bundle_id = bundle_id,
		version = version,
		app = app,
		fetched_at = now,
		groups = groups,
	}
end

local function valid_groups(groups)
	if type(groups) ~= "table" then
		return false
	end
	for _, group in ipairs(groups) do
		if type(group) ~= "table" or type(group.title) ~= "string" or type(group.rows) ~= "table" then
			return false
		end
		for _, row in ipairs(group.rows) do
			if type(row) ~= "table" or type(row.key_text) ~= "string" or type(row.action) ~= "string" then
				return false
			end
		end
	end
	return true
end

-- Whether `record` (read back from disk, so of any shape) holds the menus of
-- this bundle at this version.
function M.usable(record, bundle_id, version)
	return type(record) == "table"
		and record.format == M.CACHE_FORMAT
		and record.bundle_id == bundle_id
		and record.version == version
		and type(record.fetched_at) == "number"
		and valid_groups(record.groups)
end

-- Whether a usable record is old enough to fetch again in the background.
function M.due(record, now, interval)
	return type(record) ~= "table"
		or type(record.fetched_at) ~= "number"
		or now - record.fetched_at >= interval
		or now < record.fetched_at
end

-- The cache file name of a bundle id: anything but letters, digits, dot,
-- hyphen and underscore becomes an underscore, so the id cannot leave the
-- cache directory. nil for an id that is not text.
function M.file_name(bundle_id)
	if not is_text(bundle_id) then
		return nil
	end
	local name = bundle_id:gsub("[^%w%.%-_]", "_")
	if name:match("^%.*$") then
		return nil
	end
	return name .. ".json"
end

-- "1.2 (345)" from an Info.plist table: the marketing version and the build,
-- whichever are there; nil when neither is.
function M.version(info)
	if type(info) ~= "table" then
		return nil
	end
	local short, build = info.CFBundleShortVersionString, info.CFBundleVersion
	short = (type(short) == "string" or type(short) == "number") and tostring(short) or nil
	build = (type(build) == "string" or type(build) == "number") and tostring(build) or nil
	if short == "" then
		short = nil
	end
	if build == "" then
		build = nil
	end
	if short ~= nil and build ~= nil and short ~= build then
		return short .. " (" .. build .. ")"
	end
	return short or build
end

local function same_rows(a, b)
	if #a ~= #b then
		return false
	end
	for n = 1, #a do
		if a[n].key_text ~= b[n].key_text or a[n].action ~= b[n].action then
			return false
		end
	end
	return true
end

-- Whether two group lists show the same page.
function M.same_groups(a, b)
	if type(a) ~= "table" or type(b) ~= "table" or #a ~= #b then
		return false
	end
	for n = 1, #a do
		if a[n].title ~= b[n].title or not same_rows(a[n].rows, b[n].rows) then
			return false
		end
	end
	return true
end

return M
