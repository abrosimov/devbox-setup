from __future__ import annotations

import ctypes
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from types import ModuleType

SCRIPT: Final = Path(__file__).resolve().parents[2] / "scripts/builtin-display-uuids.py"
CORE_GRAPHICS: Final = "/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics"
COLOR_SYNC: Final = "/System/Library/Frameworks/ColorSync.framework/ColorSync"
CORE_FOUNDATION: Final = "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation"
UTF8_ENCODING: Final = 0x08000100
PREFIX: Final = "builtin-display-uuids: "
UUID_A: Final = "0A1B2C3D-4E5F-6A7B-8C9D-0E1F2A3B4C5D"
UUID_B: Final = "FFFFFFFF-0000-1111-2222-333333333333"
UUID_C: Final = "12345678-ABCD-4EF0-9876-543210FEDCBA"
UUID_SHAPE: Final = re.compile(r"[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}")
UUID_REF_BASE: Final = 0x10000
STRING_REF_BASE: Final = 0x20000
SYMBOLS: Final = (
    "CGGetOnlineDisplayList",
    "CGDisplayIsBuiltin",
    "CGDisplayCreateUUIDFromDisplayID",
    "CFUUIDCreateString",
    "CFStringGetCString",
    "CFRelease",
)


@dataclass(frozen=True)
class Display:
    display_id: int
    uuid: str
    builtin: bool


def as_int(value: object) -> int:
    assert isinstance(value, int)
    return value


class FakeSymbol:
    def __init__(self, behaviour: Callable[[Sequence[object]], int | None]) -> None:
        self.behaviour = behaviour
        self.argtypes: list[object] | None = None
        self.restype: object | None = None
        self.arguments: list[tuple[object, ...]] = []

    def __call__(self, *arguments: object) -> int | None:
        self.arguments.append(arguments)
        return self.behaviour(arguments)


class FakeLibrary:
    def __init__(self, symbols: dict[str, FakeSymbol], missing: frozenset[str]) -> None:
        self.symbols = symbols
        self.missing = missing

    def __getattr__(self, name: str) -> FakeSymbol:
        if name in self.missing or name not in self.symbols:
            message = f"{name}: undefined symbol"
            raise AttributeError(message)
        return self.symbols[name]


class FakeWorld:
    def __init__(
        self,
        displays: Sequence[Display],
        *,
        online_error: int = 0,
        reported_count: int | None = None,
        no_uuid: frozenset[int] = frozenset(),
        no_string: frozenset[int] = frozenset(),
        cstring_fails: frozenset[int] = frozenset(),
        missing: frozenset[str] = frozenset(),
    ) -> None:
        self.displays = {display.display_id: display for display in displays}
        self.order = [display.display_id for display in displays]
        self.online_error = online_error
        self.reported_count = reported_count
        self.no_uuid = no_uuid
        self.no_string = no_string
        self.cstring_fails = cstring_fails
        self.loaded: list[str] = []
        self.uuid_requests: list[int] = []
        self.allocators: list[object] = []
        self.string_calls: list[tuple[int, int, int]] = []
        self.created: list[int] = []
        self.released: list[int] = []
        self.online = FakeSymbol(self.get_online)
        self.is_builtin = FakeSymbol(self.get_builtin)
        self.create_uuid = FakeSymbol(self.get_uuid)
        self.create_string = FakeSymbol(self.get_uuid_string)
        self.get_c_string = FakeSymbol(self.copy_string)
        self.release = FakeSymbol(self.drop)
        self.libraries = {
            CORE_GRAPHICS: FakeLibrary(
                {"CGGetOnlineDisplayList": self.online, "CGDisplayIsBuiltin": self.is_builtin},
                missing,
            ),
            COLOR_SYNC: FakeLibrary(
                {"CGDisplayCreateUUIDFromDisplayID": self.create_uuid}, missing
            ),
            CORE_FOUNDATION: FakeLibrary(
                {
                    "CFUUIDCreateString": self.create_string,
                    "CFStringGetCString": self.get_c_string,
                    "CFRelease": self.release,
                },
                missing,
            ),
        }

    def cdll(self, name: str) -> FakeLibrary:
        self.loaded.append(name)
        return self.libraries[name]

    def get_online(self, arguments: Sequence[object]) -> int:
        limit, ids, count = arguments
        assert isinstance(ids, ctypes.Array)
        assert isinstance(count, ctypes.c_uint32)
        if self.online_error:
            return self.online_error
        written = self.order[: as_int(limit)]
        for slot, display_id in enumerate(written):
            ids[slot] = display_id
        count.value = len(written) if self.reported_count is None else self.reported_count
        return 0

    def get_builtin(self, arguments: Sequence[object]) -> int:
        return int(self.displays[as_int(arguments[0])].builtin)

    def get_uuid(self, arguments: Sequence[object]) -> int | None:
        display_id = as_int(arguments[0])
        self.uuid_requests.append(display_id)
        if display_id in self.no_uuid:
            return None
        self.created.append(UUID_REF_BASE + display_id)
        return UUID_REF_BASE + display_id

    def get_uuid_string(self, arguments: Sequence[object]) -> int | None:
        allocator, uuid_ref = arguments
        self.allocators.append(allocator)
        display_id = as_int(uuid_ref) - UUID_REF_BASE
        if display_id in self.no_string:
            return None
        self.created.append(STRING_REF_BASE + display_id)
        return STRING_REF_BASE + display_id

    def copy_string(self, arguments: Sequence[object]) -> bool:
        string_ref, buffer, size, encoding = arguments
        assert isinstance(buffer, ctypes.Array)
        self.string_calls.append((as_int(string_ref), as_int(size), as_int(encoding)))
        display_id = as_int(string_ref) - STRING_REF_BASE
        if display_id in self.cstring_fails:
            return False
        buffer.value = self.displays[display_id].uuid.encode("utf-8")
        return True

    def drop(self, arguments: Sequence[object]) -> None:
        self.released.append(as_int(arguments[0]))


