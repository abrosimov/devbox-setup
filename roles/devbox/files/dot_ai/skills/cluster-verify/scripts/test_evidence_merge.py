from __future__ import annotations

import io
import json
from typing import TYPE_CHECKING

import evidence_merge as em
import pytest
import yaml
from fake_kube import install_profile

if TYPE_CHECKING:
    from pathlib import Path

SHA = "89abcdef0123456789abcdef0123456789abcdef"
ENVIRONMENT = {
    "id": "dev",
    "target": "dev",
    "host": "dev.example.com",
    "phase": "post-merge",
    "date": "2026-12-02",
    "deployed": [{"repo": "orders-api", "sha": SHA, "ref": "dev-512"}],
}


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install_profile(tmp_path, monkeypatch)


def _scenario(sid: str, status: str = "PASS", **extra: str) -> dict:
    line = {
        "id": sid,
        "title": f"Title {sid}",
        "criterion": "A criterion.",
        "status": status,
    }
    if status == "BLOCKED":
        line["reason"] = "No GPU was free."
    else:
        line["observed"] = "The call returned HTTP `200`."
    return line | extra


def _fragment(tmp_path: Path, scenarios: list[dict], name: str = "rollout.json") -> Path:
    path = tmp_path / name
    path.write_text(json.dumps({"environment": ENVIRONMENT, "scenarios": scenarios}), "utf-8")
    return path


def _lines(tmp_path: Path, items: list[dict | str], name: str = "tool.jsonl") -> Path:
    path = tmp_path / name
    text = "\n".join(item if isinstance(item, str) else json.dumps(item) for item in items)
    path.write_text(text + "\n", "utf-8")
    return path


def _evidence(path: Path) -> dict:
    return json.loads(path.read_text("utf-8"))


def test_first_fragment_creates_the_evidence_with_the_ticket_url(tmp_path: Path) -> None:
    evidence = tmp_path / "evidence" / "evidence.json"
    fragment = _fragment(tmp_path, [_scenario("rollout-shop-orders-api")])
    assert em.main(["add", str(evidence), "--fragment", str(fragment), "--ticket", "SHOP-42"]) == 0
    data = _evidence(evidence)
    assert data["ticket"] == {"key": "SHOP-42", "url": "https://acme.atlassian.net/browse/SHOP-42"}
    assert [s["environment"] for s in data["scenarios"]] == ["dev"]


def test_a_new_evidence_needs_the_ticket(tmp_path: Path, capsys) -> None:
    fragment = _fragment(tmp_path, [_scenario("a")])
    assert em.main(["add", str(tmp_path / "e.json"), "--fragment", str(fragment)]) == 2
    assert "--ticket" in capsys.readouterr().err


def test_tool_lines_join_the_named_environment(tmp_path: Path) -> None:
    evidence = tmp_path / "evidence.json"
    em.main(
        [
            "add",
            str(evidence),
            "--fragment",
            str(_fragment(tmp_path, [_scenario("a")])),
            "--ticket",
            "SHOP-42",
        ]
    )
    lines = _lines(tmp_path, [_scenario("b", "WARN"), _scenario("c", "BLOCKED")])
    assert em.main(["add", str(evidence), "--lines", str(lines), "--environment", "dev"]) == 0
    data = _evidence(evidence)
    assert [(s["id"], s["status"], s["environment"]) for s in data["scenarios"]] == [
        ("a", "PASS", "dev"),
        ("b", "WARN", "dev"),
        ("c", "BLOCKED", "dev"),
    ]


def test_a_rerun_replaces_the_scenario_and_the_environment(tmp_path: Path) -> None:
    evidence = tmp_path / "evidence.json"
    em.main(
        [
            "add",
            str(evidence),
            "--fragment",
            str(_fragment(tmp_path, [_scenario("a", "BLOCKED")])),
            "--ticket",
            "SHOP-42",
        ]
    )
    again = _fragment(tmp_path, [_scenario("a")], "again.json")
    assert em.main(["add", str(evidence), "--fragment", str(again)]) == 0
    data = _evidence(evidence)
    assert len(data["environments"]) == 1
    assert [(s["id"], s["status"]) for s in data["scenarios"]] == [("a", "PASS")]


def test_a_line_naming_an_unknown_environment_is_refused(tmp_path: Path, capsys) -> None:
    evidence = tmp_path / "evidence.json"
    em.main(
        [
            "add",
            str(evidence),
            "--fragment",
            str(_fragment(tmp_path, [_scenario("a")])),
            "--ticket",
            "SHOP-42",
        ]
    )
    lines = _lines(tmp_path, [_scenario("b")])
    assert em.main(["add", str(evidence), "--lines", str(lines), "--environment", "local"]) == 2
    assert "local" in capsys.readouterr().err
    assert len(_evidence(evidence)["scenarios"]) == 1


