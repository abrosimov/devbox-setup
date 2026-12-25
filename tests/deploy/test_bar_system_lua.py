"""Behaviour of bar_system, the pure-Lua feed of the machine readings on both bars.

The module is plain Lua with no hs.* calls, so it runs under the `lua` interpreters that
tests/deploy/conftest.py finds. Tables shaped like what bar.lua reads from the system go
in, the readings and the `sketchybar` arguments come out as JSON.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final, Protocol

import pytest

type JsonValue = bool | int | float | str | Sequence[JsonValue] | Mapping[str, JsonValue] | None
type Table = Mapping[str, JsonValue]


class RunLua(Protocol):
    def __call__(self, script: str, data: JsonValue = None, /) -> JsonValue: ...


HAMMERSPOON: Final = str(Path(__file__).resolve().parents[2] / "roles/devbox/files/.hammerspoon")
PRELUDE: Final = 'package.path = DATA.root .. "/?.lua"\nlocal s = require("modules.bar_system")\n'

FG: Final = "0xffdcd7ba"
DIM: Final = "0xff727169"
WARN: Final = "0xffff9e3b"
ALERT: Final = "0xffe46876"
CAMERA_GREEN: Final = "0xff98bb6c"
WIFI: Final = "\uf1eb"
WIRED: Final = "\U000f0200"
OFFLINE: Final = "\U000f05aa"
LOCK: Final = "\uf023"
DISK: Final = "\uf0a0"
HEADPHONES: Final = "\uf025"
CAMERA: Final = "\uf03d"
MIC: Final = "\uf130"
ELLIPSIS: Final = "\u2026"
DATA_VOLUME: Final = "/System/Volumes/Data"
BUDS: Final = "AirPods Pro"


def _call(run_lua: RunLua, function: str, *arguments: JsonValue) -> JsonValue:
    names = ", ".join(f"DATA.arguments[{n}]" for n in range(1, len(arguments) + 1))
    script = f"{PRELUDE}print(encode(s.{function}({names})))"
    return run_lua(script, {"root": HAMMERSPOON, "arguments": list(arguments)})


def _args(run_lua: RunLua, function: str, value: JsonValue) -> list[str]:
    result = _call(run_lua, function, value)
    assert isinstance(result, list)
    words = [word for word in result if isinstance(word, str)]
    assert len(words) == len(result), result
    return words


def _net(
    primary: JsonValue,
    *interfaces: str,
    ssid: str | None = "Home",
    wifi: str | None = "en0",
) -> Table:
    return {"primary": primary, "wifi": wifi, "ssid": ssid, "interfaces": interfaces}


def _volume(total: int | str | None, free: int | str | None) -> Table:
    return {
        "NSURLVolumeTotalCapacityKey": total,
        "NSURLVolumeAvailableCapacityKey": free,
    }


def _output(name: str | None = BUDS, *, bluetooth: bool | None = True) -> Table:
    return {"name": name, "bluetooth": bluetooth}


def _device(
    name: str | None = BUDS,
    *,
    single: int | str | None = None,
    left: int | str | None = None,
    right: int | str | None = None,
) -> Table:
    return {
        "name": name,
        "batteryPercentSingle": single,
        "batteryPercentLeft": left,
        "batteryPercentRight": right,
    }


class TestTunnel:
    @pytest.mark.parametrize("interface", ["utun0", "utun4", "utun12", "ipsec0", "ppp0"])
    def test_a_tunnel_family_followed_by_a_digit_is_a_tunnel(
        self, run_lua: RunLua, interface: str
    ) -> None:
        assert _call(run_lua, "is_tunnel", interface) is True

    @pytest.mark.parametrize(
        "interface",
        ["utunx", "utun", "ipsec", "pppx", "xutun0", "en0", "lo0", "bridge0", "", None],
    )
    def test_anything_else_is_not(self, run_lua: RunLua, interface: str | None) -> None:
        assert _call(run_lua, "is_tunnel", interface) is False


class TestNetworkState:
    def test_the_default_route_on_the_wifi_interface_is_wifi_with_its_name(
        self, run_lua: RunLua
    ) -> None:
        state = _call(run_lua, "network_state", _net("en0"))

        assert state == {"kind": "wifi", "ssid": "Home", "vpn": False}

    @pytest.mark.parametrize("ssid", [None, ""], ids=["withheld", "empty"])
    def test_wifi_without_a_readable_name_carries_none(
        self, run_lua: RunLua, ssid: str | None
    ) -> None:
        state = _call(run_lua, "network_state", _net("en0", ssid=ssid))

        assert state == {"kind": "wifi", "vpn": False}

    @pytest.mark.parametrize("wifi", ["en0", None], ids=["beside-wifi", "no-wifi-interface"])
    def test_the_default_route_elsewhere_is_wired_and_never_borrows_the_wifi_name(
        self, run_lua: RunLua, wifi: str | None
    ) -> None:
        state = _call(run_lua, "network_state", _net("en5", wifi=wifi))

        assert state == {"kind": "wired", "vpn": False}

    @pytest.mark.parametrize("primary", [None, False, ""], ids=["nil", "false", "empty"])
    def test_without_a_primary_interface_it_is_offline(
        self, run_lua: RunLua, primary: JsonValue
    ) -> None:
        state = _call(run_lua, "network_state", _net(primary, "en0"))

        assert state == {"kind": "offline", "vpn": False}

    def test_under_a_vpn_the_wifi_link_wins_over_another_listed_before_it(
        self, run_lua: RunLua
    ) -> None:
        n = _net("utun3", "lo0", "utun3", "en5", "en0")

        state = _call(run_lua, "network_state", n)

        assert state == {"kind": "wifi", "ssid": "Home", "vpn": True}

    def test_under_a_vpn_without_a_wifi_address_the_link_is_a_cable(self, run_lua: RunLua) -> None:
        state = _call(run_lua, "network_state", _net("utun3", "lo0", "utun3", "en5"))

        assert state == {"kind": "wired", "vpn": True}

    @pytest.mark.parametrize(
        "interfaces",
        [(), ("utun3", "utun4"), ("lo0", "utun3")],
        ids=["none-listed", "tunnels-only", "loopback-and-tunnel"],
    )
    def test_a_vpn_with_no_link_under_it_is_offline_and_loopback_is_not_a_link(
        self, run_lua: RunLua, interfaces: tuple[str, ...]
    ) -> None:
        state = _call(run_lua, "network_state", _net("utun3", *interfaces))

        assert state == {"kind": "offline", "vpn": False}


class TestNetworkArgs:
    def test_before_the_first_reading_it_is_a_dim_wifi_glyph_alone(self, run_lua: RunLua) -> None:
        assert _args(run_lua, "network_args", None) == [
            "--set",
            "network",
            f"icon={WIFI}",
            f"icon.color={DIM}",
            "label.drawing=off",
        ]

    def test_offline_is_a_red_glyph_without_a_label(self, run_lua: RunLua) -> None:
        assert _args(run_lua, "network_args", {"kind": "offline", "vpn": False}) == [
            "--set",
            "network",
            f"icon={OFFLINE}",
            f"icon.color={ALERT}",
            "label.drawing=off",
        ]

    @pytest.mark.parametrize(
        ("state", "icon", "label"),
        [
            pytest.param({"kind": "wifi", "ssid": "Home", "vpn": False}, WIFI, "Home", id="name"),
            pytest.param(
                {"kind": "wifi", "ssid": "Home", "vpn": True},
                WIFI,
                f"Home {LOCK}",
                id="name-under-vpn",
            ),
            pytest.param({"kind": "wifi", "vpn": True}, WIFI, LOCK, id="unnamed-under-vpn"),
            pytest.param({"kind": "wired", "vpn": True}, WIRED, LOCK, id="cable-under-vpn"),
        ],
    )
    def test_the_label_holds_the_name_and_the_lock_when_there_is_either(
        self, run_lua: RunLua, state: Table, icon: str, label: str
    ) -> None:
        assert _args(run_lua, "network_args", state) == [
            "--set",
            "network",
            f"icon={icon}",
            f"icon.color={FG}",
            "label.drawing=on",
            f"label={label}",
            f"label.color={FG}",
        ]

    @pytest.mark.parametrize(
        ("kind", "icon"), [("wifi", WIFI), ("wired", WIRED)], ids=["wifi", "wired"]
    )
    def test_there_is_no_label_when_there_is_nothing_to_say(
        self, run_lua: RunLua, kind: str, icon: str
    ) -> None:
        assert _args(run_lua, "network_args", {"kind": kind, "vpn": False}) == [
            "--set",
            "network",
            f"icon={icon}",
            f"icon.color={FG}",
            "label.drawing=off",
        ]

    def test_a_name_is_cut_after_sixteen_characters(self, run_lua: RunLua) -> None:
        script = f"{PRELUDE}print(encode(s.SSID_CHARS))"

        assert run_lua(script, {"root": HAMMERSPOON}) == 16

    @pytest.mark.parametrize(
        "char",
        ["a", "\u00e9", "\u65e5", "\U0001f4f6"],
        ids=["one-byte", "two-bytes", "three-bytes", "four-bytes"],
    )
    @pytest.mark.parametrize(
        ("length", "kept", "tail"),
        [(15, 15, ""), (16, 16, ""), (17, 16, ELLIPSIS), (32, 16, ELLIPSIS)],
    )
    def test_the_cut_counts_characters_not_bytes(
        self, run_lua: RunLua, char: str, length: int, kept: int, tail: str
    ) -> None:
        state: Table = {"kind": "wifi", "ssid": char * length, "vpn": False}

        args = _args(run_lua, "network_args", state)

        assert f"label={char * kept}{tail}" in args

    def test_the_lock_follows_a_cut_name(self, run_lua: RunLua) -> None:
        state: Table = {"kind": "wifi", "ssid": "a" * 17, "vpn": True}

        args = _args(run_lua, "network_args", state)

        assert f"label={'a' * 16}{ELLIPSIS} {LOCK}" in args


class TestDiskPercent:
    def test_the_data_volume_is_read_in_preference_to_the_system_snapshot(
        self, run_lua: RunLua
    ) -> None:
        volumes: Table = {"/": _volume(1000, 900), DATA_VOLUME: _volume(1000, 250)}

        assert _call(run_lua, "disk_percent", volumes) == 75

    @pytest.mark.parametrize(
        "data_volume",
        [None, _volume(0, 0), _volume(None, 5)],
        ids=["absent", "zero-capacity", "no-total"],
    )
    def test_the_root_volume_is_read_when_the_data_volume_cannot_be(
        self, run_lua: RunLua, data_volume: Table | None
    ) -> None:
        volumes: Table = {"/": _volume(1000, 900), DATA_VOLUME: data_volume}

        assert _call(run_lua, "disk_percent", volumes) == 10

    @pytest.mark.parametrize(
        "volume",
        [
            pytest.param(_volume(None, 5), id="no-total"),
            pytest.param(_volume(10, None), id="no-free"),
            pytest.param(_volume(0, 0), id="zero-total"),
            pytest.param(_volume(-10, 5), id="negative-total"),
            pytest.param(_volume(10, -1), id="negative-free"),
            pytest.param(_volume("10", 5), id="text-total"),
            pytest.param(_volume(10, "5"), id="text-free"),
        ],
    )
    def test_a_volume_without_a_usable_capacity_gives_no_reading(
        self, run_lua: RunLua, volume: Table
    ) -> None:
        assert _call(run_lua, "disk_percent", {DATA_VOLUME: volume}) is None

    @pytest.mark.parametrize("volumes", [None, {}, "volumes"], ids=["nil", "empty", "text"])
    def test_no_volumes_give_no_reading(self, run_lua: RunLua, volumes: JsonValue) -> None:
        assert _call(run_lua, "disk_percent", volumes) is None

    def test_more_free_than_total_counts_as_an_empty_volume(self, run_lua: RunLua) -> None:
        assert _call(run_lua, "disk_percent", {DATA_VOLUME: _volume(1000, 1500)}) == 0

    @pytest.mark.parametrize(
        ("total", "free", "percent"),
        [(1000, 206, 79), (1000, 205, 80), (200, 1, 100), (1000, 0, 100), (1000, 1000, 0)],
    )
    def test_the_share_in_use_is_rounded_to_the_nearest_percent(
        self, run_lua: RunLua, total: int, free: int, percent: int
    ) -> None:
        assert _call(run_lua, "disk_percent", {DATA_VOLUME: _volume(total, free)}) == percent


class TestDiskArgs:
    @pytest.mark.parametrize(
        ("percent", "colour"),
        [(0, FG), (79, FG), (80, WARN), (89, WARN), (90, ALERT), (100, ALERT)],
    )
    def test_the_reading_turns_yellow_at_eighty_and_red_at_ninety(
        self, run_lua: RunLua, percent: int, colour: str
    ) -> None:
        assert _args(run_lua, "disk_args", percent) == [
            "--set",
            "disk",
            f"icon={DISK}",
            f"icon.color={colour}",
            f"label={percent}%",
            f"label.color={colour}",
        ]

    def test_no_reading_is_dim_dashes(self, run_lua: RunLua) -> None:
        assert _args(run_lua, "disk_args", None) == [
            "--set",
            "disk",
            f"icon={DISK}",
            f"icon.color={DIM}",
            "label=--",
            f"label.color={DIM}",
        ]


class TestHeadphonesPercent:
    @pytest.mark.parametrize(
        ("output", "device"),
        [
            pytest.param(None, _device(single=50), id="no-output"),
            pytest.param(_output(bluetooth=False), _device(single=50), id="not-bluetooth"),
            pytest.param(_output(bluetooth=None), _device(single=50), id="transport-unknown"),
            pytest.param(_output(None), _device(None, single=50), id="no-name"),
            pytest.param(_output(""), _device("", single=50), id="empty-name"),
        ],
    )
    def test_only_a_named_bluetooth_output_has_a_level(
        self, run_lua: RunLua, output: Table | None, device: Table
    ) -> None:
        assert _call(run_lua, "headphones_percent", output, [device]) is None

    @pytest.mark.parametrize(
        ("device", "percent"),
        [
            pytest.param(_device(single=80), 80, id="single"),
            pytest.param(_device(single=80, left=10, right=20), 80, id="single-over-buds"),
            pytest.param(_device(left=70, right=40), 40, id="right-bud-lower"),
            pytest.param(_device(left=40, right=70), 40, id="left-bud-lower"),
            pytest.param(_device(left=0, right=55), 55, id="left-bud-unknown"),
            pytest.param(_device(left=55, right=0), 55, id="right-bud-unknown"),
            pytest.param(_device(single=0, left=35, right=45), 35, id="single-unknown"),
            pytest.param(_device(single="85"), 85, id="text-single"),
            pytest.param(_device(left="60", right="45"), 45, id="text-buds"),
        ],
    )
    def test_the_level_is_the_single_one_else_the_lower_known_bud(
        self, run_lua: RunLua, device: Table, percent: int
    ) -> None:
        assert _call(run_lua, "headphones_percent", _output(), [device]) == percent

    @pytest.mark.parametrize(
        "device",
        [
            pytest.param(_device(single=0, left=0, right=0), id="zeros"),
            pytest.param(_device(single="0", left="0", right="0"), id="text-zeros"),
            pytest.param(_device(), id="no-levels"),
        ],
    )
    def test_a_device_that_knows_no_level_gives_none(self, run_lua: RunLua, device: Table) -> None:
        assert _call(run_lua, "headphones_percent", _output(), [device]) is None

    def test_another_devices_level_is_not_borrowed(self, run_lua: RunLua) -> None:
        devices = [_device("Magic Mouse", single=90)]

        assert _call(run_lua, "headphones_percent", _output(), devices) is None

    def test_devices_are_found_whatever_the_table_is_keyed_by(self, run_lua: RunLua) -> None:
        devices: Table = {
            "aa-bb": _device("Magic Mouse", single=90),
            "cc-dd": _device(single=65),
        }

        assert _call(run_lua, "headphones_percent", _output(), devices) == 65


class TestHeadphonesArgs:
    def test_without_a_level_the_item_is_hidden(self, run_lua: RunLua) -> None:
        assert _args(run_lua, "headphones_args", None) == [
            "--set",
            "headphones",
            "drawing=off",
        ]

    @pytest.mark.parametrize(("percent", "colour"), [(1, ALERT), (20, ALERT), (21, FG), (100, FG)])
    def test_a_level_is_drawn_red_at_twenty_or_less(
        self, run_lua: RunLua, percent: int, colour: str
    ) -> None:
        assert _args(run_lua, "headphones_args", percent) == [
            "--set",
            "headphones",
            "drawing=on",
            f"icon={HEADPHONES}",
            f"icon.color={colour}",
            f"label={percent}%",
            f"label.color={colour}",
        ]


class TestPrivacyArgs:
    @pytest.mark.parametrize("camera", [False, True], ids=["camera-off", "camera-on"])
    @pytest.mark.parametrize("mic", [False, True], ids=["mic-off", "mic-on"])
    def test_each_indicator_is_drawn_only_while_its_device_is_in_use(
        self, run_lua: RunLua, *, camera: bool, mic: bool
    ) -> None:
        def item(name: str, icon: str, colour: str, *, on: bool) -> list[str]:
            if not on:
                return ["--set", name, "drawing=off"]
            return ["--set", name, "drawing=on", f"icon={icon}", f"icon.color={colour}"]

        args = _args(run_lua, "privacy_args", {"camera": camera, "mic": mic})

        assert args == [
            *item("privacy.camera", CAMERA, CAMERA_GREEN, on=camera),
            *item("privacy.mic", MIC, WARN, on=mic),
        ]
