-- Builds the `sketchybar` arguments for the machine readings that macOS shows
-- in the menu bar, which the bar hides: the network, the disk, the battery of
-- the headphones in use, and the microphone and camera while an app uses them.
-- Item names match the ones declared in ~/.config/sketchybar/sketchybarrc and
-- ~/.config/bottom_bar/sketchybarrc.
--
-- Pure Lua (no hs.*), so it runs under plain `lua` in the tests. bar.lua reads
-- the system and passes plain tables in.

local render = require("modules.bar_render")

local M = {}

local C = render.COLOURS

-- Kanagawa springGreen, the colour macOS gives the camera indicator.
M.CAMERA_COLOUR = "0xff98bb6c"
-- roninYellow, as macOS's orange microphone indicator.
M.MIC_COLOUR = C.warn

-- Nerd Font glyphs, as UTF-8 bytes: a private-use glyph is invisible in most
-- editors. nf-fa-wifi (U+F1EB), nf-md-ethernet (U+F0200), nf-md-wifi_off
-- (U+F05AA), nf-fa-lock (U+F023), nf-fa-hdd_o (U+F0A0), nf-fa-headphones
-- (U+F025), nf-fa-video_camera (U+F03D), nf-fa-microphone (U+F130).
M.WIFI_ICON = "\239\135\171"
M.WIRED_ICON = "\243\176\136\128"
M.OFFLINE_ICON = "\243\176\150\170"
M.VPN_ICON = "\239\128\163"
M.DISK_ICON = "\239\130\160"
M.HEADPHONES_ICON = "\239\128\165"
M.CAMERA_ICON = "\239\128\189"
M.MIC_ICON = "\239\132\176"

-- A network name longer than this is cut, so the session pill stays narrow.
M.SSID_CHARS = 16

local function round(x)
	return math.floor(x + 0.5)
end

local function is_text(value)
	return type(value) == "string" and value ~= ""
end

-- Tunnel interfaces: VPN clients, WARP and the system's IPsec and PPP.
function M.is_tunnel(interface)
	return is_text(interface)
		and (interface:match("^utun%d") ~= nil or interface:match("^ipsec%d") ~= nil or interface:match("^ppp%d") ~= nil)
end
local is_tunnel = M.is_tunnel

-- `n` holds what bar.lua read:
--   primary: the interface carrying the default IPv4 route, or nil offline;
--   wifi: the Wi-Fi interface's name ("en0"), or nil without one;
--   ssid: the joined network, nil when macOS withholds it (no Location access);
--   interfaces: every interface that has an IPv4 address.
-- Returns { kind = "wifi" | "wired" | "offline", ssid, vpn }.
function M.network_state(n)
	n = n or {}
	local vpn = is_tunnel(n.primary)
	-- Under a VPN the default route is the tunnel; the link under it is the
	-- Wi-Fi when the Wi-Fi interface has an address, else a cable.
	local link = n.primary
	if vpn then
		link = nil
		for _, interface in ipairs(n.interfaces or {}) do
			if not is_tunnel(interface) and interface ~= "lo0" then
				if interface == n.wifi then
					link = interface
					break
				end
				link = link or interface
			end
		end
	end
	if not is_text(link) then
		return { kind = "offline", vpn = false }
	end
	if link == n.wifi then
		return { kind = "wifi", ssid = is_text(n.ssid) and n.ssid or nil, vpn = vpn }
	end
	return { kind = "wired", vpn = vpn }
end

local function utf8_prefix(s, chars)
	local ok, len = pcall(utf8.len, s)
	if not ok or len == nil or len <= chars then
		return s
	end
	return s:sub(1, utf8.offset(s, chars + 1) - 1) .. "…"
end