def test_lines_without_an_environment_are_refused(tmp_path: Path, capsys) -> None:
    evidence = tmp_path / "evidence.json"
    em.main(
        [
            "add",
            str(evidence),
            "--fragment",
            str(_fragment(tmp_path, [_scenario("a")])),
            "--ticket",
            "SHOP-42",
        ]
    )
    assert em.main(["add", str(evidence), "--lines", str(_lines(tmp_path, [_scenario("b")]))]) == 2
    assert "--environment" in capsys.readouterr().err


def test_a_broken_line_is_named(tmp_path: Path, capsys) -> None:
    evidence = tmp_path / "evidence.json"
    em.main(
        [
            "add",
            str(evidence),
            "--fragment",
            str(_fragment(tmp_path, [_scenario("a")])),
            "--ticket",
            "SHOP-42",
        ]
    )
    lines = _lines(tmp_path, [_scenario("b"), "not json", {"id": "c", "status": "PASS"}])
    assert em.main(["add", str(evidence), "--lines", str(lines), "--environment", "dev"]) == 2
    err = capsys.readouterr().err
    assert "line 2" in err
    assert "line 3" in err


def test_a_blocked_line_without_reason_is_refused(tmp_path: Path, capsys) -> None:
    evidence = tmp_path / "evidence.json"
    em.main(
        [
            "add",
            str(evidence),
            "--fragment",
            str(_fragment(tmp_path, [_scenario("a")])),
            "--ticket",
            "SHOP-42",
        ]
    )
    line = {"id": "g", "title": "GPU", "criterion": "c", "status": "BLOCKED"}
    assert (
        em.main(
            ["add", str(evidence), "--lines", str(_lines(tmp_path, [line])), "--environment", "dev"]
        )
        == 2
    )
    assert "reason" in capsys.readouterr().err


def test_blank_lines_and_stdin(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    evidence = tmp_path / "evidence.json"
    em.main(
        [
            "add",
            str(evidence),
            "--fragment",
            str(_fragment(tmp_path, [_scenario("a")])),
            "--ticket",
            "SHOP-42",
        ]
    )
    monkeypatch.setattr("sys.stdin", io.StringIO("\n" + json.dumps(_scenario("b")) + "\n\n"))
    assert em.main(["add", str(evidence), "--lines", "-", "--environment", "dev"]) == 0
    assert len(_evidence(evidence)["scenarios"]) == 2


def test_merged_evidence_renders(tmp_path: Path) -> None:
    evidence = tmp_path / "evidence.json"
    em.main(
        [
            "add",
            str(evidence),
            "--fragment",
            str(_fragment(tmp_path, [_scenario("a")])),
            "--ticket",
            "SHOP-42",
        ]
    )
    loaded = em.render_report.load_evidence(evidence)
    assert (
        "Deployed `orders-api` at `89abcdef` (`dev-512`)" in em.render_report.render_mr(loaded).text
    )


def _delivery_run(tmp_path: Path) -> Path:
    delivery = tmp_path / "SHOP-42" / "delivery"
    (delivery / "evidence").mkdir(parents=True)
    state = {"ticket": "SHOP-42", "profile": "acme", "scenarios": {"old": "PASS"}}
    (delivery / "state.yaml").write_text(json.dumps(state), "utf-8")
    return delivery


def test_results_are_recorded_in_the_run_beside_the_evidence(tmp_path: Path, capsys) -> None:
    delivery = _delivery_run(tmp_path)
    evidence = delivery / "evidence" / "evidence.json"
    fragment = _fragment(tmp_path, [_scenario("a"), _scenario("gpu", "BLOCKED")])
    assert em.main(["add", str(evidence), "--fragment", str(fragment), "--ticket", "SHOP-42"]) == 0
    state = yaml.safe_load((delivery / "state.yaml").read_text("utf-8"))
    assert state["scenarios"] == {"old": "PASS", "a": "PASS", "gpu": "BLOCKED"}
    assert "recorded 2 scenario results" in capsys.readouterr().out


def test_evidence_outside_a_run_records_nothing(tmp_path: Path, capsys) -> None:
    evidence = tmp_path / "evidence" / "evidence.json"
    fragment = _fragment(tmp_path, [_scenario("a")])
    assert em.main(["add", str(evidence), "--fragment", str(fragment), "--ticket", "SHOP-42"]) == 0
    assert "recorded" not in capsys.readouterr().out
    assert not (tmp_path / "state.yaml").exists()


def test_an_unreadable_run_state_fails_after_the_evidence_is_written(
    tmp_path: Path, capsys
) -> None:
    delivery = _delivery_run(tmp_path)
    (delivery / "state.yaml").write_text("stage: S99\n", "utf-8")
    evidence = delivery / "evidence" / "evidence.json"
    fragment = _fragment(tmp_path, [_scenario("a")])
    assert em.main(["add", str(evidence), "--fragment", str(fragment), "--ticket", "SHOP-42"]) == 2
    assert evidence.is_file()
    assert "state.yaml" in capsys.readouterr().err
