-- What the bar makes of ~/.local/state/inbox/ (README.md, "Inbox"): which files
-- are entries, what they hold, what the item and the list show, and what a
-- dismissal deletes. Pure Lua (no hs.*), so it runs under plain `lua` in the tests.

local M = {}

M.FORMAT_VERSION = 1
M.DISMISS = "Dismiss"
M.OPEN_LOG = "Open log"
M.CLOSE = "Close"
M.DISMISS_ALL = "dismiss_all"
-- What a click on the item says while the inbox has no entry.
M.EMPTY = "Inbox is empty"

local RANK = { info = 1, warning = 2, critical = 3 }
local ALERT_TYPES = { info = "informational", warning = "warning", critical = "critical" }

-- Writers stage an entry under a dot-prefixed name and rename it into place.
function M.is_entry_name(name)
	return type(name) == "string" and name:sub(1, 1) ~= "." and #name > 5 and name:sub(-5) == ".json"
end

local function text(value)
	return type(value) == "string" and value ~= ""
end

-- Epoch seconds or a count that os.date and %d can format.
local function whole(value)
	return type(value) == "number" and value == math.floor(value) and value >= 0 and value < 2 ^ 53
end

-- One entry file, decoded (nil when it is not JSON). `file` is its name in the
-- directory, `mtime` its modification time. A file that is not a valid entry
-- still yields one, so the list shows it and it can be dismissed.
function M.parse(document, file, mtime)
	local d = type(document) == "table" and document or {}
	if
		d.version == M.FORMAT_VERSION
		and text(d.source)
		and type(d.key) == "string"
		and RANK[d.severity] ~= nil
		and text(d.title)
		and type(d.body) == "string"
		and whole(d.first_seen)
		and whole(d.last_seen)
		and whole(d.count)
		and d.count >= 1
	then
		return {
			file = file,
			source = d.source,
			key = d.key,
			severity = d.severity,
			title = d.title,
			body = d.body,
			log = text(d.log) and d.log or nil,
			first_seen = d.first_seen,
			last_seen = d.last_seen,
			count = d.count,
		}
	end
	local seen = whole(mtime) and mtime or 0
	return {
		file = file,
		source = "inbox",
		key = file,
		severity = "warning",
		title = "Unreadable inbox entry",
		body = tostring(file) .. ' is not an inbox entry in the format of README.md, section "Inbox".',
		first_seen = seen,
		last_seen = seen,
		count = 1,
	}
end

-- The entry the file `name` holds now, or nil once it is gone. `read(name)`
-- returns nil for a missing file, otherwise { document = decoded or nil, mtime = n }.
function M.entry(name, read)
	local file = read(name)
	if file == nil then
		return nil
	end
	return M.parse(file.document, name, file.mtime)
end

-- The entries among the names of a directory listing, newest first. A name
-- whose file is gone by the time it is read was dismissed meanwhile.
function M.read_entries(names, read)
	local entries = {}
	for _, name in ipairs(names or {}) do
		if M.is_entry_name(name) then
			entries[#entries + 1] = M.entry(name, read)
		end
	end
	return M.sorted(entries)
end

-- A writer that replaced the file since it was shown moved last_seen or count.
function M.same_report(shown, reread)
	return reread ~= nil and reread.last_seen == shown.last_seen and reread.count == shown.count
end

-- The shown entries a dismissal may delete: those whose file, reread through
-- `read` (as for M.entry), still holds the report shown.
function M.unchanged(shown, read)
	local list = {}
	for _, entry in ipairs(shown or {}) do
		if M.same_report(entry, M.entry(entry.file, read)) then
			list[#list + 1] = entry
		end
	end
	return list
end

-- What a chooser row stands for among the entries the list showed: DISMISS_ALL,
-- the entry chosen, or nil (the list was closed, or the row matches none).
function M.chosen(shown, choice)
	if choice == nil then
		return nil
	end
	if choice.action == M.DISMISS_ALL then
		return M.DISMISS_ALL
	end
	for _, entry in ipairs(shown or {}) do
		if entry.file == choice.file then
			return entry
		end
	end
	return nil
end

-- Newest first; entries seen at the same second keep the order of their file names.
function M.sorted(entries)
	local list = {}
	for _, entry in ipairs(entries or {}) do
		list[#list + 1] = entry
	end
	table.sort(list, function(a, b)
		if a.last_seen ~= b.last_seen then
			return a.last_seen > b.last_seen
		end
		return a.file < b.file
	end)
	return list
end

-- What the bar item shows: the number of entries and the worst severity among
-- them (nil when there are none).
function M.summarise(entries)
	local count, level = 0, nil
	for _, entry in ipairs(entries or {}) do
		count = count + 1
		if level == nil or RANK[entry.severity] > RANK[level] then
			level = entry.severity
		end
	end
	return { count = count, level = level }
end

local function repeats(entry)
	return entry.count > 1 and string.format(" · %d×", entry.count) or ""
end

-- hs.chooser rows: one per entry, in the order given, then Dismiss all.
-- `format_time` turns epoch seconds into the time shown.
function M.choices(entries, format_time)
	local rows = {}
	for _, entry in ipairs(entries or {}) do
		rows[#rows + 1] = {
			text = entry.title,
			subText = entry.source .. " · " .. format_time(entry.last_seen) .. repeats(entry),
			file = entry.file,
		}
	end
	if #rows > 0 then
		rows[#rows + 1] = {
			text = "Dismiss all",
			subText = #rows == 1 and "Delete the entry" or string.format("Delete all %d entries", #rows),
			action = M.DISMISS_ALL,
		}
	end
	return rows
end

-- An AppleScript string literal escapes only backslash and double quote; a NUL
-- would end the script text.
local function quote(s)
	local escaped = s:gsub("\0", ""):gsub("\\", "\\\\"):gsub('"', '\\"')
	return '"' .. escaped .. '"'
end

-- The AppleScript that shows an entry in full and returns the button chosen.
-- Close is the cancel button, so it and Escape end the script with an error.
function M.detail_script(entry, format_time)
	local lines = {
		entry.body,
		"",
		string.format(
			"%s · first %s · last %s%s",
			entry.source,
			format_time(entry.first_seen),
			format_time(entry.last_seen),
			repeats(entry)
		),
	}
	if entry.log ~= nil then
		lines[#lines + 1] = "Log: " .. entry.log
	end
	local buttons = { quote(M.DISMISS) }
	if entry.log ~= nil then
		buttons[#buttons + 1] = quote(M.OPEN_LOG)
	end
	buttons[#buttons + 1] = quote(M.CLOSE)
	return string.format(
		"return button returned of (display alert %s message %s as %s buttons {%s} default button %s cancel button %s)",
		quote(entry.title),
		quote(table.concat(lines, "\n")),
		ALERT_TYPES[entry.severity],
		table.concat(buttons, ", "),
		quote(M.CLOSE),
		quote(M.CLOSE)
	)
end

return M
