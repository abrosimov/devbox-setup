"""Behaviour of bar_inbox, the pure-Lua reader of the inbox entries, and of the bar item it feeds.

The module is plain Lua with no hs.* calls, so it runs under the `lua` interpreters that
tests/deploy/conftest.py finds. Its contract is the entry format of README.md ("Inbox"): what
the Python senders write must be read by it, and what it cannot read must still be listed so
that it can be dismissed.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Final, Protocol

import pytest
from otelbox_edge import inbox as edge_inbox

if TYPE_CHECKING:
    from types import ModuleType

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None
type Doc = dict[str, JsonValue]


class RunLua(Protocol):
    def __call__(self, script: str, data: object = None, /) -> JsonValue: ...


REPO_ROOT: Final = Path(__file__).resolve().parents[2]
MODULES: Final = REPO_ROOT / "roles/devbox/files/.hammerspoon/modules"
INBOX: Final = str(MODULES / "bar_inbox.lua")
RENDER: Final = str(MODULES / "bar_render.lua")

FG: Final = "0xffdcd7ba"
WARN: Final = "0xffff9e3b"
ALERT: Final = "0xffe46876"
INBOX_ICON: Final = "\uf01c"
STAGING_NAME: Final = ".tmpab12cd.tmp"

VALID: Final[Doc] = {
    "version": 1,
    "source": "pub-lease",
    "key": "restored",
    "severity": "info",
    "title": "Pub mode ended: WARP restored",
    "body": "lease expired; previous WARP state restored",
    "log": "/Users/me/Library/Logs/pub-lease.log",
    "first_seen": 1_000_000,
    "last_seen": 1_000_900,
    "count": 3,
}

FORMAT_TIME: Final = 'local function format_time(t) return "T" .. string.format("%d", t) end'


def _doc(**changes: JsonValue) -> Doc:
    document = dict(VALID)
    document.update(changes)
    return document


def _without(*keys: str) -> Doc:
    return {name: value for name, value in VALID.items() if name not in keys}


def _as_dict(value: JsonValue) -> Doc:
    assert isinstance(value, dict)
    return value


def _as_list(value: JsonValue) -> list[JsonValue]:
    assert isinstance(value, list)
    return value


def _strings(value: JsonValue) -> list[str]:
    items = _as_list(value)
    assert all(isinstance(item, str) for item in items)
    return [item for item in items if isinstance(item, str)]


def _lua(body: str) -> str:
    return f"local inbox = dofile({json.dumps(INBOX)})\n{FORMAT_TIME}\n{body}"


def _parse(
    run_lua: RunLua,
    document: JsonValue,
    file: str = "pub-lease-0123456789abcdef.json",
    mtime: JsonValue = None,
) -> Doc:
    script = _lua("print(encode(inbox.parse(DATA.doc, DATA.file, DATA.mtime)))")
    return _as_dict(run_lua(script, {"doc": document, "file": file, "mtime": mtime}))


def _settings(args: list[str]) -> dict[str, dict[str, str]]:
    settings: dict[str, dict[str, str]] = {}
    item = ""
    position = 0
    while position < len(args):
        if args[position] == "--set":
            item = args[position + 1]
            assert item not in settings, f"{item} is set twice"
            settings[item] = {}
            position += 2
            continue
        key, separator, value = args[position].partition("=")
        assert separator == "=", f"argument {args[position]!r} is not key=value"
        settings[item][key] = value
        position += 1
    return settings


class TestIsEntryName:
    @staticmethod
    def _accepted(run_lua: RunLua, name: JsonValue) -> bool:
        script = _lua("print(encode(inbox.is_entry_name(DATA.name)))")
        return run_lua(script, {"name": name}) is True

    @pytest.mark.parametrize(
        "name",
        [
            "pub-lease-0123456789abcdef.json",
            "openbao-backup-ffffffffffffffff.json",
            "a.json",
            "unreadable file.json",
            "x.y.json",
        ],
    )
    def test_a_json_file_with_a_visible_name_is_an_entry(self, run_lua: RunLua, name: str) -> None:
        assert self._accepted(run_lua, name)

    @pytest.mark.parametrize(
        "name",
        [
            ".pub-lease-0123456789abcdef.json",
            STAGING_NAME,
            ".hidden.json",
            ".json",
            "json",
            "",
            "entry.JSON",
            "entry.json.bak",
            "entry.jsonx",
            "entry.tmp",
            "entry",
            ".",
            "..",
        ],
    )
    def test_staging_hidden_and_other_files_are_not_entries(
        self, run_lua: RunLua, name: str
    ) -> None:
        assert not self._accepted(run_lua, name)

    @pytest.mark.parametrize("name", [5, True, 0.5])
    def test_anything_that_is_not_a_name_is_not_an_entry(
        self, run_lua: RunLua, name: JsonValue
    ) -> None:
        assert not self._accepted(run_lua, name)

    def test_nothing_at_all_is_not_an_entry(self, run_lua: RunLua) -> None:
        script = _lua("print(encode(inbox.is_entry_name(nil)))")

        assert run_lua(script) is False

    def test_a_writers_staging_file_is_not_an_entry_but_its_final_name_is(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"
        edge_inbox.post(
            directory,
            source="otelbox-edge-watch",
            key="queue_fill",
            severity="warning",
            title="t",
            body="b",
            log=None,
            now=1,
        )
        (directory / STAGING_NAME).write_text("{", encoding="utf-8")
        names = sorted(path.name for path in directory.iterdir())
        script = _lua(
            "local accepted = {}\n"
            "for _, name in ipairs(DATA.names) do\n"
            "  if inbox.is_entry_name(name) then accepted[#accepted + 1] = name end\n"
            "end\n"
            "print(encode(accepted))"
        )

        accepted = _strings(run_lua(script, {"names": names}))

        assert len(names) == 2
        assert accepted == [name for name in names if name != STAGING_NAME]
        assert len(accepted) == 1


class TestParse:
    def test_a_valid_entry_is_returned_field_by_field_with_its_file(self, run_lua: RunLua) -> None:
        entry = _parse(run_lua, VALID, "pub-lease-aaaaaaaaaaaaaaaa.json")

        assert entry == {
            "file": "pub-lease-aaaaaaaaaaaaaaaa.json",
            "source": "pub-lease",
            "key": "restored",
            "severity": "info",
            "title": "Pub mode ended: WARP restored",
            "body": "lease expired; previous WARP state restored",
            "log": "/Users/me/Library/Logs/pub-lease.log",
            "first_seen": 1_000_000,
            "last_seen": 1_000_900,
            "count": 3,
        }

    @pytest.mark.parametrize("severity", ["info", "warning", "critical"])
    def test_each_severity_is_accepted(self, run_lua: RunLua, severity: str) -> None:
        assert _parse(run_lua, _doc(severity=severity))["severity"] == severity

    @pytest.mark.parametrize(
        "document",
        [
            pytest.param(_without("log"), id="no-log"),
            pytest.param(_doc(log=""), id="empty-log"),
            pytest.param(_doc(log=7), id="log-number"),
            pytest.param(_doc(log=["/a"]), id="log-list"),
            pytest.param(_doc(log=False), id="log-boolean"),
        ],
    )
    def test_an_entry_without_a_usable_log_has_none(self, run_lua: RunLua, document: Doc) -> None:
        entry = _parse(run_lua, document)

        assert entry["title"] == VALID["title"]
        assert "log" not in entry

    def test_an_empty_key_and_an_empty_body_are_still_entries(self, run_lua: RunLua) -> None:
        entry = _parse(run_lua, _doc(key="", body=""))

        assert entry["title"] == VALID["title"]
        assert (entry["key"], entry["body"]) == ("", "")

    def test_fields_the_format_does_not_name_are_ignored(self, run_lua: RunLua) -> None:
        entry = _parse(run_lua, _doc(extra="x", nested={"a": 1}))

        assert entry["title"] == VALID["title"]
        assert "extra" not in entry

    def test_whole_numbers_decoded_as_floats_are_accepted(self, run_lua: RunLua) -> None:
        entry = _parse(run_lua, _doc(first_seen=1_000_000.0, last_seen=1_000_900.0, count=3.0))

        assert entry["title"] == VALID["title"]
        assert (entry["first_seen"], entry["last_seen"], entry["count"]) == (
            1_000_000,
            1_000_900,
            3,
        )

    def test_a_count_of_one_and_a_time_of_zero_are_the_smallest_valid_values(
        self, run_lua: RunLua
    ) -> None:
        entry = _parse(run_lua, _doc(count=1, first_seen=0, last_seen=0))

        assert entry["title"] == VALID["title"]

    def test_the_largest_whole_number_a_double_holds_exactly_is_accepted(
        self, run_lua: RunLua
    ) -> None:
        entry = _parse(run_lua, _doc(count=2**53 - 1))

        assert entry["title"] == VALID["title"]

    def test_text_is_kept_byte_for_byte(self, run_lua: RunLua) -> None:
        title = 'caf\u00e9 \u2713 \u65e5\u672c "quoted" \\ back'
        body = "line one\nline two\ttab"

        entry = _parse(run_lua, _doc(title=title, body=body))

        assert (entry["title"], entry["body"]) == (title, body)

    @pytest.mark.parametrize(
        "document",
        [
            pytest.param(_doc(version=2), id="version-2"),
            pytest.param(_doc(version=0), id="version-0"),
            pytest.param(_doc(version="1"), id="version-string"),
            pytest.param(_doc(version=1.5), id="version-fraction"),
            pytest.param(_without("version"), id="no-version"),
            pytest.param(_doc(source=""), id="empty-source"),
            pytest.param(_doc(source=5), id="source-number"),
            pytest.param(_without("source"), id="no-source"),
            pytest.param(_doc(key=5), id="key-number"),
            pytest.param(_without("key"), id="no-key"),
            pytest.param(_doc(severity="fatal"), id="unknown-severity"),
            pytest.param(_doc(severity="CRITICAL"), id="severity-wrong-case"),
            pytest.param(_doc(severity=3), id="severity-number"),
            pytest.param(_without("severity"), id="no-severity"),
            pytest.param(_doc(title=""), id="empty-title"),
            pytest.param(_doc(title=5), id="title-number"),
            pytest.param(_without("title"), id="no-title"),
            pytest.param(_doc(body=5), id="body-number"),
            pytest.param(_without("body"), id="no-body"),
            pytest.param(_doc(first_seen=-1), id="first-seen-negative"),
            pytest.param(_doc(first_seen=1.5), id="first-seen-fraction"),
            pytest.param(_doc(first_seen="1000000"), id="first-seen-string"),
            pytest.param(_without("first_seen"), id="no-first-seen"),
            pytest.param(_doc(last_seen=-1), id="last-seen-negative"),
            pytest.param(_doc(last_seen=1.5), id="last-seen-fraction"),
            pytest.param(_doc(last_seen=True), id="last-seen-boolean"),
            pytest.param(_without("last_seen"), id="no-last-seen"),
            pytest.param(_doc(count=0), id="count-zero"),
            pytest.param(_doc(count=-2), id="count-negative"),
            pytest.param(_doc(count=1.5), id="count-fraction"),
            pytest.param(_doc(count="3"), id="count-string"),
            pytest.param(_doc(count=2**53), id="count-beyond-double-precision"),
            pytest.param(_without("count"), id="no-count"),
            pytest.param({}, id="empty-object"),
            pytest.param([], id="empty-array"),
            pytest.param([VALID], id="array-of-an-entry"),
            pytest.param("pub-lease", id="string"),
            pytest.param(7, id="number"),
            pytest.param(True, id="boolean"),
        ],
    )
    def test_anything_that_is_not_an_entry_is_listed_as_an_unreadable_one(
        self, run_lua: RunLua, document: JsonValue
    ) -> None:
        file = "pub-lease-0123456789abcdef.json"

        entry = _parse(run_lua, document, file, mtime=1_234_567)

        assert entry["file"] == file
        assert entry["source"] == "inbox"
        assert entry["key"] == file
        assert entry["severity"] == "warning"
        assert entry["title"] == "Unreadable inbox entry"
        assert isinstance(entry["body"], str)
        assert file in entry["body"]
        assert "Inbox" in entry["body"]
        assert (entry["first_seen"], entry["last_seen"], entry["count"]) == (
            1_234_567,
            1_234_567,
            1,
        )
        assert "log" not in entry

    def test_a_file_that_is_not_json_at_all_is_unreadable_too(self, run_lua: RunLua) -> None:
        script = _lua('print(encode(inbox.parse(nil, "broken.json", 42)))')

        entry = _as_dict(run_lua(script))

        assert entry["title"] == "Unreadable inbox entry"
        assert (entry["file"], entry["last_seen"]) == ("broken.json", 42)

    @pytest.mark.parametrize("mtime", [None, -5, 1.5, "yesterday", True])
    def test_an_unusable_modification_time_is_shown_as_zero(
        self, run_lua: RunLua, mtime: JsonValue
    ) -> None:
        entry = _parse(run_lua, "garbage", "x.json", mtime=mtime)

        assert (entry["first_seen"], entry["last_seen"]) == (0, 0)


def _entry(
    file: str,
    *,
    severity: str = "info",
    last_seen: int = 100,
    count: int = 1,
    log: str | None = None,
) -> Doc:
    entry: Doc = {
        "file": file,
        "source": "pub-lease",
        "key": file,
        "severity": severity,
        "title": f"title of {file}",
        "body": f"body of {file}",
        "first_seen": 50,
        "last_seen": last_seen,
        "count": count,
    }
    if log is not None:
        entry["log"] = log
    return entry


class TestSorted:
    @staticmethod
    def _files(run_lua: RunLua, entries: list[Doc]) -> list[str]:
        script = _lua(
            "local out = {}\n"
            "for _, e in ipairs(inbox.sorted(DATA.entries)) do out[#out + 1] = e.file end\n"
            "print(encode(out))"
        )
        return _strings(run_lua(script, {"entries": entries}))

    def test_the_newest_entry_comes_first(self, run_lua: RunLua) -> None:
        entries = [
            _entry("a.json", last_seen=100),
            _entry("b.json", last_seen=300),
            _entry("c.json", last_seen=200),
        ]

        assert self._files(run_lua, entries) == ["b.json", "c.json", "a.json"]

    def test_entries_seen_in_the_same_second_keep_the_order_of_their_file_names(
        self, run_lua: RunLua
    ) -> None:
        entries = [
            _entry("c.json", last_seen=100),
            _entry("a.json", last_seen=100),
            _entry("b.json", last_seen=100),
            _entry("z.json", last_seen=200),
        ]

        assert self._files(run_lua, entries) == ["z.json", "a.json", "b.json", "c.json"]

    def test_the_order_does_not_depend_on_the_order_given(self, run_lua: RunLua) -> None:
        seen = {"a": 5, "b": 5, "c": 9, "d": 1}
        entries = [_entry(f"{name}.json", last_seen=value) for name, value in seen.items()]

        forward = self._files(run_lua, entries)
        backward = self._files(run_lua, list(reversed(entries)))

        assert forward == backward == ["c.json", "a.json", "b.json", "d.json"]

    def test_the_list_given_is_left_as_it_was(self, run_lua: RunLua) -> None:
        script = _lua(
            "local before = {}\n"
            "for _, e in ipairs(DATA.entries) do before[#before + 1] = e.file end\n"
            "inbox.sorted(DATA.entries)\n"
            "local after = {}\n"
            "for _, e in ipairs(DATA.entries) do after[#after + 1] = e.file end\n"
            "print(encode({ before = before, after = after }))"
        )
        entries = [_entry("a.json", last_seen=1), _entry("b.json", last_seen=2)]

        result = _as_dict(run_lua(script, {"entries": entries}))

        assert result["before"] == result["after"] == ["a.json", "b.json"]

    def test_nothing_to_sort_gives_an_empty_list(self, run_lua: RunLua) -> None:
        script = _lua("print(encode(inbox.sorted(nil)))")

        assert run_lua(script) == []


class TestSummarise:
    @staticmethod
    def _summary(run_lua: RunLua, severities: list[str]) -> Doc:
        entries = [_entry(f"{n}.json", severity=level) for n, level in enumerate(severities)]
        script = _lua("print(encode(inbox.summarise(DATA.entries)))")
        return _as_dict(run_lua(script, {"entries": entries}))

    def test_an_empty_inbox_has_no_count_and_no_level(self, run_lua: RunLua) -> None:
        script = _lua("print(encode(inbox.summarise({})))")

        assert run_lua(script) == {"count": 0}

    def test_no_list_at_all_is_an_empty_inbox(self, run_lua: RunLua) -> None:
        script = _lua("print(encode(inbox.summarise(nil)))")

        assert run_lua(script) == {"count": 0}

    @pytest.mark.parametrize(
        ("severities", "level"),
        [
            pytest.param(["info"], "info", id="one-info"),
            pytest.param(["info", "info"], "info", id="only-info"),
            pytest.param(["warning"], "warning", id="one-warning"),
            pytest.param(["info", "warning", "info"], "warning", id="warning-over-info"),
            pytest.param(["critical"], "critical", id="one-critical"),
            pytest.param(["critical", "info"], "critical", id="critical-first"),
            pytest.param(["info", "warning", "critical"], "critical", id="critical-last"),
            pytest.param(["warning", "critical", "warning"], "critical", id="critical-between"),
        ],
    )
    def test_the_level_is_the_worst_severity_and_the_count_is_every_entry(
        self, run_lua: RunLua, severities: list[str], level: str
    ) -> None:
        assert self._summary(run_lua, severities) == {"count": len(severities), "level": level}


class TestChoices:
    @staticmethod
    def _rows(run_lua: RunLua, entries: list[Doc]) -> list[Doc]:
        script = _lua("print(encode(inbox.choices(DATA.entries, format_time)))")
        return [_as_dict(row) for row in _as_list(run_lua(script, {"entries": entries}))]

    def test_an_empty_inbox_offers_nothing(self, run_lua: RunLua) -> None:
        assert self._rows(run_lua, []) == []

    def test_there_is_one_row_per_entry_in_the_order_given_then_dismiss_all(
        self, run_lua: RunLua
    ) -> None:
        entries = [_entry("b.json", last_seen=300), _entry("a.json", last_seen=200)]

        rows = self._rows(run_lua, entries)

        assert [row.get("file") for row in rows] == ["b.json", "a.json", None]
        assert [row["text"] for row in rows[:2]] == ["title of b.json", "title of a.json"]
        assert rows[2]["text"] == "Dismiss all"
        assert rows[2]["action"] == "dismiss_all"
        assert "file" not in rows[2]

    def test_a_row_shows_the_source_and_the_last_time_it_was_reported(
        self, run_lua: RunLua
    ) -> None:
        (row, _) = self._rows(run_lua, [_entry("a.json", last_seen=1234)])

        assert row["subText"] == "pub-lease \u00b7 T1234"

    def test_a_repeat_shows_how_many_times_it_was_reported(self, run_lua: RunLua) -> None:
        (row, _) = self._rows(run_lua, [_entry("a.json", last_seen=1234, count=7)])

        assert row["subText"] == "pub-lease \u00b7 T1234 \u00b7 7\u00d7"

    def test_a_single_report_shows_no_count(self, run_lua: RunLua) -> None:
        (row, _) = self._rows(run_lua, [_entry("a.json", count=1)])

        assert "\u00d7" not in str(row["subText"])

    def test_dismiss_all_says_how_many_entries_it_deletes(self, run_lua: RunLua) -> None:
        entries = [_entry(f"{n}.json") for n in range(4)]

        rows = self._rows(run_lua, entries)

        assert rows[-1]["subText"] == "Delete all 4 entries"
        assert len(rows) == 5

    def test_dismiss_all_for_a_single_entry_does_not_say_all_one_entries(
        self, run_lua: RunLua
    ) -> None:
        rows = self._rows(run_lua, [_entry("only.json")])

        assert [row["text"] for row in rows] == ["title of only.json", "Dismiss all"]
        assert rows[-1]["subText"] == "Delete the entry"

    def test_dismiss_all_for_two_entries_is_the_plural_form(self, run_lua: RunLua) -> None:
        rows = self._rows(run_lua, [_entry("a.json"), _entry("b.json")])

        assert rows[-1]["subText"] == "Delete all 2 entries"

    def test_every_entry_row_names_its_file_so_the_choice_acts_on_that_entry(
        self, run_lua: RunLua
    ) -> None:
        entries = [_entry(f"{n}.json") for n in range(3)]

        rows = self._rows(run_lua, entries)

        assert [row["file"] for row in rows[:-1]] == [f"{n}.json" for n in range(3)]


READER: Final = (
    "local calls = {}\n"
    "local function read(name)\n"
    "  calls[#calls + 1] = name\n"
    "  return DATA.files[name]\n"
    "end\n"
)

type Files = dict[str, Doc]


def _file(document: JsonValue = None, mtime: int = 100) -> Doc:
    if document is None:
        return {"mtime": mtime}
    return {"document": document, "mtime": mtime}


class TestEntry:
    @staticmethod
    def _entry_of(run_lua: RunLua, name: str, files: Files) -> JsonValue:
        script = _lua(READER + "print(encode(inbox.entry(DATA.name, read)))")
        return run_lua(script, {"name": name, "files": files})

    def test_a_file_that_is_there_is_the_entry_it_holds_named_by_the_file(
        self, run_lua: RunLua
    ) -> None:
        files = {"a.json": _file(_doc(title="again", count=2), mtime=5)}

        entry = _as_dict(self._entry_of(run_lua, "a.json", files))

        assert entry["file"] == "a.json"
        assert (entry["title"], entry["count"]) == ("again", 2)

    def test_a_file_that_is_gone_is_no_entry(self, run_lua: RunLua) -> None:
        files = {"other.json": _file(VALID)}

        assert self._entry_of(run_lua, "gone.json", files) is None

    def test_a_file_that_is_not_json_is_an_unreadable_entry_seen_when_it_was_modified(
        self, run_lua: RunLua
    ) -> None:
        entry = _as_dict(self._entry_of(run_lua, "bad.json", {"bad.json": _file(None, mtime=777)}))

        assert entry["title"] == "Unreadable inbox entry"
        assert (entry["file"], entry["last_seen"], entry["count"]) == ("bad.json", 777, 1)


class TestReadEntries:
    @staticmethod
    def _read(run_lua: RunLua, names: list[str] | None, files: Files) -> Doc:
        script = _lua(
            READER
            + "local out = {}\n"
            + "for _, e in ipairs(inbox.read_entries(DATA.names, read)) do\n"
            + "  out[#out + 1] = { file = e.file, title = e.title, last_seen = e.last_seen }\n"
            + "end\n"
            + "print(encode({ entries = out, calls = calls }))"
        )
        return _as_dict(run_lua(script, {"names": names, "files": files}))

    def test_only_the_entry_files_that_are_still_there_are_read_newest_first(
        self, run_lua: RunLua
    ) -> None:
        names = ["a.json", ".x.tmp", "notes.txt", "gone.json", "b.json"]
        files = {
            "a.json": _file(_doc(last_seen=100)),
            ".x.tmp": _file(_doc(last_seen=900)),
            "notes.txt": _file(_doc(last_seen=900)),
            "b.json": _file(_doc(last_seen=300)),
        }

        result = self._read(run_lua, names, files)

        entries = _as_list(result["entries"])
        assert [_as_dict(entry)["file"] for entry in entries] == ["b.json", "a.json"]
        assert set(_strings(result["calls"])) == {"a.json", "gone.json", "b.json"}

    def test_a_file_that_is_not_json_is_listed_as_unreadable_seen_when_it_was_modified(
        self, run_lua: RunLua
    ) -> None:
        files = {"good.json": _file(_doc(last_seen=100)), "bad.json": _file(None, mtime=4321)}

        result = self._read(run_lua, ["good.json", "bad.json"], files)

        entries = [_as_dict(entry) for entry in _as_list(result["entries"])]
        assert [entry["file"] for entry in entries] == ["bad.json", "good.json"]
        assert entries[0]["title"] == "Unreadable inbox entry"
        assert entries[0]["last_seen"] == 4321

    @pytest.mark.parametrize("names", [None, []], ids=["no-listing", "empty-directory"])
    def test_a_directory_without_names_has_no_entries(
        self, run_lua: RunLua, names: list[str] | None
    ) -> None:
        result = self._read(run_lua, names, {})

        assert result["entries"] == []
        assert result["calls"] == []

    def test_a_directory_of_only_other_files_has_no_entries(self, run_lua: RunLua) -> None:
        result = self._read(run_lua, [".a.json", "notes.txt", ".tmp"], {})

        assert result["entries"] == []
        assert result["calls"] == []


class TestSameReport:
    @staticmethod
    def _same(run_lua: RunLua, shown: Doc, reread: Doc | None) -> JsonValue:
        script = _lua("print(encode(inbox.same_report(DATA.shown, DATA.reread)))")
        return run_lua(script, {"shown": shown, "reread": reread})

    def test_the_file_with_the_last_seen_and_count_shown_is_the_same_report(
        self, run_lua: RunLua
    ) -> None:
        shown = _entry("a.json", last_seen=100, count=2)

        assert self._same(run_lua, shown, dict(shown)) is True

    @pytest.mark.parametrize(
        ("last_seen", "count"),
        [(160, 2), (100, 3), (160, 3), (40, 2)],
        ids=["later", "repeat", "later-repeat", "earlier"],
    )
    def test_a_report_that_moved_last_seen_or_count_is_another_one(
        self, run_lua: RunLua, last_seen: int, count: int
    ) -> None:
        shown = _entry("a.json", last_seen=100, count=2)

        reread = _entry("a.json", last_seen=last_seen, count=count)

        assert self._same(run_lua, shown, reread) is False

    def test_a_file_that_is_gone_is_not_the_same_report(self, run_lua: RunLua) -> None:
        assert self._same(run_lua, _entry("a.json"), None) is False


class TestUnchanged:
    @staticmethod
    def _unchanged(run_lua: RunLua, shown: list[Doc], files: Files) -> Doc:
        script = _lua(
            READER
            + "local list = inbox.unchanged(DATA.shown, read)\n"
            + "local out = {}\n"
            + "for _, e in ipairs(list) do out[#out + 1] = e end\n"
            + "print(encode({ kept = out, calls = calls }))"
        )
        return _as_dict(run_lua(script, {"shown": shown, "files": files}))

    def _files_kept(self, run_lua: RunLua, shown: list[Doc], files: Files) -> list[str]:
        kept = _as_list(self._unchanged(run_lua, shown, files)["kept"])
        return [str(_as_dict(entry)["file"]) for entry in kept]

    def test_a_file_that_still_holds_the_report_shown_may_be_deleted(self, run_lua: RunLua) -> None:
        shown = _entry("a.json", last_seen=1_000, count=1)
        files = {"a.json": _file(_doc(last_seen=1_000, count=1))}

        result = self._unchanged(run_lua, [shown], files)

        assert result["kept"] == [shown]

    @pytest.mark.parametrize(
        "replacement",
        [
            pytest.param(_doc(last_seen=1_060, count=2), id="replaced-and-counted"),
            pytest.param(_doc(last_seen=1_000, count=2), id="only-the-count-changed"),
            pytest.param(_doc(last_seen=1_060, count=1), id="only-the-time-changed"),
            pytest.param(
                _doc(severity="critical", last_seen=1_060, count=2),
                id="warning-turned-critical",
            ),
        ],
    )
    def test_a_file_its_writer_replaced_since_it_was_shown_stays(
        self, run_lua: RunLua, replacement: Doc
    ) -> None:
        shown = _entry("a.json", severity="warning", last_seen=1_000, count=1)
        files = {"a.json": _file(replacement)}

        assert self._files_kept(run_lua, [shown], files) == []

    def test_a_file_that_is_gone_is_not_returned(self, run_lua: RunLua) -> None:
        shown = [_entry("a.json", last_seen=1_000), _entry("gone.json", last_seen=1_000)]
        files = {"a.json": _file(_doc(last_seen=1_000, count=1))}

        assert self._files_kept(run_lua, shown, files) == ["a.json"]

    def test_an_unreadable_entry_is_returned_while_its_modification_time_is_the_one_shown(
        self, run_lua: RunLua
    ) -> None:
        script = _lua(
            READER
            + "local shown = { inbox.parse(nil, 'bad.json', 500) }\n"
            + "print(encode({ same = #inbox.unchanged(shown, read), calls = calls }))"
        )

        result = _as_dict(run_lua(script, {"files": {"bad.json": _file(None, mtime=500)}}))

        assert result == {"same": 1, "calls": ["bad.json"]}

    def test_an_unreadable_entry_rewritten_since_is_not_returned(self, run_lua: RunLua) -> None:
        script = _lua(
            READER + "local shown = { inbox.parse(nil, 'bad.json', 500) }\n"
            "print(encode(#inbox.unchanged(shown, read)))"
        )

        assert run_lua(script, {"files": {"bad.json": _file(None, mtime=501)}}) == 0

    def test_an_unreadable_entry_that_became_a_valid_one_is_not_returned(
        self, run_lua: RunLua
    ) -> None:
        script = _lua(
            READER + "local shown = { inbox.parse(nil, 'bad.json', 500) }\n"
            "print(encode(#inbox.unchanged(shown, read)))"
        )
        files = {"bad.json": _file(_doc(last_seen=800, count=1), mtime=800)}

        assert run_lua(script, {"files": files}) == 0

    def test_dismiss_all_deletes_what_the_list_showed_and_leaves_the_rest(
        self, run_lua: RunLua
    ) -> None:
        shown = [_entry("a.json", last_seen=1_000), _entry("b.json", last_seen=1_000)]
        files = {
            "a.json": _file(_doc(last_seen=1_000, count=1)),
            "b.json": _file(_doc(last_seen=1_500, count=2)),
            "c.json": _file(_doc(last_seen=1_600, count=1)),
        }

        result = self._unchanged(run_lua, shown, files)

        assert [_as_dict(entry)["file"] for entry in _as_list(result["kept"])] == ["a.json"]
        assert "c.json" not in _as_list(result["calls"])

    def test_the_order_of_the_list_shown_is_kept(self, run_lua: RunLua) -> None:
        shown = [_entry(name, last_seen=1_000) for name in ("c.json", "a.json", "b.json")]
        files = {name: _file(_doc(last_seen=1_000, count=1)) for name in ("a.json", "b.json")}
        files["c.json"] = _file(_doc(last_seen=1_000, count=1))

        assert self._files_kept(run_lua, shown, files) == ["c.json", "a.json", "b.json"]

    @pytest.mark.parametrize("shown", [None, []], ids=["no-list", "empty-list"])
    def test_nothing_shown_deletes_nothing(self, run_lua: RunLua, shown: list[Doc] | None) -> None:
        script = _lua(READER + "print(encode(inbox.unchanged(DATA.shown, read)))")

        assert run_lua(script, {"shown": shown, "files": {}}) == []


class TestChosen:
    SHOWN: Final = (_entry("a.json", last_seen=300), _entry("b.json", last_seen=200))

    @staticmethod
    def _chosen(run_lua: RunLua, shown: list[Doc] | None, choice: Doc | None) -> JsonValue:
        script = _lua("print(encode(inbox.chosen(DATA.shown, DATA.choice)))")
        return run_lua(script, {"shown": shown, "choice": choice})

    def test_a_closed_list_chooses_nothing(self, run_lua: RunLua) -> None:
        assert self._chosen(run_lua, list(self.SHOWN), None) is None

    def test_the_dismiss_all_row_stands_for_dismissing_all(self, run_lua: RunLua) -> None:
        script = _lua(
            "local rows = inbox.choices(DATA.shown, format_time)\n"
            "print(encode({ chosen = inbox.chosen(DATA.shown, rows[#rows]),"
            " constant = inbox.DISMISS_ALL }))"
        )

        result = _as_dict(run_lua(script, {"shown": list(self.SHOWN)}))

        assert result == {"chosen": "dismiss_all", "constant": "dismiss_all"}

    def test_the_row_of_an_entry_stands_for_that_shown_entry_itself(self, run_lua: RunLua) -> None:
        script = _lua(
            "local rows = inbox.choices(DATA.shown, format_time)\n"
            "local chosen = inbox.chosen(DATA.shown, rows[2])\n"
            "print(encode({ file = chosen.file, same = chosen == DATA.shown[2] }))"
        )

        result = _as_dict(run_lua(script, {"shown": list(self.SHOWN)}))

        assert result == {"file": "b.json", "same": True}

    @pytest.mark.parametrize(
        "choice",
        [
            pytest.param({"file": "new.json"}, id="arrived-since"),
            pytest.param({"file": ""}, id="empty-file"),
            pytest.param({"text": "Dismiss all"}, id="no-action-no-file"),
            pytest.param({"action": "other"}, id="unknown-action"),
            pytest.param({}, id="empty-row"),
        ],
    )
    def test_a_row_that_matches_no_shown_entry_chooses_nothing(
        self, run_lua: RunLua, choice: Doc
    ) -> None:
        assert self._chosen(run_lua, list(self.SHOWN), choice) is None

    @pytest.mark.parametrize("shown", [None, []], ids=["no-list", "empty-list"])
    def test_nothing_shown_matches_no_row(self, run_lua: RunLua, shown: list[Doc] | None) -> None:
        assert self._chosen(run_lua, shown, {"file": "a.json"}) is None


LITERAL: Final = r'"((?:[^"\\]|\\.)*)"'
ALERT_SCRIPT: Final = re.compile(
    r"return button returned of \(display alert "
    + LITERAL
    + " message "
    + LITERAL
    + r" as (\w+) buttons \{(.*?)\} default button "
    + LITERAL
    + " cancel button "
    + LITERAL
    + r"\)",
    re.DOTALL,
)


def _unescape(literal: str) -> str:
    return re.sub(r"\\(.)", r"\1", literal, flags=re.DOTALL)


@pytest.fixture
def labels(run_lua: RunLua) -> dict[str, str]:
    script = _lua(
        "print(encode({ dismiss = inbox.DISMISS, open_log = inbox.OPEN_LOG, close = inbox.CLOSE }))"
    )
    return {name: str(label) for name, label in _as_dict(run_lua(script)).items()}


class TestDetailScript:
    @staticmethod
    def _script(run_lua: RunLua, entry: Doc) -> str:
        script = _lua("print(encode(inbox.detail_script(DATA.entry, format_time)))")
        result = run_lua(script, {"entry": entry})
        assert isinstance(result, str)
        return result

    @staticmethod
    def _parts(script: str) -> dict[str, str | list[str]]:
        match = ALERT_SCRIPT.fullmatch(script)
        assert match is not None, script
        title, message, kind, buttons, default, cancel = match.groups()
        return {
            "title": _unescape(title),
            "message": _unescape(message),
            "type": kind,
            "buttons": [_unescape(button) for button in re.findall(LITERAL, buttons)],
            "default": _unescape(default),
            "cancel": _unescape(cancel),
        }

    def test_the_alert_shows_the_title_and_the_whole_report_with_when_and_how_often(
        self, run_lua: RunLua
    ) -> None:
        entry = _entry("a.json", last_seen=900, count=3, log="/logs/job.log")
        entry["first_seen"] = 100

        parts = self._parts(self._script(run_lua, entry))

        assert parts["title"] == "title of a.json"
        assert parts["message"] == (
            "body of a.json\n\npub-lease \u00b7 first T100 \u00b7 last T900 \u00b7 3\u00d7"
            "\nLog: /logs/job.log"
        )

    def test_a_single_report_has_no_count_and_no_log_line_without_a_log(
        self, run_lua: RunLua
    ) -> None:
        entry = _entry("a.json", last_seen=900, count=1)

        parts = self._parts(self._script(run_lua, entry))

        assert parts["message"] == "body of a.json\n\npub-lease \u00b7 first T50 \u00b7 last T900"

    def test_the_buttons_are_dismiss_open_log_and_close_when_the_entry_names_a_log(
        self, run_lua: RunLua, labels: dict[str, str]
    ) -> None:
        parts = self._parts(self._script(run_lua, _entry("a.json", log="/logs/job.log")))

        assert parts["buttons"] == [labels["dismiss"], labels["open_log"], labels["close"]]
        assert len(set(labels.values())) == 3

    def test_there_is_no_open_log_button_without_a_log(
        self, run_lua: RunLua, labels: dict[str, str]
    ) -> None:
        parts = self._parts(self._script(run_lua, _entry("a.json")))

        assert parts["buttons"] == [labels["dismiss"], labels["close"]]

    def test_close_is_both_the_default_and_the_cancel_button(
        self, run_lua: RunLua, labels: dict[str, str]
    ) -> None:
        parts = self._parts(self._script(run_lua, _entry("a.json")))

        assert parts["default"] == parts["cancel"] == labels["close"]

    @pytest.mark.parametrize(
        ("severity", "kind"),
        [("info", "informational"), ("warning", "warning"), ("critical", "critical")],
    )
    def test_the_severity_picks_the_alert_type(
        self, run_lua: RunLua, severity: str, kind: str
    ) -> None:
        parts = self._parts(self._script(run_lua, _entry("a.json", severity=severity)))

        assert parts["type"] == kind

    @pytest.mark.parametrize(
        "text",
        [
            pytest.param('done" & (do shell script "touch /tmp/pwned") & "', id="closing-quote"),
            pytest.param("ends with a backslash \\", id="trailing-backslash"),
            pytest.param('\\" then a quote', id="backslash-quote"),
            pytest.param("two\nlines\tand a tab", id="line-break"),
            pytest.param('a \\\\ double and "" pair', id="doubled"),
            pytest.param("caf\u00e9 \u2713 \u65e5\u672c", id="non-ascii"),
            pytest.param("$(id) `tick` 'single'", id="shell-characters"),
        ],
    )
    def test_text_reaches_the_script_only_as_string_literals_with_its_exact_value(
        self, run_lua: RunLua, text: str
    ) -> None:
        entry = _entry("a.json", log=f"/logs/{text}")
        entry["title"] = text
        entry["body"] = text

        parts = self._parts(self._script(run_lua, entry))

        assert parts["title"] == text
        assert isinstance(parts["message"], str)
        assert parts["message"].startswith(f"{text}\n\npub-lease")
        assert parts["message"].endswith(f"Log: /logs/{text}")

    def test_a_nul_byte_is_dropped_because_it_would_end_the_script_text(
        self, run_lua: RunLua
    ) -> None:
        entry = _entry("a.json")
        entry["title"] = "before\u0000after"
        entry["body"] = "x\u0000y"

        script = self._script(run_lua, entry)
        parts = self._parts(script)

        assert "\u0000" not in script
        assert parts["title"] == "beforeafter"
        assert str(parts["message"]).startswith("xy\n")


class TestEmptyMessage:
    def test_a_click_on_an_empty_inbox_has_something_to_say(self, run_lua: RunLua) -> None:
        message = run_lua(_lua("print(encode(inbox.EMPTY))"))

        assert isinstance(message, str)
        assert message.strip() != ""


class TestInboxArgs:
    @staticmethod
    def _args(run_lua: RunLua, summary: Doc | None) -> list[str]:
        script = (
            f"local r = dofile({json.dumps(RENDER)})\nprint(encode(r.inbox_args(DATA.summary)))"
        )
        return _strings(run_lua(script, {"summary": summary}))

    def _item(self, run_lua: RunLua, summary: Doc | None) -> dict[str, str]:
        return _settings(self._args(run_lua, summary))["inbox"]

    def test_the_icon_is_the_nerd_font_inbox_glyph(self, run_lua: RunLua) -> None:
        script = f"local r = dofile({json.dumps(RENDER)})\nprint(encode(r.INBOX_ICON))"

        icon = run_lua(script)

        assert isinstance(icon, str)
        assert [hex(ord(char)) for char in icon] == ["0xf01c"]

    @pytest.mark.parametrize("summary", [None, {}, {"count": 0}, {"count": 3, "level": "critical"}])
    def test_only_the_inbox_item_is_set_once(self, run_lua: RunLua, summary: Doc | None) -> None:
        assert list(_settings(self._args(run_lua, summary))) == ["inbox"]

    @pytest.mark.parametrize(
        ("level", "colour"),
        [("info", FG), ("warning", WARN), ("critical", ALERT)],
    )
    def test_the_worst_severity_colours_the_icon_and_the_count(
        self, run_lua: RunLua, level: str, colour: str
    ) -> None:
        item = self._item(run_lua, {"count": 2, "level": level})

        assert item["icon"] == INBOX_ICON
        assert item["icon.color"] == colour
        assert item["label"] == "2"
        assert item["label.color"] == colour
        assert item["label.drawing"] == "on"

    @pytest.mark.parametrize("count", [1, 9, 10, 100, 12345])
    def test_the_label_is_the_whole_number_of_entries(self, run_lua: RunLua, count: int) -> None:
        item = self._item(run_lua, {"count": count, "level": "info"})

        assert item["label"] == str(count)

    @pytest.mark.parametrize("level", [None, "", "bogus", "CRITICAL"])
    def test_a_missing_or_unknown_level_is_drawn_in_the_neutral_colour(
        self, run_lua: RunLua, level: str | None
    ) -> None:
        item = self._item(run_lua, {"count": 4, "level": level})

        assert item["icon.color"] == FG
        assert item["label.color"] == FG
        assert item["label"] == "4"

    @pytest.mark.parametrize(
        "summary",
        [
            pytest.param({"count": 0}, id="count-zero"),
            pytest.param({"count": 0, "level": "critical"}, id="count-zero-stale-level"),
            pytest.param({}, id="no-count"),
            pytest.param(None, id="no-summary"),
        ],
    )
    def test_an_empty_inbox_keeps_the_icon_in_the_neutral_colour_without_a_number(
        self, run_lua: RunLua, summary: Doc | None
    ) -> None:
        item = self._item(run_lua, summary)

        assert item["icon"] == INBOX_ICON
        assert item["icon.color"] == FG
        assert item["label.drawing"] == "off"
        assert "label" not in item

    @pytest.mark.parametrize(
        "summary",
        [
            pytest.param({"count": 0}, id="empty"),
            pytest.param({"count": 5, "level": "critical"}, id="entries"),
            pytest.param(None, id="no-summary"),
        ],
    )
    def test_the_item_is_never_hidden(self, run_lua: RunLua, summary: Doc | None) -> None:
        assert "drawing" not in self._item(run_lua, summary)

    def test_a_summary_of_real_entries_is_what_the_item_shows(self, run_lua: RunLua) -> None:
        script = f"""
