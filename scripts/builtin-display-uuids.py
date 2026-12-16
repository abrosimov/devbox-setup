#!/usr/bin/env python3
# Print, as one JSON array, the UUIDs of this Mac's built-in displays in the form
# Rift keys `[settings.layout.gaps.per_display."<UUID>"]` by. A closed lid takes
# the built-in display offline, so the last non-empty answer is kept in the
# --cache file and printed whenever CoreGraphics reports no built-in display.
#
# Self-contained, standard library only — run by configure_window_manager.yml
# with the playbook's own interpreter. A failure exits 1 with nothing on stdout,
# which the playbook reads as "no override". Tests: tests/scripts/.
from __future__ import annotations

import argparse
import ctypes
import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

CORE_GRAPHICS: Final = "/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics"
COLOR_SYNC: Final = "/System/Library/Frameworks/ColorSync.framework/ColorSync"
CORE_FOUNDATION: Final = "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation"
MAX_DISPLAYS: Final = 32
CG_ERROR_SUCCESS: Final = 0
CF_STRING_ENCODING_UTF8: Final = 0x08000100
UUID_STRING_BUFFER_SIZE: Final = 64
DISPLAY_UUID: Final = re.compile(r"[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}")

type JsonValue = bool | int | float | str | Sequence[JsonValue] | Mapping[str, JsonValue] | None


class DisplayQueryError(Exception):
    pass


class CacheError(Exception):
    pass


class CoreGraphicsDisplays:
    def __init__(self) -> None:
        graphics = ctypes.CDLL(CORE_GRAPHICS)
        color_sync = ctypes.CDLL(COLOR_SYNC)
        foundation = ctypes.CDLL(CORE_FOUNDATION)

        self.__get_online_display_list = graphics.CGGetOnlineDisplayList
        self.__get_online_display_list.argtypes = [
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
        ]
        self.__get_online_display_list.restype = ctypes.c_int32

        self.__is_builtin = graphics.CGDisplayIsBuiltin
        self.__is_builtin.argtypes = [ctypes.c_uint32]
        self.__is_builtin.restype = ctypes.c_int

        self.__create_uuid = color_sync.CGDisplayCreateUUIDFromDisplayID
        self.__create_uuid.argtypes = [ctypes.c_uint32]
        self.__create_uuid.restype = ctypes.c_void_p

        self.__create_uuid_string = foundation.CFUUIDCreateString
        self.__create_uuid_string.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        self.__create_uuid_string.restype = ctypes.c_void_p

        self.__get_c_string = foundation.CFStringGetCString
        self.__get_c_string.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_long,
            ctypes.c_uint32,
        ]
        self.__get_c_string.restype = ctypes.c_bool

        self.__release = foundation.CFRelease
        self.__release.argtypes = [ctypes.c_void_p]
        self.__release.restype = None

    def online(self) -> list[int]:
        display_ids = (ctypes.c_uint32 * MAX_DISPLAYS)()
        count = ctypes.c_uint32()
        error = int(self.__get_online_display_list(MAX_DISPLAYS, display_ids, ctypes.byref(count)))
        if error != CG_ERROR_SUCCESS:
            msg = f"CGGetOnlineDisplayList returned CGError {error}"
            raise DisplayQueryError(msg)
        return [int(display_id) for display_id in display_ids[: min(count.value, MAX_DISPLAYS)]]

    def is_builtin(self, display_id: int) -> bool:
        return int(self.__is_builtin(display_id)) != 0

    def uuid(self, display_id: int) -> str:
        uuid_ref = self.__create_uuid(display_id)
        if not uuid_ref:
            msg = f"display {display_id} has no UUID"
            raise DisplayQueryError(msg)
        try:
            string_ref = self.__create_uuid_string(None, uuid_ref)
            if not string_ref:
                msg = f"display {display_id}: CFUUIDCreateString failed"
                raise DisplayQueryError(msg)
            try:
                buffer = ctypes.create_string_buffer(UUID_STRING_BUFFER_SIZE)
                if not self.__get_c_string(
                    string_ref, buffer, UUID_STRING_BUFFER_SIZE, CF_STRING_ENCODING_UTF8
                ):
                    msg = f"display {display_id}: CFStringGetCString failed"
                    raise DisplayQueryError(msg)
                return buffer.value.decode("utf-8")
            finally:
                self.__release(string_ref)
        finally:
            self.__release(uuid_ref)


def builtin_display_uuids() -> list[str]:
    displays = CoreGraphicsDisplays()
    uuids = sorted(
        displays.uuid(display_id)
        for display_id in displays.online()
        if displays.is_builtin(display_id)
    )
    for uuid in uuids:
        if not DISPLAY_UUID.fullmatch(uuid):
            msg = f"CoreGraphics reported a malformed display UUID: {uuid!r}"
            raise DisplayQueryError(msg)
    return uuids


def parse_cache(text: str) -> list[str]:
    try:
        document: JsonValue = json.loads(text)
    except json.JSONDecodeError as err:
        msg = f"not JSON: {err}"
        raise CacheError(msg) from err
    match document:
        case [*entries]:
            return sorted({parse_display_uuid(entry) for entry in entries})
        case _:
            msg = "expected a JSON array of display UUIDs"
            raise CacheError(msg)


def parse_display_uuid(value: JsonValue) -> str:
    match value:
        case str(uuid) if DISPLAY_UUID.fullmatch(uuid):
            return uuid
        case _:
            msg = f"not a display UUID: {value!r}"
            raise CacheError(msg)


def read_cache(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    except (OSError, UnicodeDecodeError) as err:
        msg = f"cannot read {path}: {err}"
        raise CacheError(msg) from err
    try:
        return parse_cache(text)
    except CacheError as err:
        msg = f"{path}: {err}"
        raise CacheError(msg) from err


def write_cache(path: Path, uuids: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Replaced atomically: a torn write would fail every later clamshell run.
    staging = path.with_name(f".{path.name}.tmp")
    staging.write_text(json.dumps(list(uuids)) + "\n", encoding="utf-8")
    staging.replace(path)


def resolve(found: Sequence[str], cache: Path) -> list[str]:
    if not found:
        return read_cache(cache)
    uuids = sorted(set(found))
    write_cache(cache, uuids)
    return uuids


def parse_arguments(argv: Sequence[str] | None) -> Path:
    parser = argparse.ArgumentParser(description="Print the built-in display UUIDs as JSON.")
    parser.add_argument("--cache", type=Path, required=True)
    cache: Path = parser.parse_args(argv).cache
    return cache


def main(
    argv: Sequence[str] | None = None,
    find_builtin: Callable[[], list[str]] = builtin_display_uuids,
) -> int:
    cache = parse_arguments(argv)
    try:
        found = find_builtin()
    except (OSError, AttributeError, DisplayQueryError) as err:
        print(f"builtin-display-uuids: cannot ask CoreGraphics: {err}", file=sys.stderr)
        return 1
    try:
        uuids = resolve(found, cache)
    except CacheError as err:
        print(f"builtin-display-uuids: malformed cache: {err}", file=sys.stderr)
        return 1
    except OSError as err:
        print(f"builtin-display-uuids: cannot write cache {cache}: {err}", file=sys.stderr)
        return 1
    print(json.dumps(uuids))
    return 0


if __name__ == "__main__":
    sys.exit(main())