-- `state` is network_state's result, or nil before the first reading.
function M.network_args(state)
	if state == nil then
		return { "--set", "network", "icon=" .. M.WIFI_ICON, "icon.color=" .. C.dim, "label.drawing=off" }
	end
	if state.kind == "offline" then
		return {
			"--set",
			"network",
			"icon=" .. M.OFFLINE_ICON,
			"icon.color=" .. C.alert,
			"label.drawing=off",
		}
	end
	local icon = state.kind == "wifi" and M.WIFI_ICON or M.WIRED_ICON
	local parts = {}
	if state.kind == "wifi" and state.ssid ~= nil then
		parts[#parts + 1] = utf8_prefix(state.ssid, M.SSID_CHARS)
	end
	if state.vpn then
		parts[#parts + 1] = M.VPN_ICON
	end
	local args = { "--set", "network", "icon=" .. icon, "icon.color=" .. C.fg }
	if #parts == 0 then
		args[#args + 1] = "label.drawing=off"
	else
		args[#args + 1] = "label.drawing=on"
		args[#args + 1] = "label=" .. table.concat(parts, " ")
		args[#args + 1] = "label.color=" .. C.fg
	end
	return args
end

-- The volume that holds the user's data: on APFS "/" is the sealed system
-- snapshot, which shares its container's space with the data volume.
M.DISK_VOLUMES = { "/System/Volumes/Data", "/" }

-- `volumes` is hs.host.volumeInformation()'s result. Returns the share of the
-- volume in use, in percent, or nil when no volume reports its capacity.
function M.disk_percent(volumes)
	if type(volumes) ~= "table" then
		return nil
	end
	for _, path in ipairs(M.DISK_VOLUMES) do
		local v = volumes[path]
		if type(v) == "table" then
			local total = v.NSURLVolumeTotalCapacityKey
			local free = v.NSURLVolumeAvailableCapacityKey
			if type(total) == "number" and total > 0 and type(free) == "number" and free >= 0 then
				local used = (total - math.min(free, total)) * 100 / total
				return math.max(0, math.min(100, round(used)))
			end
		end
	end
	return nil
end

-- A disk fills slowly and stays full, so the thresholds sit higher than the
-- load's.
local function disk_colour(percent)
	if percent >= 90 then
		return C.alert
	end
	if percent >= 80 then
		return C.warn
	end
	return C.fg
end

function M.disk_args(percent)
	if percent == nil then
		return {
			"--set",
			"disk",
			"icon=" .. M.DISK_ICON,
			"icon.color=" .. C.dim,
			"label=--",
			"label.color=" .. C.dim,
		}
	end
	local colour = disk_colour(percent)
	return {
		"--set",
		"disk",
		"icon=" .. M.DISK_ICON,
		"icon.color=" .. colour,
		"label=" .. string.format("%d%%", percent),
		"label.color=" .. colour,
	}
end

local function level(value)
	if type(value) ~= "number" then
		value = tonumber(value)
	end
	if value == nil or value <= 0 then
		return nil
	end
	return value
end

-- `output` is the default output device as { name, bluetooth }; `devices` is
-- hs.battery.privateBluetoothBatteryInfo()'s table of devices, read with pairs
-- because its documentation does not fix how it is keyed. Returns the level of the
-- headphones in use, in percent, or nil when the output is not a Bluetooth
-- device or the device reports no level. A device reports 0 for a level it
-- does not know (a bud in its case, the case asleep, any non-Apple device).
-- AirPods report each bud: the lower one is what runs out first.
function M.headphones_percent(output, devices)
	if type(output) ~= "table" or not output.bluetooth or not is_text(output.name) then
		return nil
	end
	for _, d in pairs(type(devices) == "table" and devices or {}) do
		if type(d) == "table" and d.name == output.name then
			local single = level(d.batteryPercentSingle)
			if single ~= nil then
				return round(single)
			end
			local left, right = level(d.batteryPercentLeft), level(d.batteryPercentRight)
			if left ~= nil and right ~= nil then
				return round(math.min(left, right))
			end
			local bud = left or right
			return bud and round(bud) or nil
		end
	end
	return nil
end

function M.headphones_args(percent)
	if percent == nil then
		return { "--set", "headphones", "drawing=off" }
	end
	local colour = percent <= 20 and C.alert or C.fg
	return {
		"--set",
		"headphones",
		"drawing=on",
		"icon=" .. M.HEADPHONES_ICON,
		"icon.color=" .. colour,
		"label=" .. string.format("%d%%", percent),
		"label.color=" .. colour,
	}
end

-- `p` is { camera = bool, mic = bool }: whether any camera or any input device
-- is in use. Each indicator shows only while its device is in use.
function M.privacy_args(p)
	p = p or {}
	local function item(name, on, icon, colour)
		if not on then
			return { "--set", name, "drawing=off" }
		end
		return { "--set", name, "drawing=on", "icon=" .. icon, "icon.color=" .. colour }
	end
	local args = item("privacy.camera", p.camera == true, M.CAMERA_ICON, M.CAMERA_COLOUR)
	for _, v in ipairs(item("privacy.mic", p.mic == true, M.MIC_ICON, M.MIC_COLOUR)) do
		args[#args + 1] = v
	end
	return args
end

return M
