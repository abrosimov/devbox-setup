-- The Rift part of the keys help: reads ~/.config/rift/config.toml as text
-- and turns its [keys] section and every [binding_modes.<name>] section into
-- groups of rows, then into HTML. It also owns the page around every part of
-- the help (M.page, the shared style), so the app's menu shortcuts
-- (keys_help_menus) look the same.
--
-- Pure Lua (no hs.*), so it runs under plain `lua` in the tests.
--
-- The TOML reader is deliberately partial and tolerant: it understands the
-- section headers, `key = value` lines with single-line inline values, comments
-- and blank lines. Anything else is skipped, never fatal.

local M = {}

-- Kanagawa, as in modules/bar_render.lua, written as CSS colours.
local C = {
	bg = "#1f1f28", -- sumiInk1
	panel = "#2a2a37", -- sumiInk2
	selection = "#363646", -- sumiInk3
	fg = "#dcd7ba", -- fujiWhite
	dim = "#727169", -- fujiGray
	accent = "#7e9cd8", -- crystalBlue
	warn = "#ff9e3b", -- roninYellow
}

-- The same colours for the other parts of the help (the tab bar).
M.COLOURS = C

-- The font the SketchyBar bars use (devbox_sketchybar_font).
M.FONT = "MesloLGS Nerd Font Mono"

-- A comment above a group longer than this is prose, not a title.
local MAX_TITLE = 32

-- Inline values --------------------------------------------------------------

local function skip_space(s, i)
	return s:match("^[ \t]*()", i)
end

local function utf8_char(code)
	if code < 0 or code > 0x10FFFF then
		return "?"
	end
	return utf8.char(code)
end

local ESCAPES = { b = "\b", t = "\t", n = "\n", f = "\f", r = "\r", ['"'] = '"', ["\\"] = "\\" }

