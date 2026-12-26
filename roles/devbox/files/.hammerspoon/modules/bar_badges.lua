-- Unread counters of apps for the bar: parses what `lsappinfo info -only
-- StatusLabel <bundle ID>` prints (the label an app gives its Dock tile, kept
-- while the Dock hides badges), finds the counters that grew, and builds the
-- state document written to ~/.local/state/bar/badges.json.
--
-- Pure Lua (no hs.*), so it runs under plain `lua` in the tests.

local M = {}

M.DEFAULT_POLL = 30

-- `decoded` is ~/.config/hammerspoon/bar.json decoded, or nil without one.
-- Returns { poll = seconds, apps = { bundle ID, ... } }; poll 0 means off.
function M.settings(decoded)
	local s = { poll = M.DEFAULT_POLL, apps = {} }
	if type(decoded) ~= "table" then
		return s
	end
	local poll = decoded.badge_poll_seconds
	if type(poll) == "number" and poll >= 0 and poll == poll then
		s.poll = poll
	end
	if type(decoded.badge_apps) == "table" then
		for _, app in ipairs(decoded.badge_apps) do
			if type(app) == "string" and app ~= "" then
				s.apps[#s.apps + 1] = app
			end
		end
	end
	return s
end

-- `"StatusLabel"={ "label"="3" }` → "3". nil when the app sets no label, an
-- empty one, or is not running (lsappinfo then prints nothing).
function M.parse_label(output)
	if type(output) ~= "string" then
		return nil
	end
	local label = output:match('"StatusLabel"%s*=%s*{[^}]-"label"%s*=%s*"([^"]*)"')
	if label == nil or label == "" then
		return nil
	end
	return label
end

-- A label is a number ("3"), a capped one ("99+", counted as its number), or
-- a mark without one ("•", "!") that counts as 1.
function M.count(label)
	if label == nil or label == "" then
		return 0
	end
	local n = label:match("^%s*(%d+)")
	if n ~= nil then
		return tonumber(n)
	end
	return 1
end

-- `previous` and `current` map each bundle ID read to its label, "" for none.
-- Returns the set of bundle IDs whose count grew. `previous` nil is the first
-- reading, and an app missing from it was just added to the list: nothing
-- already unread when an app is first read counts as new.
function M.grown(previous, current)
	local out = {}
	if previous == nil then
		return out
	end
	for app, label in pairs(current or {}) do
		local before = previous[app]
		if before ~= nil and M.count(label) > M.count(before) then
			out[app] = true
		end
	end
	return out
end

-- The state document: every app read, with its label ("" when it has none)
-- and its count, and when it was read (seconds since the epoch).
function M.document(labels, read_at)
	local entries = {}
	for app, label in pairs(labels or {}) do
		entries[app] = { label = label, count = M.count(label) }
	end
	return { read_at = read_at, apps = entries }
end

return M
