"""The entry format the senders share with the bar (README.md, section "Inbox").

Each sender carries its own writer because they are deployed separately, so every one of them
has to meet the same contract: the file name, the fields, the modes, the atomic replacement,
the counting of repeats and the way a damaged earlier entry is treated.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from otelbox_edge import inbox as edge_inbox

if TYPE_CHECKING:
    from collections.abc import Callable
    from types import ModuleType

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None
type Entry = dict[str, JsonValue]

REPO_ROOT = Path(__file__).resolve().parents[2]
NOW = 1_000_000
LATER = 1_000_900
LATEST = 1_002_000


def _load(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


openbao = _load("inbox_contract_openbao", REPO_ROOT / "scripts/openbao-backup.py")
pub_lease = _load(
    "inbox_contract_pub_lease", REPO_ROOT / "roles/devbox/files/.local/bin/pub-lease.py"
)


@dataclass(frozen=True)
class Message:
    key: str
    severity: str
    title: str
    body: str


MESSAGE = Message("backup:host-a", "critical", "Backup failed", "Exit code 2. See the log.")
OTHER_KEY = Message("config", "warning", "Config invalid", "Fix the config.")

OPENBAO_LOG = Path("/logs/openbao-backup.log")
PUB_LOG = Path("/logs/pub-lease.log")


def _send_openbao(directory: Path, message: Message, now: int) -> None:
    writer = openbao.InboxDirectory(directory, log=OPENBAO_LOG, clock=lambda: now)
    writer.post(openbao.Report(message.key, message.severity, message.title, message.body))


def _send_edge(directory: Path, message: Message, now: int) -> None:
    edge_inbox.post(
        directory,
        source="otelbox-edge-watch",
        key=message.key,
        severity=message.severity,
        title=message.title,
        body=message.body,
        log=None,
        now=now,
    )


def _send_pub_lease(directory: Path, message: Message, now: int) -> None:
    pub_lease.InboxWriter(directory, PUB_LOG).post(
        key=message.key,
        severity=message.severity,
        title=message.title,
        body=message.body,
        now=now,
    )


@dataclass(frozen=True)
class Writer:
    source: str
    log: str | None
    error: type[Exception]
    send: Callable[[Path, Message, int], None]


WRITERS = [
    pytest.param(
        Writer("openbao-backup", str(OPENBAO_LOG), openbao.InboxError, _send_openbao),
        id="openbao-backup",
    ),
    pytest.param(Writer("otelbox-edge-watch", None, OSError, _send_edge), id="otelbox-edge-watch"),
    pytest.param(Writer("pub-lease", str(PUB_LOG), OSError, _send_pub_lease), id="pub-lease"),
]


@pytest.fixture(params=WRITERS)
def writer(request: pytest.FixtureRequest) -> Writer:
    assert isinstance(request.param, Writer)
    return request.param


def _digest(source: str, key: str) -> str:
    return hashlib.sha256(f"{source}\0{key}".encode()).hexdigest()[:16]


def _entry_path(directory: Path, source: str, key: str) -> Path:
    return directory / f"{source}-{_digest(source, key)}.json"


def _read(path: Path) -> Entry:
    return json.loads(path.read_text(encoding="utf-8"))


def _expected(
    writer: Writer, message: Message, *, first_seen: int, last_seen: int, count: int
) -> Entry:
    return {
        "version": 1,
        "source": writer.source,
        "key": message.key,
        "severity": message.severity,
        "title": message.title,
        "body": message.body,
        "log": writer.log,
        "first_seen": first_seen,
        "last_seen": last_seen,
        "count": count,
    }


def _staging_files(directory: Path) -> list[str]:
    return sorted(path.name for path in directory.iterdir() if path.name.startswith("."))


class TestCreate:
    def test_writes_one_entry_named_by_source_and_digest_of_source_nul_key(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"

        writer.send(directory, MESSAGE, NOW)

        (path,) = directory.iterdir()
        assert path == _entry_path(directory, writer.source, MESSAGE.key)
        assert _read(path) == _expected(writer, MESSAGE, first_seen=NOW, last_seen=NOW, count=1)

    def test_the_file_is_private_and_a_new_directory_is_0700(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"

        writer.send(directory, MESSAGE, NOW)

        assert directory.stat().st_mode & 0o777 == 0o700
        assert _entry_path(directory, writer.source, MESSAGE.key).stat().st_mode & 0o777 == 0o600

    def test_missing_parent_directories_are_created(self, writer: Writer, tmp_path: Path) -> None:
        directory = tmp_path / "state" / "inbox"

        writer.send(directory, MESSAGE, NOW)

        assert directory.stat().st_mode & 0o777 == 0o700
        assert len(list(directory.iterdir())) == 1

    def test_an_existing_directory_and_its_other_files_are_left_alone(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"
        directory.mkdir()
        bystander = directory / "other-0123456789abcdef.json"
        bystander.write_text('{"keep": true}', encoding="utf-8")

        writer.send(directory, MESSAGE, NOW)

        assert bystander.read_text(encoding="utf-8") == '{"keep": true}'
        assert len(list(directory.iterdir())) == 2

    def test_text_that_needs_escaping_survives_a_round_trip(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        awkward = Message(
            "key with spaces/and:colons",
            "info",
            'caf\u00e9 \u2713 \u65e5\u672c "quoted"',
            'line one\nline two\ttab \\ backslash \u0000 nul \u2028 separator "q"',
        )

        writer.send(tmp_path / "inbox", awkward, NOW)

        document = _read(_entry_path(tmp_path / "inbox", writer.source, awkward.key))
        assert (document["key"], document["title"], document["body"]) == (
            awkward.key,
            awkward.title,
            awkward.body,
        )

    def test_no_staging_file_is_left_behind(self, writer: Writer, tmp_path: Path) -> None:
        directory = tmp_path / "inbox"

        writer.send(directory, MESSAGE, NOW)
        writer.send(directory, MESSAGE, LATER)

        assert _staging_files(directory) == []
        assert len(list(directory.iterdir())) == 1


class TestRepeat:
    def test_the_same_key_replaces_the_entry_keeps_first_seen_and_counts(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"
        newer = Message(MESSAGE.key, "warning", "Backup failed again", "Exit code 3.")

        writer.send(directory, MESSAGE, NOW)
        writer.send(directory, newer, LATER)

        (path,) = directory.iterdir()
        assert _read(path) == _expected(writer, newer, first_seen=NOW, last_seen=LATER, count=2)

    def test_every_further_repeat_counts_one_more(self, writer: Writer, tmp_path: Path) -> None:
        directory = tmp_path / "inbox"

        for moment in (NOW, LATER, LATEST):
            writer.send(directory, MESSAGE, moment)

        document = _read(_entry_path(directory, writer.source, MESSAGE.key))
        assert (document["first_seen"], document["last_seen"], document["count"]) == (
            NOW,
            LATEST,
            3,
        )

    def test_a_different_key_is_an_entry_of_its_own(self, writer: Writer, tmp_path: Path) -> None:
        directory = tmp_path / "inbox"

        writer.send(directory, MESSAGE, NOW)
        writer.send(directory, OTHER_KEY, LATER)

        first = _read(_entry_path(directory, writer.source, MESSAGE.key))
        second = _read(_entry_path(directory, writer.source, OTHER_KEY.key))
        assert len(list(directory.iterdir())) == 2
        assert first == _expected(writer, MESSAGE, first_seen=NOW, last_seen=NOW, count=1)
        assert second == _expected(writer, OTHER_KEY, first_seen=LATER, last_seen=LATER, count=1)

    def test_a_dismissed_entry_starts_again_at_one(self, writer: Writer, tmp_path: Path) -> None:
        directory = tmp_path / "inbox"
        writer.send(directory, MESSAGE, NOW)
        _entry_path(directory, writer.source, MESSAGE.key).unlink()

        writer.send(directory, MESSAGE, LATER)

        document = _read(_entry_path(directory, writer.source, MESSAGE.key))
        assert (document["first_seen"], document["count"]) == (LATER, 1)


def _previous(**fields: JsonValue) -> bytes:
    document: Entry = {"first_seen": NOW - 500, "count": 4}
    document.update(fields)
    return json.dumps(document).encode()


DAMAGED = [
    pytest.param(b"", id="empty"),
    pytest.param(b"{", id="truncated"),
    pytest.param(b"not json at all", id="prose"),
    pytest.param(b"\xff\xfe\x00\x01", id="undecodable"),
    pytest.param(b"[" * 200_000, id="nested-too-deep"),
    pytest.param(b"[]", id="array"),
    pytest.param(b"null", id="null"),
    pytest.param(b'"text"', id="string"),
    pytest.param(b"7", id="number"),
    pytest.param(json.dumps({"first_seen": NOW}).encode(), id="no-count"),
    pytest.param(json.dumps({"count": 4}).encode(), id="no-first-seen"),
    pytest.param(_previous(count=0), id="count-zero"),
    pytest.param(_previous(count=-3), id="count-negative"),
    pytest.param(_previous(count=True), id="count-boolean"),
    pytest.param(_previous(count="4"), id="count-string"),
    pytest.param(_previous(count=4.0), id="count-float"),
    pytest.param(_previous(count=None), id="count-null"),
    pytest.param(_previous(first_seen=True), id="first-seen-boolean"),
    pytest.param(_previous(first_seen="1000"), id="first-seen-string"),
    pytest.param(_previous(first_seen=1.5), id="first-seen-float"),
    pytest.param(_previous(first_seen=None), id="first-seen-null"),
]


class TestDamagedPreviousEntry:
    @pytest.mark.parametrize("content", DAMAGED)
    def test_restarts_at_one_with_the_time_of_this_report(
        self, writer: Writer, tmp_path: Path, content: bytes
    ) -> None:
        directory = tmp_path / "inbox"
        directory.mkdir()
        target = _entry_path(directory, writer.source, MESSAGE.key)
        target.write_bytes(content)

        writer.send(directory, MESSAGE, LATER)

        assert _read(target) == _expected(
            writer, MESSAGE, first_seen=LATER, last_seen=LATER, count=1
        )
        assert _staging_files(directory) == []

    def test_a_valid_previous_entry_with_other_fields_missing_still_counts(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"
        directory.mkdir()
        target = _entry_path(directory, writer.source, MESSAGE.key)
        target.write_bytes(_previous())

        writer.send(directory, MESSAGE, LATER)

        document = _read(target)
        assert (document["first_seen"], document["count"]) == (NOW - 500, 5)

    def test_a_previous_entry_that_is_a_directory_is_reported_and_leaves_no_staging_file(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"
        directory.mkdir()
        _entry_path(directory, writer.source, MESSAGE.key).mkdir()

        with pytest.raises(writer.error):
            writer.send(directory, MESSAGE, NOW)

        assert _staging_files(directory) == []


class TestUnwritable:
    def test_a_directory_without_write_permission_is_an_error_and_leaves_nothing(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"
        directory.mkdir(mode=0o700)
        directory.chmod(0o500)
        try:
            with pytest.raises(writer.error):
                writer.send(directory, MESSAGE, NOW)
        finally:
            directory.chmod(0o700)

        assert list(directory.iterdir()) == []

    def test_a_file_where_the_directory_should_be_is_an_error(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        blocker = tmp_path / "inbox"
        blocker.write_text("", encoding="utf-8")

        with pytest.raises(writer.error):
            writer.send(blocker, MESSAGE, NOW)

        assert blocker.read_text(encoding="utf-8") == ""

    def test_a_failed_post_keeps_the_entry_that_was_there(
        self, writer: Writer, tmp_path: Path
    ) -> None:
        directory = tmp_path / "inbox"
        writer.send(directory, MESSAGE, NOW)
        target = _entry_path(directory, writer.source, MESSAGE.key)
        before = target.read_text(encoding="utf-8")
        directory.chmod(0o500)
        try:
            with pytest.raises(writer.error):
                writer.send(directory, MESSAGE, LATER)
        finally:
            directory.chmod(0o700)

        assert target.read_text(encoding="utf-8") == before


class TestOpenbaoErrorCarriesTheReason:
    def test_the_error_names_the_directory_and_chains_the_os_error(self, tmp_path: Path) -> None:
        blocker = tmp_path / "inbox"
        blocker.write_text("", encoding="utf-8")

        with pytest.raises(openbao.InboxError) as raised:
            _send_openbao(blocker, MESSAGE, NOW)

        assert f"cannot write an entry in {blocker}" in str(raised.value)
        assert isinstance(raised.value.__cause__, OSError)


class TestWithoutALog:
    def test_openbao_records_null(self, tmp_path: Path) -> None:
        openbao.InboxDirectory(tmp_path, log=None, clock=lambda: NOW).post(
            openbao.Report(MESSAGE.key, MESSAGE.severity, MESSAGE.title, MESSAGE.body)
        )

        assert _read(_entry_path(tmp_path, "openbao-backup", MESSAGE.key))["log"] is None

    def test_pub_lease_records_null(self, tmp_path: Path) -> None:
        pub_lease.InboxWriter(tmp_path, None).post(
            key=MESSAGE.key,
            severity=MESSAGE.severity,
            title=MESSAGE.title,
            body=MESSAGE.body,
            now=NOW,
        )

        assert _read(_entry_path(tmp_path, "pub-lease", MESSAGE.key))["log"] is None


class TestOpenbaoClock:
    def test_the_entry_carries_the_whole_second_of_the_injected_clock(self, tmp_path: Path) -> None:
        openbao.InboxDirectory(tmp_path, log=None, clock=lambda: NOW + 0.9).post(
            openbao.Report(MESSAGE.key, MESSAGE.severity, MESSAGE.title, MESSAGE.body)
        )

        document = _read(_entry_path(tmp_path, "openbao-backup", MESSAGE.key))
        assert (document["first_seen"], document["last_seen"]) == (NOW, NOW)