local function parse_basic_string(s, i)
	local out = {}
	local pos = i + 1
	while pos <= #s do
		local c = s:sub(pos, pos)
		if c == '"' then
			return table.concat(out), pos + 1
		end
		if c == "\\" then
			local e = s:sub(pos + 1, pos + 1)
			if ESCAPES[e] ~= nil then
				out[#out + 1] = ESCAPES[e]
				pos = pos + 2
			elseif e == "u" or e == "U" then
				local width = e == "u" and 4 or 8
				local hex = s:sub(pos + 2, pos + 1 + width)
				if #hex ~= width or not hex:match("^%x+$") then
					return nil
				end
				out[#out + 1] = utf8_char(tonumber(hex, 16))
				pos = pos + 2 + width
			else
				return nil
			end
		else
			out[#out + 1] = c
			pos = pos + 1
		end
	end
	return nil
end

local parse_value

local function parse_key(s, i)
	local c = s:sub(i, i)
	if c == '"' then
		return parse_basic_string(s, i)
	end
	if c == "'" then
		local close = s:find("'", i + 1, true)
		if close == nil then
			return nil
		end
		return s:sub(i + 1, close - 1), close + 1
	end
	local bare, after = s:match("^([%w_%-%.]+)()", i)
	return bare, after
end

local function parse_table(s, i)
	local result = { kind = "table", keys = {}, values = {} }
	local pos = skip_space(s, i + 1)
	if s:sub(pos, pos) == "}" then
		return result, pos + 1
	end
	while true do
		local key, value
		key, pos = parse_key(s, pos)
		if key == nil then
			return nil
		end
		pos = skip_space(s, pos)
		if s:sub(pos, pos) ~= "=" then
			return nil
		end
		value, pos = parse_value(s, skip_space(s, pos + 1))
		if value == nil then
			return nil
		end
		if result.values[key] == nil then
			result.keys[#result.keys + 1] = key
		end
		result.values[key] = value
		pos = skip_space(s, pos)
		local c = s:sub(pos, pos)
		if c == "}" then
			return result, pos + 1
		end
		if c ~= "," then
			return nil
		end
		pos = skip_space(s, pos + 1)
	end
end

local function parse_array(s, i)
	local result = { kind = "array", items = {} }
	local pos = skip_space(s, i + 1)
	while true do
		if s:sub(pos, pos) == "]" then
			return result, pos + 1
		end
		local value
		value, pos = parse_value(s, pos)
		if value == nil then
			return nil
		end
		result.items[#result.items + 1] = value
		pos = skip_space(s, pos)
		local c = s:sub(pos, pos)
		if c == "]" then
			return result, pos + 1
		end
		if c ~= "," then
			return nil
		end
		pos = skip_space(s, pos + 1)
	end
end

-- Parses one inline value starting at `i`. Returns the value and the position
-- after it, or nil. Strings and numbers come back as Lua strings and numbers,
-- true/false as booleans, any other bare word as a string, inline tables as
-- { kind = "table", keys = { ...in order }, values = { key = value } } and
-- arrays as { kind = "array", items = { ... } }.
parse_value = function(s, i)
	i = skip_space(s, i or 1)
	local c = s:sub(i, i)
	if c == '"' then
		return parse_basic_string(s, i)
	end
	if c == "'" then
		local close = s:find("'", i + 1, true)
		if close == nil then
			return nil
		end
		return s:sub(i + 1, close - 1), close + 1
	end
	if c == "{" then
		return parse_table(s, i)
	end
	if c == "[" then
		return parse_array(s, i)
	end
	local number, after = s:match("^([+-]?%d[%d_]*%.?[%d_]*)()", i)
	if number ~= nil then
		local value = tonumber((number:gsub("_", "")))
		if value ~= nil then
			return value, after
		end
	end
	local word
	word, after = s:match("^([%w_%-]+)()", i)
	if word == nil then
		return nil
	end
	if word == "true" then
		return true, after
	end
	if word == "false" then
		return false, after
	end
	return word, after
end

-- The whole of `text` as one inline value, or nil.
function M.parse_value(text)
	if type(text) ~= "string" then
		return nil
	end
	local ok, value = pcall(parse_value, text, 1)
	if not ok then
		return nil
	end
	return value
end

-- Keys -----------------------------------------------------------------------

local MODIFIERS = {
	super = "Super",
	meta = "Cmd",
	cmd = "Cmd",
	command = "Cmd",
	alt = "Opt",
	opt = "Opt",
	option = "Opt",
	ctrl = "Ctrl",
	control = "Ctrl",
	shift = "Shift",
}

local KEY_NAMES = {
	comma = ",",
	minus = "-",
	equal = "=",
	semicolon = ";",
	enter = "↩",
	["return"] = "↩",
	tab = "⇥",
	escape = "Esc",
	slash = "/",
	period = ".",
	backslash = "\\",
	quote = "'",
	grave = "`",
	leftbracket = "[",
	rightbracket = "]",
	space = "Space",
	backspace = "⌫",
	delete = "⌦",
	left = "←",
	right = "→",
	up = "↑",
	down = "↓",
}

local function trim(s)
	return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

local function display_token(token)
	local lower = token:lower()
	if MODIFIERS[lower] ~= nil then
		return MODIFIERS[lower]
	end
	if KEY_NAMES[lower] ~= nil then
		return KEY_NAMES[lower]
	end
	if #token == 1 then
		return token:upper()
	end
	return token
end

-- "super + Shift + Comma" -> { "Super", "Shift", "," }.
function M.key_tokens(key)
	local tokens = {}
	for part in (key or ""):gmatch("[^+]+") do
		local token = trim(part)
		if token ~= "" then
			tokens[#tokens + 1] = display_token(token)
		end
	end
	-- "super + +" or a bare "+" key: the split loses it.
	if (key or ""):match("%+%s*%+") or trim(key or "") == "+" then
		tokens[#tokens + 1] = "+"
	end
	return tokens
end

function M.display_key(key)
	return table.concat(M.key_tokens(key), " + ")
end

-- The Super combination as written in [modifier_combinations], for display:
-- "Ctrl + Alt" -> "Ctrl + Opt".
function M.display_modifiers(text)
	if type(text) ~= "string" or trim(text) == "" then
		return nil
	end
	return M.display_key(text)
end

local HOTKEY_MODIFIERS = {
	ctrl = "ctrl",
	control = "ctrl",
	alt = "alt",
	opt = "alt",
	option = "alt",
	meta = "cmd",
	cmd = "cmd",
	command = "cmd",
	shift = "shift",
}

-- The Super combination as hs.hotkey modifiers: "Ctrl + Alt" -> { "ctrl", "alt" }.
-- nil when it is empty or names something that is not a modifier.
function M.hotkey_modifiers(text)
	if type(text) ~= "string" then
		return nil
	end
	local mods, seen = {}, {}
	for part in text:gmatch("[^+]+") do
		local token = trim(part):lower()
		if token ~= "" then
			local mod = HOTKEY_MODIFIERS[token]
			if mod == nil then
				return nil
			end
			if not seen[mod] then
				seen[mod] = true
				mods[#mods + 1] = mod
			end
		end
	end
	if #mods == 0 then
		return nil
	end
	return mods
end

-- Actions --------------------------------------------------------------------

local function humanise(name)
	return (tostring(name):gsub("_", " "))
end

local function basename(path)
	return tostring(path):match("([^/]+)/*$") or tostring(path)
end

-- The app an exec command starts: the argument after `-a` (open -a <App>),
-- else the executable's basename.
local function launched_app(command)
	if type(command) == "string" then
		local first = command:match("^%s*(%S+)")
		return first and basename(first) or command
	end
	if type(command) ~= "table" or command.kind ~= "array" then
		return "?"
	end
	local items = command.items
	for n = 1, #items - 1 do
		if items[n] == "-a" and type(items[n + 1]) == "string" then
			return items[n + 1]
		end
	end
	if type(items[1]) == "string" then
		return basename(items[1])
	end
	return "?"
end

local function value_text(value)
	if type(value) == "string" or type(value) == "number" then
		return tostring(value)
	end
	if type(value) == "boolean" then
		return value and "on" or "off"
	end
	if type(value) == "table" and value.kind == "array" then
		local parts = {}
		for _, item in ipairs(value.items) do
			parts[#parts + 1] = value_text(item)
		end
		return table.concat(parts, ", ")
	end
	if type(value) == "table" and value.kind == "table" then
		local parts = {}
		for _, key in ipairs(value.keys) do
			local v = value.values[key]
			if v == true then
				parts[#parts + 1] = humanise(key)
			elseif v ~= false then
				parts[#parts + 1] = humanise(key) .. " " .. value_text(v)
			end
		end
		return table.concat(parts, ", ")
	end
	return "?"
end

local function workspace_label(arg)
	-- Rift counts workspaces from 0; the bar and the keys count from 1.
	if type(arg) == "number" then
		return tostring(math.floor(arg) + 1)
	end
	return value_text(arg)
end

local function signed(n)
	if type(n) ~= "number" then
		return value_text(n)
	end
	return (n > 0 and "+" or "") .. tostring(n)
end

-- Phrases for the actions this config uses; anything else reads as its
-- humanised name followed by its argument.
local PHRASES = {
	move_focus = function(arg)
		return "focus " .. value_text(arg)
	end,
	move_node = function(arg)
		return "move window " .. value_text(arg)
	end,
	join_window = function(arg)
		return "join window " .. value_text(arg)
	end,
	switch_to_workspace = function(_, ws)
		return "switch to workspace " .. ws
	end,
	move_window_to_workspace = function(_, ws)
		return "move window to workspace " .. ws
	end,
	resize_window_grow = function()
		return "grow window"
	end,
	resize_window_shrink = function()
		return "shrink window"
	end,
	toggle_window_floating = function()
		return "toggle floating"
	end,
	adjust_master_count = function(arg)
		if type(arg) == "table" and arg.kind == "table" and arg.values.delta ~= nil then
			return "master count " .. signed(arg.values.delta)
		end
		return "adjust master count " .. value_text(arg)
	end,
	move_workspace_to_display = function(arg)
		if type(arg) == "table" and arg.kind == "table" and type(arg.values.selector) == "string" then
			return "move workspace to " .. arg.values.selector .. " display"
		end
		return "move workspace to display " .. value_text(arg)
	end,
	binding_mode = function(arg)
		if arg == "default" then
			return "leave mode"
		end
		return "enter " .. value_text(arg) .. " mode"
	end,
	exec = function(arg)
		return "launch " .. launched_app(arg)
	end,
}

-- `ws` overrides the workspace label (a collapsed run shows "1…9").
local function describe_named(name, arg, ws)
	local phrase = PHRASES[name]
	if phrase ~= nil then
		return phrase(arg, ws or workspace_label(arg))
	end
	if arg == nil then
		return humanise(name)
	end
	return humanise(name) .. " " .. (ws or value_text(arg))
end

-- A single action as { name, arg }: a bare string, or a one-key table.
local function single_action(action)
	if type(action) == "string" then
		return action, nil
	end
	if type(action) == "table" and action.kind == "table" and #action.keys >= 1 then
		local name = action.keys[1]
		return name, action.values[name]
	end
	return nil
end

-- Human text for a binding's action; arrays read as "a then b".
function M.describe(action)
	if type(action) == "table" and action.kind == "array" then
		local parts = {}
		for _, item in ipairs(action.items) do
			parts[#parts + 1] = M.describe(item)
		end
		return table.concat(parts, " then ")
	end
	local name, arg = single_action(action)
	if name == nil then
		return value_text(action)
	end
	return describe_named(name, arg)
end

local function first_action_name(action)
	if type(action) == "table" and action.kind == "array" then
		return first_action_name(action.items[1])
	end
	return (single_action(action))
end

local GROUP_TITLES = {
	move_focus = "Focus",
	move_node = "Move windows",
	join_window = "Join windows",
	promote_to_master = "Master-stack",
	adjust_master_count = "Master-stack",
	toggle_fullscreen = "Windows",
	toggle_window_floating = "Windows",
	resize_window_grow = "Windows",
	resize_window_shrink = "Windows",
	balance = "Windows",
	switch_to_workspace = "Workspaces",
	move_window_to_workspace = "Workspaces",
	switch_to_last_workspace = "Workspaces",
	move_workspace_to_display = "Workspaces",
	binding_mode = "Modes",
	exec = "Launchers",
}

local function derived_title(action)
	local name = first_action_name(action)
	if name == nil then
		return "Other"
	end
	if GROUP_TITLES[name] ~= nil then
		return GROUP_TITLES[name]
	end
	local text = humanise(name)
	return text:sub(1, 1):upper() .. text:sub(2)
end

-- "# Focus: two spatial clusters" -> "Focus"; nil for prose.
local function comment_title(comment)
	local text = trim((comment:gsub("^%s*#+", "")))
	text = trim(text:match("^[^:%.]*") or "")
	if text == "" or #text > MAX_TITLE then
		return nil
	end
	return text
end

-- Reading the file -----------------------------------------------------------

local function section_kind(header)
	local name = trim(header)
	if name == "keys" then
		return "keys"
	end
	if name == "modifier_combinations" then
		return "modifiers"
	end
	local mode = name:match("^binding_modes%.(.+)$")
	if mode ~= nil then
		return "mode", trim((mode:gsub('^"(.*)"$', "%1"):gsub("^'(.*)'$", "%1")))
	end
	return "other"
end

-- A `key = value` line: the key and the parsed value, or nil.
local function parse_entry(line)
	local pos = skip_space(line, 1)
	local key, after = parse_key(line, pos)
	if key == nil then
		return nil
	end
	after = skip_space(line, after)
	if line:sub(after, after) ~= "=" then
		return nil
	end
	local value = parse_value(line, after + 1)
	if value == nil then
		return nil
	end
	return key, value
end

-- Splits the text into raw groups: { title, mode, bindings = { { key, action } } }.
local function read_groups(text)
	local groups = {}
	local super
	local kind, mode = "other", nil
	local current, pending_title, in_comment = nil, nil, false

	local function close_group()
		if current ~= nil and #current.bindings > 0 then
			groups[#groups + 1] = current
		end
		current = nil
	end

	for raw in (text .. "\n"):gmatch("([^\n]*)\n") do
		local line = raw:gsub("\r$", "")
		local table_array = line:match("^%s*%[%[([^%[%]]+)%]%]%s*$") or line:match("^%s*%[%[([^%[%]]+)%]%]%s*#")
		local header = line:match("^%s*%[([^%[%]]+)%]%s*$") or line:match("^%s*%[([^%[%]]+)%]%s*#")
		-- A header names a dotted key, which has no comma; a continuation line of
		-- a multi-line array such as `["a", "b"]` does.
		if header ~= nil and (header:find(",", 1, true) ~= nil or trim(header) == "") then
			header = nil
		end
		if table_array ~= nil then
			close_group()
			kind, mode = "other", nil
			pending_title, in_comment = nil, false
		elseif header ~= nil then
			close_group()
			kind, mode = section_kind(header)
			pending_title, in_comment = nil, false
		elseif line:match("^%s*$") then
			close_group()
			pending_title, in_comment = nil, false
		elseif line:match("^%s*#") then
			-- Only the first line of the comment block right above a group's
			-- first binding can name the group.
			if (current == nil or #current.bindings == 0) and not in_comment then
				pending_title = comment_title(line)
			end
			in_comment = true
		else
			in_comment = false
			local ok, key, value = pcall(parse_entry, line)
			if ok and key ~= nil then
				if kind == "modifiers" and key == "super" and type(value) == "string" then
					super = value
				elseif kind == "keys" or kind == "mode" then
					if current == nil then
						current = { title = pending_title, mode = kind == "mode" and mode or nil, bindings = {} }
						pending_title = nil
					end
					current.bindings[#current.bindings + 1] = { key = key, action = value }
				end
			end
		end
	end
	close_group()
	return groups, super
end

-- Rows -----------------------------------------------------------------------

-- A binding whose last key is a digit and whose action takes a number: the
-- material of a "1…9" run. Returns the prefix tokens, the digit, the action
-- name and its number.
local function digit_binding(binding)
	local tokens = M.key_tokens(binding.key)
	local last = tokens[#tokens]
	if last == nil or not last:match("^%d$") then
		return nil
	end
	local name, arg = single_action(binding.action)
	if
		name == nil
		or type(arg) ~= "number"
		or not (type(binding.action) == "table" and binding.action.kind == "table")
	then
		return nil
	end
	local prefix = {}
	for n = 1, #tokens - 1 do
		prefix[n] = tokens[n]
	end
	return { prefix = table.concat(prefix, " + "), digit = tonumber(last), name = name, arg = arg }
end

local function continues(run, nxt)
	local last = run[#run]
	return nxt ~= nil
		and nxt.prefix == last.prefix
		and nxt.name == last.name
		and nxt.digit == last.digit + 1
		and nxt.arg == last.arg + 1
end

local function join_key(prefix, key)
	if prefix == "" then
		return key
	end
	return prefix .. " + " .. key
end

-- One row per action text, in first-seen order; consecutive digit bindings
-- with consecutive arguments collapse into one "1…9" row first.
local function build_rows(bindings)
	local entries = {}
	local n = 1
	while n <= #bindings do
		local start = digit_binding(bindings[n])
		local run = { start }
		if start ~= nil then
			while n + #run <= #bindings do
				local nxt = digit_binding(bindings[n + #run])
				if not continues(run, nxt) then
					break
				end
				run[#run + 1] = nxt
			end
		end
		if start ~= nil and #run >= 3 then
			local last = run[#run]
			local digits = start.digit .. "…" .. last.digit
			local ws
			if start.name == "switch_to_workspace" or start.name == "move_window_to_workspace" then
				ws = workspace_label(start.arg) .. "…" .. workspace_label(last.arg)
			else
				ws = tostring(start.arg) .. "…" .. tostring(last.arg)
			end
			entries[#entries + 1] = {
				prefix = start.prefix,
				last = digits,
				action = describe_named(start.name, start.arg, ws),
			}
			n = n + #run
		else
			local tokens = M.key_tokens(bindings[n].key)
			local last = table.remove(tokens)
			entries[#entries + 1] = {
				prefix = table.concat(tokens, " + "),
				last = last or "",
				action = M.describe(bindings[n].action),
			}
			n = n + 1
		end
	end

	local rows, by_action = {}, {}
	for _, entry in ipairs(entries) do
		local row = by_action[entry.action]
		if row == nil then
			row = { action = entry.action, keys = {}, parts = {} }
			by_action[entry.action] = row
			rows[#rows + 1] = row
		end
		row.keys[#row.keys + 1] = join_key(entry.prefix, entry.last)
		row.parts[#row.parts + 1] = entry
	end

	for _, row in ipairs(rows) do
		-- "Super + J / S" when every key shares the modifiers, else the full
		-- combinations side by side.
		local prefix = row.parts[1].prefix
		local same = true
		for _, part in ipairs(row.parts) do
			if part.prefix ~= prefix then
				same = false
			end
		end
		if same and #row.parts > 1 then
			local lasts = {}
			for _, part in ipairs(row.parts) do
				lasts[#lasts + 1] = part.last
			end
			row.key_text = join_key(prefix, table.concat(lasts, " / "))
		else
			row.key_text = table.concat(row.keys, " / ")
		end
		row.parts = nil
	end
	return rows
end

-- The keys in [keys] that enter `mode`.
local function mode_entries(groups, mode)
	local keys = {}
	local function enters(action)
		if type(action) == "table" and action.kind == "array" then
			for _, item in ipairs(action.items) do
				if enters(item) then
					return true
				end
			end
			return false
		end
		local name, arg = single_action(action)
		return name == "binding_mode" and arg == mode
	end
	for _, group in ipairs(groups) do
		if group.mode == nil then
			for _, binding in ipairs(group.bindings) do
				if enters(binding.action) then
					keys[#keys + 1] = M.display_key(binding.key)
				end
			end
		end
	end
	return keys
end

-- The model of the page: { super, super_display, groups = { { title, mode,
-- rows = { { keys, key_text, action } } } } }. Adjacent groups with the same
-- title are merged, so "Workspaces" split by a blank line shows once.
function M.build(text)
	if type(text) ~= "string" then
		return M.error_model("The Rift config could not be read.")
	end
	local raw, super = read_groups(text)
	local groups = {}
	for _, group in ipairs(raw) do
		local title
		if group.mode ~= nil then
			title = "Mode: " .. group.mode
			local entered = mode_entries(raw, group.mode)
			if #entered > 0 then
				title = title .. " — entered with " .. table.concat(entered, " / ")
			end
		else
			title = group.title or derived_title(group.bindings[1].action)
		end
		local previous = groups[#groups]
		if previous ~= nil and previous.title == title and previous.mode == group.mode then
			for _, binding in ipairs(group.bindings) do
				previous.bindings[#previous.bindings + 1] = binding
			end
		else
			local bindings = {}
			for n, binding in ipairs(group.bindings) do
				bindings[n] = binding
			end
			groups[#groups + 1] = { title = title, mode = group.mode, bindings = bindings }
		end
	end
	for _, group in ipairs(groups) do
		group.rows = build_rows(group.bindings)
		group.bindings = nil
	end
	return { super = super, super_display = M.display_modifiers(super), groups = groups }
end

-- A model that renders as a page saying what went wrong.
function M.error_model(message)
	return { error = tostring(message), groups = {} }
end

-- HTML -----------------------------------------------------------------------

local HTML_ESCAPES = { ["&"] = "&amp;", ["<"] = "&lt;", [">"] = "&gt;", ['"'] = "&quot;", ["'"] = "&#39;" }

function M.escape(text)
	return (tostring(text):gsub("[&<>\"']", HTML_ESCAPES))
end

local STYLE = table.concat({
	"*{box-sizing:border-box;margin:0;padding:0}",
	"html,body{height:100%;background:" .. C.bg .. ";color:" .. C.fg .. "}",
	"body{font-family:'" .. M.FONT .. "',ui-monospace,Menlo,monospace;font-size:13px;line-height:1.45;",
	"padding:18px 22px;overflow:auto;border:1px solid " .. C.selection .. "}",
	"header{display:flex;align-items:baseline;gap:18px;margin-bottom:14px;",
	"padding-bottom:8px;border-bottom:1px solid " .. C.selection .. "}",
	"h1{font-size:16px;color:" .. C.accent .. "}",
	".super{color:" .. C.fg .. "}",
	".hint{margin-left:auto;color:" .. C.dim .. "}",
	"main{columns:21em;column-gap:28px}",
	"section{break-inside:avoid;margin-bottom:14px;background:" .. C.panel .. ";",
	"border-radius:6px;padding:8px 10px}",
	"h2{font-size:13px;color:" .. C.warn .. ";margin-bottom:4px}",
	"section.mode h2{color:" .. C.accent .. "}",
	"table{border-collapse:collapse;width:100%}",
	"td{padding:1px 0;vertical-align:top}",
	"td.key{white-space:nowrap;padding-right:14px;color:" .. C.accent .. "}",
	"td.action{color:" .. C.fg .. "}",
	".error{color:" .. C.warn .. ";font-size:14px}",
	".note{color:" .. C.dim .. ";font-size:14px}",
	"main+header,p+header{margin-top:10px}",
})

-- A complete document around `body`, which must already be escaped HTML.
-- `extra_style`, when given, is CSS appended to the shared style.
function M.page(title, body, extra_style)
	return '<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>'
		.. M.escape(title)
		.. "</title><style>"
		.. STYLE
		.. (type(extra_style) == "string" and extra_style or "")
		.. "</style></head><body>"
		.. body
		.. "</body></html>\n"
end

-- `<main>` with one section per group of { title, mode, rows = { { key_text,
-- action } } }; a group with a mode gets the mode class.
function M.groups_html(groups)
	local out = { "<main>" }
	for _, group in ipairs(groups) do
		out[#out + 1] = group.mode ~= nil and '<section class="mode">' or "<section>"
		out[#out + 1] = "<h2>" .. M.escape(group.title) .. "</h2><table>"
		for _, row in ipairs(group.rows) do
			out[#out + 1] = '<tr><td class="key">'
				.. M.escape(row.key_text)
				.. '</td><td class="action">'
				.. M.escape(row.action)
				.. "</td></tr>"
		end
		out[#out + 1] = "</table></section>"
	end
	out[#out + 1] = "</main>"
	return table.concat(out)
end

-- The Rift part of the page (header and groups, or the error), without the
-- document around it, so that it can be cached and combined with others.
function M.body(model)
	model = type(model) == "table" and model or M.error_model("No keys to show.")
	local out = { "<header><h1>Rift keys</h1>" }
	if model.super_display ~= nil then
		out[#out + 1] = '<span class="super">Super = ' .. M.escape(model.super_display) .. "</span>"
	end
	out[#out + 1] = '<span class="hint">Esc to close</span></header>'
	if model.error ~= nil then
		out[#out + 1] = '<p class="error">' .. M.escape(model.error) .. "</p>"
	elseif #(model.groups or {}) == 0 then
		out[#out + 1] = '<p class="error">The Rift config has no key bindings.</p>'
	else
		out[#out + 1] = M.groups_html(model.groups)
	end
	return table.concat(out)
end

-- A self-contained page for the model: no external resources, every text
-- HTML-escaped.
function M.html(model)
	return M.page("Rift keys", M.body(model))
end

return M
