-- The kitty tab of the keys help: reads ~/.config/kitty/kitty.conf as text and
-- turns its `map` lines into groups of shortcut rows, the shape the Rift part
-- and the menu part use ({ title, rows = { { key_text, action } } }). The
-- config sets `clear_all_shortcuts yes`, so these lines are every key kitty
-- has, and its menu would show only a subset of them.
--
-- Pure Lua (no hs.*), so it runs under plain `lua` in the tests.
--
-- Groups are the config's fold headings (`#: Keybindings — Tabs {{{` up to
-- `#: }}}`), with the "Keybindings — " prefix dropped. A row reads as the text
-- after the dash of the comment right above its map ("# Cmd+S — vsplit"),
-- else as the action itself. Lines that are not understood are skipped; the
-- parse never raises.

local M = {}

local DEFAULT_KITTY_MOD = "ctrl+shift"

-- Shown for a map line with no heading above it.
local NO_HEADING = "Other"

-- Modifiers in the order macOS menus show them and the menu part uses.
local MODIFIER_ORDER = { "ctrl", "alt", "shift", "cmd" }
local MODIFIER_NAMES = { ctrl = "Ctrl", alt = "Opt", shift = "Shift", cmd = "Cmd" }
local MODIFIERS = {
	ctrl = "ctrl",
	control = "ctrl",
	["⌃"] = "ctrl",
	alt = "alt",
	opt = "alt",
	option = "alt",
	["⌥"] = "alt",
	shift = "shift",
	["⇧"] = "shift",
	cmd = "cmd",
	command = "cmd",
	super = "cmd",
	["⌘"] = "cmd",
}

local KEY_NAMES = {
	left = "←",
	right = "→",
	up = "↑",
	down = "↓",
	page_up = "PgUp",
	page_down = "PgDn",
	home = "Home",
	["end"] = "End",
	insert = "Ins",
	tab = "⇥",
	enter = "↩",
	["return"] = "↩",
	kp_enter = "↩",
	escape = "Esc",
	esc = "Esc",
	space = "Space",
	backspace = "⌫",
	delete = "⌦",
	equal = "=",
	minus = "-",
	plus = "+",
	comma = ",",
	period = ".",
	slash = "/",
	backslash = "\\",
	semicolon = ";",
	apostrophe = "'",
	grave = "`",
	grave_accent = "`",
	left_bracket = "[",
	right_bracket = "]",
}

-- macOS virtual key codes of the US ANSI layout: kitty's `0x..` keys name the
-- physical key, so that a binding works on any input source.
local KEY_CODES = {
	[0x00] = "A",
	[0x01] = "S",
	[0x02] = "D",
	[0x03] = "F",
	[0x04] = "H",
	[0x05] = "G",
	[0x06] = "Z",
	[0x07] = "X",
	[0x08] = "C",
	[0x09] = "V",
	[0x0B] = "B",
	[0x0C] = "Q",
	[0x0D] = "W",
	[0x0E] = "E",
	[0x0F] = "R",
	[0x10] = "Y",
	[0x11] = "T",
	[0x12] = "1",
	[0x13] = "2",
	[0x14] = "3",
	[0x15] = "4",
	[0x16] = "6",
	[0x17] = "5",
	[0x18] = "=",
	[0x19] = "9",
	[0x1A] = "7",
	[0x1B] = "-",
	[0x1C] = "8",
	[0x1D] = "0",
	[0x1E] = "]",
	[0x1F] = "O",
	[0x20] = "U",
	[0x21] = "[",
	[0x22] = "I",
	[0x23] = "P",
	[0x24] = "↩",
	[0x25] = "L",
	[0x26] = "J",
	[0x27] = "'",
	[0x28] = "K",
	[0x29] = ";",
	[0x2A] = "\\",
	[0x2B] = ",",
	[0x2C] = "/",
	[0x2D] = "N",
	[0x2E] = "M",
	[0x2F] = ".",
	[0x30] = "⇥",
	[0x31] = "Space",
	[0x32] = "`",
	[0x33] = "⌫",
	[0x35] = "Esc",
}

