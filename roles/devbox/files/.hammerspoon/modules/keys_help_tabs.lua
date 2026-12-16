-- The tabs of the keys help: which tabs a show has, from the decoded
-- `rift-cli query workspaces` and what is focused, and the page that holds
-- them (a tab bar, one panel per tab, and the script that switches them).
--
-- Pure Lua (no hs.*), so it runs under plain `lua` in the tests.
--
-- Tab 1 is Rift. Then one tab per app with a window on the current workspace
-- (the active workspace on the display of the focused window), in Rift's
-- order with floating windows last; an app with several windows there gets
-- one tab, at its first window. Without a workspace (Rift did not answer) the
-- frontmost app is the only app tab.

local model = require("modules.keys_help_model")
local menus = require("modules.keys_help_menus")

local M = {}

-- kitty's tab shows its config, not its menu.
M.KITTY_BUNDLE = "net.kovidgoyal.kitty"

-- The name the page posts the clicked tab under (hs.webview.usercontent).
M.MESSAGE_HANDLER = "keysHelp"

-- Tabs with a number key: 1–9.
M.NUMBERED = 9

-- How far ↑ / ↓ scroll, in pixels; PgUp / PgDn scroll this share of a panel.
local LINE_PIXELS = 48
local PAGE_SHARE = 0.9

local function is_text(value)
	return type(value) == "string" and value ~= ""
end

local function whole(value)
	return type(value) == "number" and value == math.floor(value) and value >= 0 and value < 2 ^ 53
end

-- Workspaces -------------------------------------------------------------------

local function has_focused_window(ws)
	if type(ws.windows) ~= "table" then
		return false
	end
	for _, win in ipairs(ws.windows) do
		if type(win) == "table" and win.is_focused == true then
			return true
		end
	end
	return false
end

-- The active workspace on `display_uuid`; else the active one Rift marks
-- focused; else the active one holding the focused window; else the only
-- active one. nil when none fits.
function M.current_workspace(workspaces, display_uuid)
	if type(workspaces) ~= "table" then
		return nil
	end
	local on_display, flagged, holding, active, count
	count = 0
	for _, ws in ipairs(workspaces) do
		if type(ws) == "table" and ws.is_active == true then
			count = count + 1
			active = active or ws
			if on_display == nil and is_text(display_uuid) and ws.display_uuid == display_uuid then
				on_display = ws
			end
			if flagged == nil and ws.is_focused == true then
				flagged = ws
			end
			if holding == nil and has_focused_window(ws) then
				holding = ws
			end
		end
	end
	return on_display or flagged or holding or (count == 1 and active or nil)
end