def passthrough(value: ctypes.c_uint32) -> ctypes.c_uint32:
    return value


def install(monkeypatch: pytest.MonkeyPatch, world: FakeWorld) -> FakeWorld:
    monkeypatch.setattr(ctypes, "CDLL", world.cdll)
    monkeypatch.setattr(ctypes, "byref", passthrough)
    return world


@pytest.fixture
def script(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    spec = importlib.util.spec_from_file_location("builtin_display_uuids", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module


def finder(*uuids: str) -> Callable[[], list[str]]:
    return lambda: list(uuids)


def run_main(
    script: ModuleType,
    capsys: pytest.CaptureFixture[str],
    cache: Path,
    find_builtin: Callable[[], list[str]],
) -> tuple[int, str, str]:
    status = script.main(["--cache", str(cache)], find_builtin=find_builtin)
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def cached(path: Path) -> list[str]:
    document = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(document, list)
    return document


class TestMainWithDisplaysFound:
    def test_the_sorted_list_is_printed_as_one_json_line(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        status, out, err = run_main(
            script, capsys, tmp_path / "cache.json", finder(UUID_B, UUID_A, UUID_C)
        )

        assert status == 0
        assert out == json.dumps([UUID_A, UUID_C, UUID_B]) + "\n"
        assert err == ""

    def test_the_cache_is_written_with_missing_parents_and_nothing_else_is_left(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "state" / "devbox" / "uuids.json"

        status, _, _ = run_main(script, capsys, cache, finder(UUID_B, UUID_A))

        assert status == 0
        assert cached(cache) == [UUID_A, UUID_B]
        assert [path.name for path in cache.parent.iterdir()] == [cache.name]

    def test_a_found_list_replaces_the_cache_it_finds(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "uuids.json"
        cache.write_text(json.dumps([UUID_C, UUID_B]), encoding="utf-8")

        status, out, _ = run_main(script, capsys, cache, finder(UUID_A))

        assert status == 0
        assert json.loads(out) == [UUID_A]
        assert cached(cache) == [UUID_A]
        assert [path.name for path in tmp_path.iterdir()] == [cache.name]

    def test_a_found_list_replaces_a_cache_that_would_not_parse(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "uuids.json"
        cache.write_bytes(b"\xff not json")

        status, out, err = run_main(script, capsys, cache, finder(UUID_A))

        assert (status, json.loads(out), err) == (0, [UUID_A], "")
        assert cached(cache) == [UUID_A]

    def test_what_was_cached_is_what_a_later_clamshell_run_prints(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "uuids.json"
        run_main(script, capsys, cache, finder(UUID_B, UUID_A))

        status, out, err = run_main(script, capsys, cache, finder())

        assert (status, json.loads(out), err) == (0, [UUID_A, UUID_B], "")

    def test_a_relative_cache_path_works_from_the_current_directory(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.chdir(tmp_path)

        status, out, _ = run_main(script, capsys, Path("uuids.json"), finder(UUID_A))

        assert (status, json.loads(out)) == (0, [UUID_A])
        assert cached(tmp_path / "uuids.json") == [UUID_A]

    def test_the_equals_form_of_the_cache_option_is_accepted(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "uuids.json"

        status = script.main([f"--cache={cache}"], find_builtin=finder(UUID_A))

        assert status == 0
        assert capsys.readouterr().out == json.dumps([UUID_A]) + "\n"
        assert cached(cache) == [UUID_A]

    def test_a_cache_that_cannot_be_replaced_keeps_its_old_content(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        cache = tmp_path / "uuids.json"
        cache.write_text(json.dumps([UUID_C]), encoding="utf-8")
        before = cache.read_bytes()

        def refuse(*_arguments: Path) -> Path:
            message = "replace refused"
            raise OSError(message)

        monkeypatch.setattr(Path, "replace", refuse)

        status, out, err = run_main(script, capsys, cache, finder(UUID_A))

        assert (status, out) == (1, "")
        assert err.startswith(PREFIX)
        assert cache.read_bytes() == before

    def test_a_cache_directory_that_cannot_be_created_fails_with_nothing_on_stdout(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        blocker = tmp_path / "state"
        blocker.write_text("a file where a directory is needed", encoding="utf-8")
        cache = blocker / "uuids.json"

        status, out, err = run_main(script, capsys, cache, finder(UUID_A))

        assert (status, out) == (1, "")
        assert err.startswith(PREFIX)
        assert str(cache) in err
        assert blocker.read_text(encoding="utf-8") == "a file where a directory is needed"

    def test_a_cache_path_that_is_a_directory_fails_with_nothing_on_stdout(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "uuids.json"
        cache.mkdir()

        status, out, err = run_main(script, capsys, cache, finder(UUID_A))

        assert (status, out) == (1, "")
        assert err.startswith(PREFIX)
        assert str(cache) in err
        assert cache.is_dir()


class TestMainWithNoDisplayFound:
    def test_without_a_cache_the_answer_is_an_empty_list_and_no_file_is_created(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "state" / "uuids.json"

        status, out, err = run_main(script, capsys, cache, finder())

        assert (status, out, err) == (0, "[]\n", "")
        assert not cache.parent.exists()

    @pytest.mark.parametrize(
        ("content", "expected"),
        [
            pytest.param(json.dumps([UUID_B, UUID_A]), [UUID_A, UUID_B], id="unsorted"),
            pytest.param(json.dumps([UUID_A]) + "\n", [UUID_A], id="one-with-newline"),
            pytest.param("[]", [], id="empty-list"),
            pytest.param(f'  [\n  "{UUID_C}"\n ]\n\n', [UUID_C], id="padded"),
        ],
    )
    def test_a_valid_cache_is_printed_sorted_and_left_exactly_as_it_was(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        tmp_path: Path,
        content: str,
        expected: list[str],
    ) -> None:
        cache = tmp_path / "uuids.json"
        cache.write_text(content, encoding="utf-8")

        status, out, err = run_main(script, capsys, cache, finder())

        assert (status, err) == (0, "")
        assert out == json.dumps(expected) + "\n"
        assert cache.read_text(encoding="utf-8") == content
        assert [path.name for path in tmp_path.iterdir()] == [cache.name]

    def test_a_cache_naming_a_display_twice_prints_it_once(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "uuids.json"
        cache.write_text(json.dumps([UUID_A, UUID_A]), encoding="utf-8")

        status, out, _ = run_main(script, capsys, cache, finder())

        assert status == 0
        assert json.loads(out) == [UUID_A]

    @pytest.mark.parametrize(
        "content",
        [
            pytest.param(b"", id="empty-file"),
            pytest.param(b"nonsense", id="not-json"),
            pytest.param(b"[", id="truncated"),
            pytest.param(f'["{UUID_A}"'.encode(), id="torn-write"),
            pytest.param(b"\xff\xfe[]", id="not-utf-8"),
            pytest.param(b"\xef\xbb\xbf[]", id="byte-order-mark"),
            pytest.param(b"{}", id="empty-object"),
            pytest.param(json.dumps({"uuids": [UUID_A]}).encode(), id="object-with-the-list"),
            pytest.param(json.dumps(UUID_A).encode(), id="bare-string"),
            pytest.param(b"null", id="null"),
            pytest.param(b"5", id="number"),
            pytest.param(b"true", id="boolean"),
            pytest.param(b"[1]", id="number-entry"),
            pytest.param(b"[NaN]", id="nan-entry"),
            pytest.param(b"[null]", id="null-entry"),
            pytest.param(json.dumps([[UUID_A]]).encode(), id="nested-list"),
            pytest.param(json.dumps([{"uuid": UUID_A}]).encode(), id="object-entry"),
            pytest.param(json.dumps([UUID_A, 7]).encode(), id="one-good-one-number"),
            pytest.param(json.dumps([UUID_A, UUID_B.lower()]).encode(), id="one-good-one-lower"),
            pytest.param(json.dumps([UUID_A.lower()]).encode(), id="lowercase"),
            pytest.param(json.dumps([f"{{{UUID_A}}}"]).encode(), id="braces"),
            pytest.param(json.dumps([f" {UUID_A}"]).encode(), id="leading-space"),
            pytest.param(json.dumps([f"{UUID_A} "]).encode(), id="trailing-space"),
            pytest.param(json.dumps([f"{UUID_A}\n"]).encode(), id="trailing-newline"),
            pytest.param(json.dumps([UUID_A[:-1]]).encode(), id="one-digit-short"),
            pytest.param(json.dumps([UUID_A + "0"]).encode(), id="one-digit-long"),
            pytest.param(json.dumps([UUID_A.replace("-", "")]).encode(), id="no-dashes"),
            pytest.param(json.dumps([UUID_A.replace("0", "G", 1)]).encode(), id="not-hex"),
            pytest.param(json.dumps([""]).encode(), id="empty-string"),
        ],
    )
    def test_a_cache_that_is_not_a_json_array_of_uppercase_uuids_fails_naming_the_file(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        tmp_path: Path,
        content: bytes,
    ) -> None:
        cache = tmp_path / "uuids.json"
        cache.write_bytes(content)

        status, out, err = run_main(script, capsys, cache, finder())

        assert (status, out) == (1, "")
        assert err.startswith(PREFIX)
        assert str(cache) in err
        assert "Traceback" not in err
        assert cache.read_bytes() == content

    def test_a_cache_path_that_is_a_directory_fails_naming_the_path(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "uuids.json"
        cache.mkdir()

        status, out, err = run_main(script, capsys, cache, finder())

        assert (status, out) == (1, "")
        assert err.startswith(PREFIX)
        assert str(cache) in err

    def test_a_cache_that_cannot_be_opened_fails_naming_the_path(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], tmp_path: Path
    ) -> None:
        cache = tmp_path / "uuids.json"
        cache.write_text(json.dumps([UUID_A]), encoding="utf-8")
        cache.chmod(0o000)
        try:
            status, out, err = run_main(script, capsys, cache, finder())
        finally:
            cache.chmod(0o600)

        assert (status, out) == (1, "")
        assert err.startswith(PREFIX)
        assert str(cache) in err


class TestMainWhenCoreGraphicsCannotBeAsked:
    @pytest.mark.parametrize(
        "make_error",
        [
            pytest.param(lambda _script: OSError("dlopen refused"), id="oserror"),
            pytest.param(lambda _script: AttributeError("symbol not found"), id="attributeerror"),
            pytest.param(lambda script: script.DisplayQueryError("CGError 1001"), id="query"),
        ],
    )
    @pytest.mark.parametrize("cache_before", [None, [UUID_C]], ids=["no-cache", "valid-cache"])
    def test_the_failure_exits_one_with_nothing_on_stdout_and_the_cache_is_not_used(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        tmp_path: Path,
        make_error: Callable[[ModuleType], Exception],
        cache_before: list[str] | None,
    ) -> None:
        cache = tmp_path / "state" / "uuids.json"
        if cache_before is not None:
            cache.parent.mkdir()
            cache.write_text(json.dumps(cache_before), encoding="utf-8")
        error = make_error(script)

        def failing() -> list[str]:
            raise error

        status, out, err = run_main(script, capsys, cache, failing)

        assert (status, out) == (1, "")
        assert err.startswith(PREFIX)
        assert "CoreGraphics" in err
        assert str(error) in err
        if cache_before is None:
            assert not cache.parent.exists()
        else:
            assert cached(cache) == cache_before

    @pytest.mark.parametrize("symbol", SYMBOLS)
    def test_a_symbol_the_framework_lacks_is_named_in_the_failure(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        symbol: str,
    ) -> None:
        display = Display(1, UUID_A, builtin=True)
        install(monkeypatch, FakeWorld([display], missing=frozenset({symbol})))
        cache = tmp_path / "uuids.json"

        status = script.main(["--cache", str(cache)])

        captured = capsys.readouterr()
        assert status == 1
        assert captured.out == ""
        assert captured.err.startswith(PREFIX)
        assert "CoreGraphics" in captured.err
        assert symbol in captured.err
        assert not cache.exists()

    def test_a_framework_that_cannot_be_loaded_fails_with_nothing_on_stdout(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        def cdll(name: str) -> FakeLibrary:
            message = f"{name}: cannot open shared object file"
            raise OSError(message)

        monkeypatch.setattr(ctypes, "CDLL", cdll)

        status = script.main(["--cache", str(tmp_path / "uuids.json")])

        captured = capsys.readouterr()
        assert status == 1
        assert captured.out == ""
        assert captured.err.startswith(PREFIX)
        assert "CoreGraphics" in captured.err

    def test_an_error_from_the_system_is_not_masked_by_a_cache_that_has_a_list(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        install(monkeypatch, FakeWorld([], online_error=1001))
        cache = tmp_path / "uuids.json"
        cache.write_text(json.dumps([UUID_A]), encoding="utf-8")

        status = script.main(["--cache", str(cache)])

        captured = capsys.readouterr()
        assert (status, captured.out) == (1, "")
        assert "1001" in captured.err


class TestArguments:
    @pytest.mark.parametrize(
        "argv",
        [
            pytest.param([], id="nothing"),
            pytest.param(["--cache"], id="option-without-value"),
            pytest.param(["somewhere.json"], id="positional-only"),
            pytest.param(["--cache", "somewhere.json", "--bogus"], id="unknown-option"),
            pytest.param(["--cache", "a.json", "--cache"], id="repeated-without-value"),
        ],
    )
    def test_missing_or_unknown_arguments_exit_two_with_nothing_on_stdout_and_ask_nothing(
        self, script: ModuleType, capsys: pytest.CaptureFixture[str], argv: list[str]
    ) -> None:
        asked: list[str] = []

        def spy() -> list[str]:
            asked.append("asked")
            return [UUID_A]

        with pytest.raises(SystemExit) as stop:
            script.main(argv, find_builtin=spy)

        captured = capsys.readouterr()
        assert stop.value.code == 2
        assert captured.out == ""
        assert captured.err != ""
        assert asked == []


class TestCoreGraphicsDisplays:
    def test_only_the_built_in_displays_uuid_is_returned_and_the_others_are_not_asked_for(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        world = install(
            monkeypatch,
            FakeWorld(
                [
                    Display(11, UUID_B, builtin=False),
                    Display(22, UUID_A, builtin=True),
                    Display(33, UUID_C, builtin=False),
                ]
            ),
        )

        assert script.builtin_display_uuids() == [UUID_A]
        assert world.uuid_requests == [22]

    def test_every_built_in_display_is_returned_sorted(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        install(
            monkeypatch,
            FakeWorld([Display(1, UUID_B, builtin=True), Display(2, UUID_A, builtin=True)]),
        )

        assert script.builtin_display_uuids() == [UUID_A, UUID_B]

    @pytest.mark.parametrize(
        "displays",
        [
            pytest.param([], id="no-display-online"),
            pytest.param([Display(1, UUID_B, builtin=False)], id="only-an-external-display"),
        ],
    )
    def test_no_built_in_display_online_gives_an_empty_list_and_no_uuid_requests(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch, displays: list[Display]
    ) -> None:
        world = install(monkeypatch, FakeWorld(displays))

        assert script.builtin_display_uuids() == []
        assert world.uuid_requests == []
        assert world.created == []

    def test_the_three_frameworks_are_loaded_by_their_full_system_paths(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        world = install(monkeypatch, FakeWorld([]))

        script.builtin_display_uuids()

        assert sorted(world.loaded) == sorted([CORE_GRAPHICS, COLOR_SYNC, CORE_FOUNDATION])

    def test_the_symbols_declare_the_signatures_the_frameworks_have(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        world = install(monkeypatch, FakeWorld([]))

        script.builtin_display_uuids()

        assert world.online.argtypes == [
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
        ]
        assert world.online.restype is ctypes.c_int32
        assert world.is_builtin.argtypes == [ctypes.c_uint32]
        assert world.is_builtin.restype is ctypes.c_int
        assert world.create_uuid.argtypes == [ctypes.c_uint32]
        assert world.create_uuid.restype is ctypes.c_void_p
        assert world.create_string.argtypes == [ctypes.c_void_p, ctypes.c_void_p]
        assert world.create_string.restype is ctypes.c_void_p
        assert world.get_c_string.argtypes == [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_long,
            ctypes.c_uint32,
        ]
        assert world.get_c_string.restype is ctypes.c_bool
        assert world.release.argtypes == [ctypes.c_void_p]
        assert world.release.restype is None

    def test_the_display_list_is_asked_for_with_room_for_thirty_two_displays(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        world = install(monkeypatch, FakeWorld([]))

        script.builtin_display_uuids()

        assert [arguments[0] for arguments in world.online.arguments] == [32]
        assert [len(arguments) for arguments in world.online.arguments] == [3]

    def test_the_uuid_string_is_read_as_utf8_into_a_buffer_that_holds_a_uuid(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        world = install(monkeypatch, FakeWorld([Display(5, UUID_A, builtin=True)]))

        script.builtin_display_uuids()

        assert world.string_calls == [
            (STRING_REF_BASE + 5, script.UUID_STRING_BUFFER_SIZE, UTF8_ENCODING)
        ]
        assert len(UUID_A) + 1 <= script.UUID_STRING_BUFFER_SIZE
        assert world.allocators == [None]

    def test_a_count_beyond_the_room_given_does_not_read_past_it(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        displays = [Display(n, UUID_B, builtin=False) for n in range(1, 33)]
        displays.append(Display(33, UUID_A, builtin=True))
        world = install(monkeypatch, FakeWorld(displays, reported_count=33))

        assert script.builtin_display_uuids() == []
        assert len(world.is_builtin.arguments) == 32

    @pytest.mark.parametrize("code", [1, 1000, 1001, -1])
    def test_a_core_graphics_error_is_reported_with_its_code(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch, code: int
    ) -> None:
        install(monkeypatch, FakeWorld([Display(1, UUID_A, builtin=True)], online_error=code))

        with pytest.raises(script.DisplayQueryError, match=rf"CGError {code}\b"):
            script.builtin_display_uuids()

    def test_a_display_without_a_uuid_is_an_error_with_nothing_to_release(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        world = install(
            monkeypatch,
            FakeWorld([Display(7, UUID_A, builtin=True)], no_uuid=frozenset({7})),
        )

        with pytest.raises(script.DisplayQueryError, match="display 7"):
            script.builtin_display_uuids()

        assert world.created == []
        assert world.released == []

    def test_a_uuid_that_cannot_become_a_string_is_an_error_and_the_uuid_is_released_once(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        world = install(
            monkeypatch,
            FakeWorld([Display(7, UUID_A, builtin=True)], no_string=frozenset({7})),
        )

        with pytest.raises(script.DisplayQueryError, match="display 7"):
            script.builtin_display_uuids()

        assert world.created == [UUID_REF_BASE + 7]
        assert world.released == [UUID_REF_BASE + 7]

    def test_a_string_that_cannot_be_copied_is_an_error_and_both_objects_are_released_once(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        world = install(
            monkeypatch,
            FakeWorld([Display(7, UUID_A, builtin=True)], cstring_fails=frozenset({7})),
        )

        with pytest.raises(script.DisplayQueryError, match="display 7"):
            script.builtin_display_uuids()

        assert Counter(world.created) == {UUID_REF_BASE + 7: 1, STRING_REF_BASE + 7: 1}
        assert Counter(world.released) == Counter(world.created)

    def test_a_successful_lookup_releases_what_it_created_exactly_once(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        world = install(
            monkeypatch,
            FakeWorld([Display(7, UUID_A, builtin=True), Display(8, UUID_B, builtin=True)]),
        )

        script.builtin_display_uuids()

        assert len(world.created) == 4
        assert Counter(world.released) == Counter(world.created)
        assert set(Counter(world.released).values()) == {1}

    @pytest.mark.parametrize(
        "reported",
        [
            pytest.param(UUID_A.lower(), id="lowercase"),
            pytest.param(f"{{{UUID_A}}}", id="braces"),
            pytest.param(UUID_A[:-1], id="short"),
            pytest.param(UUID_A.replace("-", ""), id="no-dashes"),
            pytest.param("", id="empty"),
        ],
    )
    def test_a_built_in_uuid_not_in_the_form_rift_keys_by_is_an_error_after_releasing_both(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch, reported: str
    ) -> None:
        world = install(monkeypatch, FakeWorld([Display(7, reported, builtin=True)]))

        with pytest.raises(script.DisplayQueryError, match="malformed"):
            script.builtin_display_uuids()

        assert Counter(world.released) == Counter(world.created)
        assert len(world.created) == 2

    def test_a_malformed_uuid_of_a_display_that_is_not_built_in_is_never_looked_at(
        self, script: ModuleType, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        install(
            monkeypatch,
            FakeWorld(
                [Display(1, "garbage", builtin=False), Display(2, UUID_A, builtin=True)],
            ),
        )

        assert script.builtin_display_uuids() == [UUID_A]

    def test_a_failure_goes_through_main_as_a_core_graphics_error(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        install(monkeypatch, FakeWorld([Display(7, UUID_A.lower(), builtin=True)]))
        cache = tmp_path / "uuids.json"

        status = script.main(["--cache", str(cache)])

        captured = capsys.readouterr()
        assert (status, captured.out) == (1, "")
        assert "CoreGraphics" in captured.err
        assert not cache.exists()

    def test_the_whole_path_prints_and_caches_what_the_frameworks_reported(
        self,
        script: ModuleType,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        install(
            monkeypatch,
            FakeWorld([Display(1, UUID_B, builtin=False), Display(2, UUID_A, builtin=True)]),
        )
        cache = tmp_path / "uuids.json"

        status = script.main(["--cache", str(cache)])

        assert status == 0
        assert capsys.readouterr().out == json.dumps([UUID_A]) + "\n"
        assert cached(cache) == [UUID_A]


class TestRunAsAScript:
    def test_the_answer_is_one_json_array_of_uuids_or_a_failure_that_says_why(
        self, tmp_path: Path
    ) -> None:
        cache = tmp_path / "state" / "uuids.json"

        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--cache", str(cache)],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

        if result.returncode == 0:
            assert result.stdout.endswith("\n")
            assert result.stdout.count("\n") == 1
            uuids = json.loads(result.stdout)
            assert isinstance(uuids, list)
            assert uuids == sorted(uuids)
            assert all(isinstance(uuid, str) and UUID_SHAPE.fullmatch(uuid) for uuid in uuids)
            assert cache.exists() is bool(uuids)
        else:
            assert result.returncode == 1
            assert result.stdout == ""
            assert result.stderr.startswith(PREFIX)
            assert not cache.exists()

    def test_a_missing_cache_option_exits_two_with_nothing_on_stdout(self) -> None:
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPT)],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

        assert result.returncode == 2
        assert result.stdout == ""
        assert "--cache" in result.stderr