-- `map` options that take their value as the next word rather than after `=`.
local OPTIONS_WITH_VALUE = {
	["--when-focus-on"] = true,
	["--mode"] = true,
	["--new-mode"] = true,
	["--on-unknown"] = true,
	["--on-action"] = true,
}

local function trim(s)
	return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

-- Keys -------------------------------------------------------------------------

local function modifier_list(text)
	local mods = {}
	for part in (text or ""):gmatch("[^+]+") do
		local mod = MODIFIERS[trim(part):lower()]
		if mod ~= nil then
			mods[#mods + 1] = mod
		end
	end
	return mods
end

local function display_key_name(key)
	local code = key:match("^0[xX](%x+)$")
	if code ~= nil then
		return KEY_CODES[tonumber(code, 16)] or key
	end
	local lower = key:lower()
	if KEY_NAMES[lower] ~= nil then
		return KEY_NAMES[lower]
	end
	if lower:match("^f%d%d?$") then
		return lower:upper()
	end
	if #key == 1 then
		return key:upper()
	end
	return key
end

-- One chord ("cmd+shift+0x01") as its modifier prefix ("Shift + Cmd") and
-- key ("S"). `kitty_mod` is the list the kitty_mod modifier stands for.
local function chord(text, kitty_mod)
	local parts = {}
	for part in text:gmatch("[^+]+") do
		parts[#parts + 1] = part
	end
	-- "ctrl++" or a bare "+": the split loses the plus key.
	if text:match("%+%+$") or text == "+" then
		parts[#parts + 1] = "+"
	end
	if #parts == 0 then
		return nil
	end
	local key = table.remove(parts)
	local present, unknown = {}, {}
	for _, part in ipairs(parts) do
		local lower = part:lower()
		if lower == "kitty_mod" then
			for _, mod in ipairs(kitty_mod) do
				present[mod] = true
			end
		elseif MODIFIERS[lower] ~= nil then
			present[MODIFIERS[lower]] = true
		else
			unknown[#unknown + 1] = part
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
	return table.concat(names, " + "), display_key_name(key)
end

local function join_key(prefix, key)
	if prefix == "" then
		return key
	end
	return prefix .. " + " .. key
end

-- The display of a map's key ("kitty_mod+t") as its modifier prefix and its
-- key. A sequence ("ctrl+a>b") is all key, its chords joined by commas, so it
-- never shares a prefix with another row.
local function key_parts(text, kitty_mod)
	local chords = {}
	for part in text:gmatch("[^>]+") do
		chords[#chords + 1] = part
	end
	if #chords == 1 then
		return chord(chords[1], kitty_mod)
	end
	if #chords == 0 then
		return nil
	end
	local shown = {}
	for _, part in ipairs(chords) do
		local prefix, key = chord(part, kitty_mod)
		if prefix == nil then
			return nil
		end
		shown[#shown + 1] = join_key(prefix, key)
	end
	return "", table.concat(shown, ", ")
end

-- "cmd+shift+0x01" -> "Shift + Cmd + S"; nil for an empty key.
function M.display_key(text, kitty_mod)
	if type(text) ~= "string" or trim(text) == "" then
		return nil
	end
	local prefix, key = key_parts(trim(text), modifier_list(kitty_mod or DEFAULT_KITTY_MOD))
	if prefix == nil then
		return nil
	end
	return join_key(prefix, key)
end

-- Lines ------------------------------------------------------------------------

-- "# Ctrl+B — back one character" -> "back one character", 1: the text after
-- the dash, up to the end of its first sentence or an opening parenthesis, and
-- how many keys the part before the dash names ("Cmd+Up / Cmd+Down" names
-- two), which is how many of the maps under it it describes. nil when the
-- comment has no dash after a short key part.
function M.comment_description(line)
	if type(line) ~= "string" then
		return nil
	end
	local text = trim((line:gsub("^%s*#+", "")))
	local before, after = text:match("^(.-)%s+—%s+(.+)$")
	if before == nil or before == "" or #before > 40 then
		return nil
	end
	-- A sentence ends at a full stop before a capital or at the end, so "e.g."
	-- and "v1.2" stay inside it.
	after = after:match("^(.-)%.%s+%u") or after:match("^(.-)%.$") or after
	after = after:match("^(.-)%s+%(") or after
	after = trim(after)
	if after == "" then
		return nil
	end
	local _, slashes = before:gsub("%s/%s", "")
	return after, slashes + 1
end

-- "Keybindings — Tabs" -> "Tabs".
local function heading_title(text)
	local title = trim(text)
	local rest = title:match("^[Kk]eybindings%s*—%s*(.+)$") or title:match("^[Kk]eybindings%s*[-:]%s*(.+)$")
	if rest ~= nil and trim(rest) ~= "" then
		title = trim(rest)
	end
	if title == "" then
		return NO_HEADING
	end
	return title
end

-- "goto_tab 1" -> "goto tab 1": only the action's own name is humanised.
local function humanise(action)
	local name, rest = action:match("^(%S+)(.*)$")
	if name == nil then
		return action
	end
	return (name:gsub("_", " ")) .. rest
end

-- A `map` line's key text and action, or nil.
local function parse_map(rest)
	local words = {}
	for start, word in rest:gmatch("()(%S+)") do
		words[#words + 1] = { start = start, word = word }
	end
	local n = 1
	while words[n] ~= nil and words[n].word:sub(1, 2) == "--" do
		local option = words[n].word
		if option:find("=", 1, true) == nil and OPTIONS_WITH_VALUE[option] then
			n = n + 2
		else
			n = n + 1
		end
	end
	local key, action = words[n], words[n + 1]
	if key == nil or action == nil then
		return nil
	end
	return key.word, trim(rest:sub(action.start))
end

-- The kitty_mod the file sets last (kitty resolves it for every map), or the
-- default.
local function kitty_mod_of(text)
	local value = DEFAULT_KITTY_MOD
	for raw in (text .. "\n"):gmatch("([^\n]*)\n") do
		local found = raw:gsub("\r$", ""):match("^%s*kitty_mod%s+(%S+)")
		if found ~= nil then
			value = found
		end
	end
	return value
end

local function is_ascii(text)
	return not text:find("[\128-\255]")
end

-- Raw groups { title, entries = { { prefix, last, raw, action } } } in file
-- order.
local function read_groups(text, kitty_mod)
	local groups, headings = {}, {}
	local current
	-- The description of the comment block above, and how many more maps it
	-- describes.
	local description, described, in_comment = nil, 0, false

	local function add(entry)
		local title = headings[#headings] or NO_HEADING
		if current == nil or current.title ~= title then
			current = { title = title, entries = {} }
			groups[#groups + 1] = current
		end
		current.entries[#current.entries + 1] = entry
	end

	for raw in (text .. "\n"):gmatch("([^\n]*)\n") do
		local line = raw:gsub("\r$", "")
		local opened = line:match("^%s*#:%s*(.-)%s*{{{%s*$")
		if opened ~= nil then
			headings[#headings + 1] = heading_title(opened)
			description, in_comment = nil, false
		elseif line:match("^%s*#:%s*}}}%s*$") then
			headings[#headings] = nil
			description, in_comment = nil, false
		elseif line:match("^%s*#:") then
			description, in_comment = nil, false
		elseif line:match("^%s*#") then
			-- Only the first line of a comment block describes the maps under it.
			if not in_comment then
				description, described = M.comment_description(line)
				described = described or 0
			end
			in_comment = true
		elseif line:match("^%s*$") then
			description, in_comment = nil, false
		else
			in_comment = false
			local rest = line:match("^%s*map%s+(.+)$")
			if rest == nil then
				description = nil
			else
				local ok, key, action = pcall(parse_map, rest)
				local shown = described > 0 and description or nil
				described = described - 1
				if ok and key ~= nil and action ~= "" and action:match("^%S+") ~= "no_op" then
					local prefix, last = key_parts(key, kitty_mod)
					if prefix ~= nil then
						add({ prefix = prefix, last = last, raw = action, action = shown or humanise(action) })
					end
				end
			end
		end
	end

	-- A map on a non-Latin letter whose action is also mapped on a Latin key
	-- with the same modifiers is left out: the config binds the ЙЦУКЕН letter
	-- only so that the key works on a Russian layout, and Cyrillic С next to
	-- Latin C would read as a duplicate.
	local latin = {}
	for _, group in ipairs(groups) do
		for _, entry in ipairs(group.entries) do
			if is_ascii(entry.last) then
				latin[entry.prefix .. "\0" .. entry.raw] = true
			end
		end
	end
	local kept = {}
	for _, group in ipairs(groups) do
		local entries = {}
		for _, entry in ipairs(group.entries) do
			if is_ascii(entry.last) or not latin[entry.prefix .. "\0" .. entry.raw] then
				entries[#entries + 1] = entry
			end
		end
		if #entries > 0 then
			group.entries = entries
			kept[#kept + 1] = group
		end
	end
	return kept
end

-- Rows -------------------------------------------------------------------------

local function digit_entry(entry)
	if not entry.last:match("^%d$") then
		return nil
	end
	local stem, number = entry.action:match("^(.-)(%d+)$")
	if stem == nil then
		return nil
	end
	return { digit = tonumber(entry.last), stem = stem, number = tonumber(number) }
end

-- Three or more maps that differ only in a digit key and the same number at
-- the end of the action ("Cmd + 1 goto tab 1" … "Cmd + 9 goto tab 9")
-- collapse into one "1…9" entry, as the Rift part collapses workspace keys.
local function collapse_digits(entries)
	local out = {}
	local n = 1
	while n <= #entries do
		local first = digit_entry(entries[n])
		local count = 1
		if first ~= nil then
			while entries[n + count] ~= nil do
				local nxt = digit_entry(entries[n + count])
				if
					nxt == nil
					or entries[n + count].prefix ~= entries[n].prefix
					or nxt.stem ~= first.stem
					or nxt.digit ~= first.digit + count
					or nxt.number ~= first.number + count
				then
					break
				end
				count = count + 1
			end
		end
		if first ~= nil and count >= 3 then
			local last = digit_entry(entries[n + count - 1])
			out[#out + 1] = {
				prefix = entries[n].prefix,
				last = first.digit .. "…" .. last.digit,
				action = first.stem .. first.number .. "…" .. last.number,
			}
			n = n + count
		else
			out[#out + 1] = entries[n]
			n = n + 1
		end
	end
	return out
end

-- One row per action, in first-seen order; a key mapped twice to it shows
-- once. Keys that share their modifiers read as "Cmd + ↑ / ↓".
local function build_rows(entries)
	local rows, by_action = {}, {}
	for _, entry in ipairs(collapse_digits(entries)) do
		local row = by_action[entry.action]
		if row == nil then
			row = { action = entry.action, parts = {} }
			by_action[entry.action] = row
			rows[#rows + 1] = row
		end
		row.parts[#row.parts + 1] = entry
	end
	for _, row in ipairs(rows) do
		local parts, seen = {}, {}
		for _, part in ipairs(row.parts) do
			local id = part.prefix .. "\0" .. part.last
			if not seen[id] then
				seen[id] = true
				parts[#parts + 1] = part
			end
		end
		local prefix, same = parts[1].prefix, true
		for _, part in ipairs(parts) do
			if part.prefix ~= prefix then
				same = false
			end
		end
		local keys = {}
		if same then
			for _, part in ipairs(parts) do
				keys[#keys + 1] = part.last
			end
			row.key_text = join_key(prefix, table.concat(keys, " / "))
		else
			for _, part in ipairs(parts) do
				keys[#keys + 1] = join_key(part.prefix, part.last)
			end
			row.key_text = table.concat(keys, " / ")
		end
		row.parts = nil
	end
	return rows
end

-- { groups = { { title, rows = { { key_text, action } } } } } for the text of
-- kitty.conf; adjacent maps under the same heading form one group. A text
-- that is not a string, or a parse that fails, gives { groups = {}, error }.
function M.build(text)
	if type(text) ~= "string" then
		return { groups = {}, error = "kitty.conf could not be read." }
	end
	local ok, result = pcall(function()
		local raw = read_groups(text, modifier_list(kitty_mod_of(text)))
		local groups = {}
		for _, group in ipairs(raw) do
			groups[#groups + 1] = { title = group.title, rows = build_rows(group.entries) }
		end
		return groups
	end)
	if not ok then
		return { groups = {}, error = "Cannot read the maps of kitty.conf: " .. tostring(result) }
	end
	return { groups = result }
end

return M
