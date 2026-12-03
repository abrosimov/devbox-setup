from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _claude_lib import session_state


@pytest.mark.parametrize("session_id", [None, "", "../escape", "a/b", ".hidden", 42])
def test_unusable_session_ids_yield_no_state(tmp_path: Path, session_id: object) -> None:
    data: dict[str, object] = {"session_id": session_id}
    assert session_state.SessionState.from_hook_input(data, tmp_path) is None


def test_edited_paths_are_resolved_unique_and_in_first_edit_order(tmp_path: Path) -> None:
    state = session_state.SessionState.from_hook_input({"session_id": "abc-123"}, tmp_path)
    assert state is not None
    first = tmp_path / "a.py"
    second = tmp_path / "b.py"
    for path in (first, second, first):
        state.record_edit(path)

    assert state.edited_paths() == (first.resolve(), second.resolve())


def test_paths_with_newlines_round_trip(tmp_path: Path) -> None:
    state = session_state.SessionState(tmp_path / "s")
    odd = tmp_path / "line\nbreak.py"
    state.record_edit(odd)
    assert state.edited_paths() == (odd.resolve(),)


def test_seen_keys_accumulate(tmp_path: Path) -> None:
    state = session_state.SessionState(tmp_path / "s")
    assert state.seen_keys() == frozenset()
    state.mark_seen(["k1"])
    state.mark_seen(["k2", "k1"])
    assert state.seen_keys() == frozenset({"k1", "k2"})


def test_unwritable_state_directory_degrades_to_empty(tmp_path: Path) -> None:
    blocker = tmp_path / "file"
    blocker.write_text("", encoding="utf-8")
    state = session_state.SessionState(blocker / "s")
    state.record_edit(tmp_path / "a.py")
    state.mark_seen(["k"])
    assert state.edited_paths() == ()
    assert state.seen_keys() == frozenset()


def test_new_session_prunes_stale_session_directories(tmp_path: Path) -> None:
    stale = tmp_path / "old-session"
    fresh = tmp_path / "recent-session"
    for directory in (stale, fresh):
        directory.mkdir()
    old = 1_000_000.0
    os.utime(stale, (old, old))

    session_state.SessionState(tmp_path / "new-session").record_edit(tmp_path / "a.py")

    assert not stale.exists()
    assert fresh.exists()


class TestCounters:
    def test_unknown_counter_reads_as_zero(self, tmp_path: Path) -> None:
        state = session_state.SessionState(tmp_path / "s")
        assert state.counter("never-set") == 0

    def test_value_round_trips_and_is_visible_to_a_new_instance(self, tmp_path: Path) -> None:
        directory = tmp_path / "s"
        session_state.SessionState(directory).set_counter("blocks", 2)

        assert session_state.SessionState(directory).counter("blocks") == 2

    def test_set_overwrites_and_leaves_other_counters_alone(self, tmp_path: Path) -> None:
        state = session_state.SessionState(tmp_path / "s")
        state.set_counter("a", 1)
        state.set_counter("b", 5)
        state.set_counter("a", 3)

        assert (state.counter("a"), state.counter("b")) == (3, 5)

    def test_setting_zero_resets_a_counter(self, tmp_path: Path) -> None:
        state = session_state.SessionState(tmp_path / "s")
        state.set_counter("a", 3)
        state.set_counter("a", 0)

        assert state.counter("a") == 0

    def test_counters_live_in_counters_json_in_the_session_directory(self, tmp_path: Path) -> None:
        directory = tmp_path / "s"
        session_state.SessionState(directory).set_counter("a", 4)

        assert json.loads((directory / "counters.json").read_text("utf-8")) == {"a": 4}

    def test_counters_do_not_disturb_the_ledgers(self, tmp_path: Path) -> None:
        state = session_state.SessionState(tmp_path / "s")
        edited = tmp_path / "a.py"
        state.record_edit(edited)
        state.mark_seen(["k"])

        state.set_counter("a", 1)

        assert state.edited_paths() == (edited.resolve(),)
        assert state.seen_keys() == frozenset({"k"})

    @pytest.mark.parametrize(
        "content",
        ["{not json", "", "[1, 2]", "3", "null", '"text"'],
        ids=["corrupt", "empty", "list", "number", "null", "string"],
    )
    def test_unreadable_file_reads_as_zero_and_is_replaced_on_the_next_write(
        self,
        tmp_path: Path,
        content: str,
    ) -> None:
        directory = tmp_path / "s"
        directory.mkdir()
        (directory / "counters.json").write_text(content, encoding="utf-8")
        state = session_state.SessionState(directory)

        assert state.counter("a") == 0

        state.set_counter("a", 1)

        assert state.counter("a") == 1
        assert json.loads((directory / "counters.json").read_text("utf-8")) == {"a": 1}

    def test_non_integer_values_are_ignored_and_dropped_on_the_next_write(
        self,
        tmp_path: Path,
    ) -> None:
        directory = tmp_path / "s"
        directory.mkdir()
        (directory / "counters.json").write_text(
            json.dumps({"text": "7", "fraction": 1.5, "kept": 2}),
            encoding="utf-8",
        )
        state = session_state.SessionState(directory)

        assert (state.counter("text"), state.counter("fraction"), state.counter("kept")) == (
            0,
            0,
            2,
        )

        state.set_counter("other", 1)

        assert json.loads((directory / "counters.json").read_text("utf-8")) == {
            "kept": 2,
            "other": 1,
        }

    def test_unwritable_directory_degrades_to_zero_without_raising(self, tmp_path: Path) -> None:
        blocker = tmp_path / "file"
        blocker.write_text("", encoding="utf-8")
        state = session_state.SessionState(blocker / "s")

        state.set_counter("a", 1)

        assert state.counter("a") == 0

    def test_successive_writes_leave_only_the_counters_file(self, tmp_path: Path) -> None:
        directory = tmp_path / "s"
        state = session_state.SessionState(directory)
        state.set_counter("a", 1)
        state.set_counter("a", 2)

        assert sorted(entry.name for entry in directory.iterdir()) == ["counters.json"]