local inbox = dofile({json.dumps(INBOX)})
local render = dofile({json.dumps(RENDER)})
local function entry(severity, count, file)
  return inbox.parse({{ version = 1, source = "s", key = file, severity = severity, title = "t",
    body = "b", first_seen = 1, last_seen = 2, count = count }}, file, 0)
end
local entries = {{ entry("warning", 1, "a.json"), entry("critical", 5, "b.json"),
  entry("info", 2, "c.json") }}
print(encode(render.inbox_args(inbox.summarise(entries))))
"""

        item = _settings(_strings(run_lua(script)))["inbox"]

        assert (item["label"], item["label.color"], item["icon.color"]) == ("3", ALERT, ALERT)


def _load(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestWhatTheSendersWrite:
    """The bar must read every entry the Python writers produce."""

    @staticmethod
    def _write_all(directory: Path) -> list[str]:
        openbao = _load("bar_inbox_contract_openbao", REPO_ROOT / "scripts/openbao-backup.py")
        pub_lease = _load(
            "bar_inbox_contract_pub_lease",
            REPO_ROOT / "roles/devbox/files/.local/bin/pub-lease.py",
        )
        openbao.InboxDirectory(
            directory, log=Path("/logs/openbao-backup.log"), clock=lambda: 1_000_100
        ).post(openbao.Report("backup:host-a", "critical", "Backup failed", "Exit code 2."))
        edge_inbox.post(
            directory,
            source="otelbox-edge-watch",
            key="queue_fill",
            severity="warning",
            title="otelbox edge queue is filling",
            body="traces queue is 85% full",
            log=None,
            now=1_000_300,
        )
        writer = pub_lease.InboxWriter(directory, Path("/logs/pub-lease.log"))
        for moment in (1_000_200, 1_000_400):
            writer.post(
                key="restored",
                severity="info",
                title="Pub mode ended: WARP restored",
                body="lease expired",
                now=moment,
            )
        (directory / STAGING_NAME).write_text('{"half": ', encoding="utf-8")
        return sorted(path.name for path in directory.iterdir())

    def test_every_entry_is_read_listed_newest_first_and_summarised(
        self, run_lua: RunLua, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"
        names = self._write_all(directory)
        documents = {
            name: json.loads((directory / name).read_text(encoding="utf-8"))
            for name in names
            if name != STAGING_NAME
        }
        script = _lua(
            "local entries = {}\n"
            "for _, name in ipairs(DATA.names) do\n"
            "  if inbox.is_entry_name(name) then\n"
            "    entries[#entries + 1] = inbox.parse(DATA.documents[name], name, 0)\n"
            "  end\n"
            "end\n"
            "local sorted = inbox.sorted(entries)\n"
            "local out = {}\n"
            "for _, e in ipairs(sorted) do\n"
            "  out[#out + 1] = { source = e.source, key = e.key, title = e.title,\n"
            "    count = e.count, severity = e.severity, log = e.log }\n"
            "end\n"
            "print(encode({ entries = out, summary = inbox.summarise(sorted) }))"
        )

        result = _as_dict(run_lua(script, {"names": names, "documents": documents}))

        assert result["entries"] == [
            {
                "source": "pub-lease",
                "key": "restored",
                "title": "Pub mode ended: WARP restored",
                "count": 2,
                "severity": "info",
                "log": "/logs/pub-lease.log",
            },
            {
                "source": "otelbox-edge-watch",
                "key": "queue_fill",
                "title": "otelbox edge queue is filling",
                "count": 1,
                "severity": "warning",
            },
            {
                "source": "openbao-backup",
                "key": "backup:host-a",
                "title": "Backup failed",
                "count": 1,
                "severity": "critical",
                "log": "/logs/openbao-backup.log",
            },
        ]
        assert result["summary"] == {"count": 3, "level": "critical"}