-- The workspace's windows in Rift's order, floating ones moved to the end.
local function ordered_windows(ws)
	local tiled, floating = {}, {}
	if type(ws.windows) ~= "table" then
		return tiled
	end
	for _, win in ipairs(ws.windows) do
		if type(win) == "table" then
			if win.is_floating == true then
				floating[#floating + 1] = win
			else
				tiled[#tiled + 1] = win
			end
		end
	end
	for _, win in ipairs(floating) do
		tiled[#tiled + 1] = win
	end
	return tiled
end

local function app_tab(key, bundle_id, name)
	return {
		kind = bundle_id == M.KITTY_BUNDLE and "kitty" or "app",
		key = key,
		bundle_id = bundle_id,
		name = name,
		windows = {},
	}
end

local function label(tab)
	if tab.kind == "rift" then
		return "Rift"
	end
	local all_floating = #tab.windows > 0
	for _, win in ipairs(tab.windows) do
		if not win.floating then
			all_floating = false
		end
	end
	return (all_floating and menus.FLOATING_MARK or "") .. tab.name
end

-- The front app as { bundle_id, name } (either may be missing) and its key.
local function front_key(front)
	if type(front) ~= "table" then
		return nil
	end
	if is_text(front.bundle_id) then
		return front.bundle_id
	end
	if is_text(front.name) then
		return "name:" .. front.name
	end
	return nil
end

local function add_front(tabs, by_key, front)
	local key = front_key(front)
	if key == nil or by_key[key] ~= nil then
		return
	end
	local bundle_id = is_text(front.bundle_id) and front.bundle_id or nil
	local tab = app_tab(key, bundle_id, is_text(front.name) and front.name or bundle_id)
	tabs[#tabs + 1] = tab
	by_key[key] = #tabs
end

-- The tabs of a show. `workspaces` is the decoded `rift-cli query workspaces`
-- or nil; `focus` is { display_uuid, front = { bundle_id, name } }, the display
-- of the focused window and the frontmost app, either may be nil. Returns
-- { tabs, selected, workspace }: tabs are { kind = "rift" | "app" | "kitty",
-- label } and, for apps, { key, bundle_id, name, pid, windows = { { title,
-- floating, focused } } }; `selected` is the frontmost app's tab, else the tab
-- of Rift's focused window, else 1; `workspace` tells whether Rift's answer
-- named a current workspace.
--
-- The frontmost app gets a tab at the end when it has no window on the
-- workspace (an app Rift does not tile, or one without windows), because it is
-- the app that receives the keys.
function M.build(workspaces, focus)
	focus = type(focus) == "table" and focus or {}
	local tabs = { { kind = "rift" } }
	local by_key = {}
	local focused_key
	local ws = M.current_workspace(workspaces, focus.display_uuid)
	if ws ~= nil then
		for _, win in ipairs(ordered_windows(ws)) do
			local bundle_id = is_text(win.bundle_id) and win.bundle_id or nil
			local name = is_text(win.app_name) and win.app_name or bundle_id
			local key = bundle_id or (name and "name:" .. name)
			if key ~= nil then
				local index = by_key[key]
				if index == nil then
					tabs[#tabs + 1] = app_tab(key, bundle_id, name)
					index = #tabs
					by_key[key] = index
				end
				local tab = tabs[index]
				if tab.pid == nil and type(win.id) == "table" and whole(win.id.pid) then
					tab.pid = win.id.pid
				end
				tab.windows[#tab.windows + 1] = {
					title = is_text(win.title) and win.title or nil,
					floating = win.is_floating == true,
					focused = win.is_focused == true,
				}
				if win.is_focused == true and focused_key == nil then
					focused_key = key
				end
			end
		end
	end
	add_front(tabs, by_key, focus.front)
	for _, tab in ipairs(tabs) do
		tab.label = label(tab)
	end
	local key = front_key(focus.front)
	local selected = (key and by_key[key]) or (focused_key and by_key[focused_key]) or 1
	return { tabs = tabs, selected = selected, workspace = ws ~= nil }
end

-- The tab `step` places away from `current` among `count`, wrapping round.
function M.step(current, step, count)
	if type(count) ~= "number" or count < 1 then
		return 1
	end
	if type(current) ~= "number" then
		current = 1
	end
	return (current - 1 + step) % count + 1
end

-- The page ---------------------------------------------------------------------

local C = model.COLOURS

local STYLE = table.concat({
	"body{display:flex;flex-direction:column;overflow:hidden;padding:0}",
	"nav{flex:none;display:flex;align-items:center;gap:6px;padding:10px 22px 8px;",
	"overflow-x:auto;white-space:nowrap;border-bottom:1px solid " .. C.selection .. "}",
	"nav .tab{font:inherit;color:" .. C.dim .. ";background:" .. C.panel .. ";",
	"border:1px solid transparent;border-radius:6px;padding:2px 10px;cursor:pointer}",
	"nav .tab .num{color:" .. C.warn .. ";margin-right:6px}",
	"nav .tab.on{color:" .. C.fg .. ";background:" .. C.selection .. ";border-color:" .. C.accent .. "}",
	"nav .hint{padding-left:18px}",
	".panel{display:none;flex:1;min-height:0;overflow:auto;padding:14px 22px}",
	".panel.on{display:block}",
	"ul.windows{list-style:none;margin-bottom:14px}",
	"ul.windows li{color:" .. C.fg .. "}",
	"ul.windows li.floating{color:" .. C.warn .. "}",
})

-- `current` is the selected tab; `scrolls` keeps each panel's scroll position
-- across switches. clickTab also tells Hammerspoon, which tracks the selection
-- for the arrow and number keys.
local SCRIPT = table.concat({
	"var scrolls={};",
	"function panel(n){return document.getElementById('panel-'+n)}",
	"function tab(n){return document.getElementById('tab-'+n)}",
	"function selectTab(n){var next=panel(n);if(!next)return;",
	"var old=panel(current);if(old){scrolls[current]=old.scrollTop;old.classList.remove('on')}",
	"var t=tab(current);if(t)t.classList.remove('on');",
	"current=n;next.classList.add('on');next.scrollTop=scrolls[n]||0;",
	"t=tab(n);if(t){t.classList.add('on');t.scrollIntoView({block:'nearest',inline:'nearest'})}}",
	"function clickTab(n){selectTab(n);try{window.webkit.messageHandlers." .. M.MESSAGE_HANDLER,
	".postMessage(n)}catch(e){}}",
	"function setPanel(n,html){var p=panel(n);if(!p)return;var top=p.scrollTop;p.innerHTML=html;p.scrollTop=top}",
	"function scrollPanel(lines,pages){var p=panel(current);if(p)p.scrollBy(0,lines*",
	tostring(LINE_PIXELS),
	"+pages*p.clientHeight*",
	tostring(PAGE_SHARE),
	")}",
})

local HINT = "← → Tab: switch · 1–9: tab · ↑ ↓ PgUp PgDn: scroll · Esc: close"

local function tab_bar(tabs, selected)
	local out = { "<nav>" }
	for n, tab in ipairs(tabs) do
		local number = n <= M.NUMBERED and ('<span class="num">' .. n .. "</span>") or ""
		out[#out + 1] = '<button id="tab-'
			.. n
			.. '" class="tab'
			.. (n == selected and " on" or "")
			.. '" onclick="clickTab('
			.. n
			.. ')">'
			.. number
			.. model.escape(tab.label or "?")
			.. "</button>"
	end
	out[#out + 1] = '<span class="hint">' .. model.escape(HINT) .. "</span></nav>"
	return table.concat(out)
end

-- The whole page: the tab bar and one panel per tab. `panels[n]` is the
-- escaped HTML of tab n; `selected` is the tab shown first.
function M.page(tabs, panels, selected)
	tabs = type(tabs) == "table" and tabs or {}
	panels = type(panels) == "table" and panels or {}
	if type(selected) ~= "number" or tabs[selected] == nil then
		selected = 1
	end
	local out = { tab_bar(tabs, selected) }
	for n = 1, #tabs do
		out[#out + 1] = '<div id="panel-'
			.. n
			.. '" class="panel'
			.. (n == selected and " on" or "")
			.. '">'
			.. (panels[n] or "")
			.. "</div>"
	end
	out[#out + 1] = "<script>var current=" .. selected .. ";" .. SCRIPT .. "</script>"
	return model.page("Keys", table.concat(out), STYLE)
end

-- JavaScript -------------------------------------------------------------------

local JS_ESCAPES = {
	["\\"] = "\\\\",
	['"'] = '\\"',
	["\n"] = "\\n",
	["\r"] = "\\r",
	["\t"] = "\\t",
	["<"] = "\\u003c",
}

-- `text` as a double-quoted JavaScript string literal. U+2028 and U+2029 end
-- a line in older JavaScript, so they are escaped too.
function M.js_string(text)
	local escaped = tostring(text)
		:gsub('[\\"\n\r\t<]', JS_ESCAPES)
		:gsub("[\0-\8\11\12\14-\31]", function(c)
			return string.format("\\u%04x", c:byte())
		end)
		:gsub("\226\128\168", "\\u2028")
		:gsub("\226\128\169", "\\u2029")
	return '"' .. escaped .. '"'
end

function M.select_js(n)
	return "selectTab(" .. math.floor(n) .. ")"
end

function M.set_panel_js(n, html)
	return "setPanel(" .. math.floor(n) .. "," .. M.js_string(html) .. ")"
end

-- `lines` and `pages` are signed counts: ↓ is 1 line, PgUp is -1 page.
function M.scroll_js(lines, pages)
	return "scrollPanel(" .. math.floor(lines or 0) .. "," .. math.floor(pages or 0) .. ")"
end

return M
