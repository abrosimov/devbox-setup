from __future__ import annotations

from typing import TYPE_CHECKING

import next_session as ns
import pytest
import run_fixtures as rf
import state as st

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    rf.install_profile(tmp_path, monkeypatch)


@pytest.fixture
def note(tmp_path: Path) -> Path:
    folder = tmp_path / "work" / "acme-notes" / "Projects" / "Releases" / "Release-1.2" / "SHOP-7"
    folder.mkdir(parents=True)
    path = folder / "SHOP-7.md"
    path.write_text("# SHOP-7\n\n## Context\n\nText.\n", encoding="utf-8")
    return path


def test_render_writes_a_resume_prompt(tmp_path: Path) -> None:
    delivery = rf.build(tmp_path / "EF-9754" / "delivery", "fix-round-one")
    run = st.load_state(delivery)
    st.update_repo(
        run, "orders-api", mr_url="https://gitlab.example.com/acme/orders-api/-/merge_requests/101"
    )
    st.save_state(delivery, run)
    assert ns.main(["render", "EF-9754", "--delivery-dir", str(delivery)]) == 0
    text = (delivery / "next-session.md").read_text(encoding="utf-8")
    assert text.startswith("# Resume the delivery of EF-9754\n")
    assert "`/techne-deliver EF-9754`" in text
    assert "S7" in text
    assert "feedback-round" in text
    assert "Fix round 2 of 3" in text
    assert "G2: reviewer `jdoe`" in text
    assert "merge_requests/101" in text
    assert "`EF-9754_mig_status`" in text


def test_render_lists_blocked_scenarios(tmp_path: Path) -> None:
    delivery = rf.build(tmp_path / "EF-9754" / "delivery", "post-merge-verified")
    ns.main(["render", "EF-9754", "--delivery-dir", str(delivery)])
    text = (delivery / "next-session.md").read_text(encoding="utf-8")
    assert "BLOCKED: `gpu-order`" in text


def test_render_twice_gives_the_same_file(tmp_path: Path) -> None:
    delivery = rf.build(tmp_path / "EF-9754" / "delivery", "drafted")
    ns.main(["render", "EF-9754", "--delivery-dir", str(delivery)])
    first = (delivery / "next-session.md").read_bytes()
    ns.main(["render", "EF-9754", "--delivery-dir", str(delivery)])
    assert (delivery / "next-session.md").read_bytes() == first


def test_a_missing_section_is_appended() -> None:
    text = "# T\n\n## Context\n\nText.\n"
    assert ns.replace_section(text, "Next step", "Ждём ревью.") == (
        "# T\n\n## Context\n\nText.\n\n## Next step\n\nЖдём ревью.\n"
    )


def test_an_existing_section_is_replaced_up_to_the_next_heading() -> None:
    text = "# T\n\n## Next step\n\nOld.\nMore old.\n\n## Links\n\n- a\n"
    assert ns.replace_section(text, "Next step", "New.") == (
        "# T\n\n## Next step\n\nNew.\n\n## Links\n\n- a\n"
    )


def test_a_section_at_the_end_is_replaced() -> None:
    text = "# T\n\n## Next step\n\nOld.\n"
    assert ns.replace_section(text, "Next step", "New.") == "# T\n\n## Next step\n\nNew.\n"


def test_a_deeper_heading_stays_inside_the_section() -> None:
    text = "## Next step\n\nOld.\n\n### Detail\n\nx\n\n## Links\n"
    assert ns.replace_section(text, "Next step", "New.") == "## Next step\n\nNew.\n\n## Links\n"


def test_next_step_updates_the_ticket_note(note: Path) -> None:
    assert ns.main(["next-step", "SHOP-7", "--text", "Ждём ревью Ивана."]) == 0
    assert note.read_text(encoding="utf-8").endswith("## Next step\n\nЖдём ревью Ивана.\n")
    assert ns.main(["next-step", "SHOP-7", "--text", "Публикуем в Jira."]) == 0
    text = note.read_text(encoding="utf-8")
    assert text.count("## Next step") == 1
    assert "Ждём" not in text


def test_next_step_reads_a_file(note: Path, tmp_path: Path) -> None:
    source = tmp_path / "next.md"
    source.write_text("Step from a file.\n", encoding="utf-8")
    assert ns.main(["next-step", "SHOP-7", "--text-file", str(source)]) == 0
    assert note.read_text(encoding="utf-8").endswith("## Next step\n\nStep from a file.\n")


@pytest.mark.usefixtures("note")
def test_next_step_needs_text(capsys) -> None:
    assert ns.main(["next-step", "SHOP-7", "--text", "  "]) == 2
    assert "empty" in capsys.readouterr().err
