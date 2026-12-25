"""The entry format shared with the bar (devbox-setup README, "Inbox")."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from drive_backup import inbox

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None
type Entry = dict[str, JsonValue]

NOW = 1_000_000
LATER = 1_000_900
LATEST = 1_002_000
KEY = "run"


def _post(
    directory: Path,
    now: int,
    *,
    key: str = KEY,
    severity: inbox.Severity = "critical",
    log: Path | None = None,
) -> None:
    inbox.post(
        directory,
        key=key,
        severity=severity,
        title=f"title at {now}",
        body=f"body at {now}",
        log=log,
        now=now,
    )


def _path(directory: Path, key: str = KEY) -> Path:
    digest = hashlib.sha256(f"drive-backup\0{key}".encode()).hexdigest()[:16]
    return directory / f"drive-backup-{digest}.json"


def _read(path: Path) -> Entry:
    return json.loads(path.read_text(encoding="utf-8"))


def _staging(directory: Path) -> list[str]:
    return sorted(path.name for path in directory.iterdir() if path.name.startswith("."))


def test_default_dir_is_the_state_inbox_under_home() -> None:
    assert inbox.default_dir({"HOME": "/Users/me"}) == Path("/Users/me/.local/state/inbox")


def test_default_dir_expands_a_missing_home() -> None:
    assert inbox.default_dir({}) == Path("~").expanduser() / ".local/state/inbox"


def test_the_entry_is_named_by_source_and_digest_of_source_nul_key_and_holds_every_field(
    tmp_path: Path,
) -> None:
    directory = tmp_path / "inbox"

    _post(directory, NOW)

    (path,) = directory.iterdir()
    assert path == _path(directory)
    assert _read(path) == {
        "version": 1,
        "source": "drive-backup",
        "key": KEY,
        "severity": "critical",
        "title": f"title at {NOW}",
        "body": f"body at {NOW}",
        "log": None,
        "first_seen": NOW,
        "last_seen": NOW,
        "count": 1,
    }


def test_the_file_is_private_and_a_new_directory_with_its_parents_is_0700(tmp_path: Path) -> None:
    directory = tmp_path / "state" / "inbox"

    _post(directory, NOW)

    assert directory.stat().st_mode & 0o777 == 0o700
    assert _path(directory).stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("severity", ["info", "warning", "critical"])
def test_each_severity_is_recorded_as_given(tmp_path: Path, severity: inbox.Severity) -> None:
    _post(tmp_path, NOW, severity=severity)

    assert _read(_path(tmp_path))["severity"] == severity


def test_text_that_needs_escaping_survives_a_round_trip(tmp_path: Path) -> None:
    title = 'caf\u00e9 \u2713 \u65e5\u672c "quoted"'
    body = 'line one\nline two\ttab \\ backslash \u0000 nul \u2028 "q"'

    inbox.post(tmp_path, key=KEY, severity="info", title=title, body=body, log=None, now=NOW)

    document = _read(_path(tmp_path))
    assert (document["title"], document["body"]) == (title, body)


def test_the_log_is_recorded_as_its_path_string(tmp_path: Path) -> None:
    log = Path("/Users/me/Library/Logs/drive-backup.log")

    _post(tmp_path, NOW, log=log)

    assert _read(_path(tmp_path))["log"] == "/Users/me/Library/Logs/drive-backup.log"


def test_a_repeat_takes_the_log_of_the_latest_report(tmp_path: Path) -> None:
    _post(tmp_path, NOW, log=Path("/logs/old.log"))
    _post(tmp_path, LATER, log=None)
    _post(tmp_path, LATEST, log=Path("/logs/new.log"))

    document = _read(_path(tmp_path))
    assert document["log"] == "/logs/new.log"
    assert document["count"] == 3


def test_log_path_is_the_launchd_agents_log_when_the_variable_is_set() -> None:
    assert inbox.LOG_ENV == "DRIVE_BACKUP_LOG_FILE"
    assert inbox.log_path({inbox.LOG_ENV: "/Users/me/Library/Logs/drive-backup.log"}) == Path(
        "/Users/me/Library/Logs/drive-backup.log"
    )


@pytest.mark.parametrize("env", [{}, {inbox.LOG_ENV: ""}], ids=["unset", "empty"])
def test_log_path_is_none_for_a_run_from_a_shell(env: dict[str, str]) -> None:
    assert inbox.log_path(env) is None


def test_a_repeat_replaces_the_entry_keeps_first_seen_and_counts(tmp_path: Path) -> None:
    _post(tmp_path, NOW, severity="warning")
    _post(tmp_path, LATER, severity="critical")
    _post(tmp_path, LATEST)

    (path,) = tmp_path.iterdir()
    document = _read(path)
    assert document["title"] == f"title at {LATEST}"
    assert document["body"] == f"body at {LATEST}"
    assert document["severity"] == "critical"
    assert (document["first_seen"], document["last_seen"], document["count"]) == (NOW, LATEST, 3)


def test_a_different_key_is_an_entry_of_its_own(tmp_path: Path) -> None:
    _post(tmp_path, NOW, key="run")
    _post(tmp_path, LATER, key="config")

    assert len(list(tmp_path.iterdir())) == 2
    assert _read(_path(tmp_path, "run"))["count"] == 1
    assert _read(_path(tmp_path, "config"))["first_seen"] == LATER


def test_a_dismissed_entry_starts_again_at_one(tmp_path: Path) -> None:
    _post(tmp_path, NOW)
    _path(tmp_path).unlink()

    _post(tmp_path, LATER)

    document = _read(_path(tmp_path))
    assert (document["first_seen"], document["count"]) == (LATER, 1)


def test_other_files_of_the_directory_are_left_alone(tmp_path: Path) -> None:
    bystander = tmp_path / "pub-lease-0123456789abcdef.json"
    bystander.write_text('{"keep": true}', encoding="utf-8")

    _post(tmp_path, NOW)

    assert bystander.read_text(encoding="utf-8") == '{"keep": true}'


def test_no_staging_file_is_left_behind(tmp_path: Path) -> None:
    _post(tmp_path, NOW)
    _post(tmp_path, LATER)

    assert _staging(tmp_path) == []
    assert len(list(tmp_path.iterdir())) == 1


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


@pytest.mark.parametrize("content", DAMAGED)
def test_a_damaged_previous_entry_restarts_at_one_with_the_time_of_this_report(
    tmp_path: Path, content: bytes
) -> None:
    _path(tmp_path).write_bytes(content)

    _post(tmp_path, LATER)

    document = _read(_path(tmp_path))
    assert (document["first_seen"], document["last_seen"], document["count"]) == (
        LATER,
        LATER,
        1,
    )
    assert _staging(tmp_path) == []


def test_a_valid_previous_entry_with_other_fields_missing_still_counts(tmp_path: Path) -> None:
    _path(tmp_path).write_bytes(_previous())

    _post(tmp_path, LATER)

    document = _read(_path(tmp_path))
    assert (document["first_seen"], document["count"]) == (NOW - 500, 5)


def test_a_previous_entry_that_is_a_directory_is_an_error_and_leaves_no_staging_file(
    tmp_path: Path,
) -> None:
    _path(tmp_path).mkdir()

    with pytest.raises(IsADirectoryError):
        _post(tmp_path, NOW)

    assert _staging(tmp_path) == []


def test_a_directory_without_write_permission_is_an_error_and_leaves_nothing(
    tmp_path: Path,
) -> None:
    directory = tmp_path / "inbox"
    directory.mkdir(mode=0o700)
    directory.chmod(0o500)
    try:
        with pytest.raises(PermissionError):
            _post(directory, NOW)
    finally:
        directory.chmod(0o700)

    assert list(directory.iterdir()) == []


def test_a_file_where_the_directory_should_be_is_an_error(tmp_path: Path) -> None:
    blocker = tmp_path / "inbox"
    blocker.write_text("", encoding="utf-8")

    with pytest.raises(FileExistsError):
        _post(blocker, NOW)

    assert blocker.read_text(encoding="utf-8") == ""


def test_a_failed_post_keeps_the_entry_that_was_there(tmp_path: Path) -> None:
    _post(tmp_path, NOW)
    before = _path(tmp_path).read_text(encoding="utf-8")
    tmp_path.chmod(0o500)
    try:
        with pytest.raises(PermissionError):
            _post(tmp_path, LATER)
    finally:
        tmp_path.chmod(0o700)

    assert _path(tmp_path).read_text(encoding="utf-8") == before
