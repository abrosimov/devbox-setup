-- The Rift keybindings cheat sheet: Super+Shift+/ shows the bindings of the
-- deployed ~/.config/rift/config.toml in an overlay; Escape or the same keys
-- close it. The config is read again on every show, so the sheet always
-- matches what Rift runs. Super+/ alone is KSheet (init.lua).

local model = require("modules.keys_help_model")

local M = {}

local CONFIG = os.getenv("HOME") .. "/.config/rift/config.toml"
local TOGGLE_KEY = "/"
local WIDTH, HEIGHT = 0.7, 0.8

-- Used only when the config cannot be read at start, so that the sheet can
-- still say why: Ctrl+Opt is the Super this repository deploys
-- (devbox_rift_super).
local FALLBACK_SUPER = { "ctrl", "alt" }

local view, toggle_hotkey, escape_hotkey

-- The file's text, or nil and the reason.
local function read_config()
	local file, err = io.open(CONFIG, "r")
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

local function build_page()
	local text, err = read_config()
	if text == nil then
		return model.html(model.error_model("Cannot read the Rift config: " .. tostring(err)))
	end
	local ok, result = pcall(function()
		return model.html(model.build(text))
	end)
	if not ok then
		return model.html(model.error_model("Cannot show the keys of " .. CONFIG .. ": " .. tostring(result)))
	end
	return result
end

-- The screen of the focused window, else the main screen.
local function target_frame()
	local win = hs.window.focusedWindow()
	local screen = win and win:screen() or hs.screen.mainScreen()
	local frame = screen:frame()
	local w, h = math.floor(frame.w * WIDTH), math.floor(frame.h * HEIGHT)
	return hs.geometry.rect(frame.x + (frame.w - w) // 2, frame.y + (frame.h - h) // 2, w, h)
end

local function hide()
	if escape_hotkey ~= nil then
		escape_hotkey:disable()
	end
	if view ~= nil then
		view:delete()
		view = nil
	end
end

local function show()
	view = hs.webview
		.new(target_frame())
		:windowStyle({ "borderless" })
		:level(hs.drawing.windowLevels.floating)
		:allowTextEntry(false)
		:shadow(true)
		:html(build_page())
	view:show()
	escape_hotkey:enable()
end

local function toggle()
	if view ~= nil then
		hide()
	else
		show()
	end
end

local function super_modifiers()
	local text = read_config()
	local super
	if text ~= nil then
		local ok, built = pcall(model.build, text)
		super = ok and built.super or nil
	end
	local mods = model.hotkey_modifiers(super)
	if mods == nil then
		print("keys_help: no usable Super in " .. CONFIG .. "; binding the help to Ctrl+Opt+Shift+/")
		mods = FALLBACK_SUPER
	end
	local with_shift = {}
	for n, mod in ipairs(mods) do
		with_shift[n] = mod
	end
	if not hs.fnutils.contains(with_shift, "shift") then
		with_shift[#with_shift + 1] = "shift"
	end
	return with_shift
end

function M.start()
	escape_hotkey = hs.hotkey.new({}, "escape", hide)
	toggle_hotkey = hs.hotkey.bind(super_modifiers(), TOGGLE_KEY, toggle)
end

function M.stop()
	hide()
	if toggle_hotkey ~= nil then
		toggle_hotkey:delete()
	end
	if escape_hotkey ~= nil then
		escape_hotkey:delete()
	end
	toggle_hotkey, escape_hotkey = nil, nil
end

return M
