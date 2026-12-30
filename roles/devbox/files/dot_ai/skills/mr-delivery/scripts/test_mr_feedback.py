from __future__ import annotations

import json
from typing import TYPE_CHECKING

import mr_feedback as fb
import pytest
from fake_glab import FakeGlab, recorded

if TYPE_CHECKING:
    from pathlib import Path

PROJECT = "api projects/acme%2Fplatform%2Forders-api"


def _reads(discussions: str | None = None) -> dict[str, str]:
    return {
        f"{PROJECT}/merge_requests/12": recorded("mr.json"),
        f"{PROJECT}/merge_requests/12/discussions?per_page=100&page=1": discussions
        or recorded("discussions.json"),
        f"{PROJECT}/pipelines/7001/jobs?per_page=100": recorded("jobs.json"),
        f"{PROJECT}/jobs/81/trace": recorded("trace-81.txt"),
    }


@pytest.fixture
def run(ticket: Path) -> Path:
    assert fb.state.main(["init", "SHOP-42"]) == 0
    assert fb.state.main(["repo", "SHOP-42", "orders-api", "--branch", "b", "--mr-iid", "12"]) == 0
    return ticket / "delivery"


@pytest.mark.usefixtures("run")
def test_collects_unresolved_bot_threads_and_failed_jobs(capsys) -> None:
    glab = FakeGlab(_reads())
    assert fb.main(["SHOP-42", "orders-api"], runner=glab) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["mr_iid"] == 12
    assert report["head_sha"] == "0123456789abcdef0123456789abcdef01234567"
    assert report["pipeline"] == {
        "id": 7001,
        "status": "failed",
        "web_url": "https://gitlab.example.com/acme/platform/orders-api/-/pipelines/7001",
    }
    assert report["threads"] == [
        {
            "discussion_id": "d1aa000000000000000000000000000000000001",
            "note_id": 501,
            "author": "project_42_bot_0123abcd",
            "path": "app/auth.py",
            "line": 17,
            "body": "🟠 **major** · correctness (confidence: 88%): `refuse()` returns 200 when the "
            "token is empty.",
            "url": "https://gitlab.example.com/acme/platform/orders-api/-/merge_requests/12"
            "#note_501",
        },
    ]
    assert report["bot_review"].startswith("## 🤖 AI Code Review")
    assert [job["name"] for job in report["failed_jobs"]] == ["unit_tests"]
    assert "assert 200 == 401" in report["failed_jobs"][0]["log_tail"]
    assert report["human_threads_open"] == 1
    assert glab.writes() == []


def test_updates_head_and_pipeline_in_the_run_state(run: Path) -> None:
    fb.main(["SHOP-42", "orders-api"], runner=FakeGlab(_reads()))
    repo = fb.state.load_state(run).repos["orders-api"]
    assert repo.head_sha == "0123456789abcdef0123456789abcdef01234567"
    assert repo.pipeline is not None
    assert repo.pipeline.status == "failed"


@pytest.mark.usefixtures("run")
def test_reads_every_page(capsys) -> None:
    first = json.loads(recorded("discussions.json"))
    page = [first[0]] * 100
    reads = _reads(json.dumps(page))
    reads[f"{PROJECT}/merge_requests/12/discussions?per_page=100&page=2"] = json.dumps(first[1:])
    assert fb.main(["SHOP-42", "orders-api"], runner=FakeGlab(reads)) == 0
    assert len(json.loads(capsys.readouterr().out)["threads"]) == 100


@pytest.mark.usefixtures("run")
def test_log_tail_is_bounded(capsys) -> None:
    reads = _reads()
    reads[f"{PROJECT}/jobs/81/trace"] = "\n".join(f"line {n}" for n in range(500))
    fb.main(["SHOP-42", "orders-api"], runner=FakeGlab(reads))
    tail = json.loads(capsys.readouterr().out)["failed_jobs"][0]["log_tail"]
    assert tail.splitlines() == [f"line {n}" for n in range(500 - fb.LOG_TAIL_LINES, 500)]


@pytest.mark.usefixtures("ticket")
def test_repo_without_an_mr_exits_2(capsys) -> None:
    fb.state.main(["init", "SHOP-42"])
    assert fb.main(["SHOP-42", "orders-api"], runner=FakeGlab({})) == 2
    assert "no MR" in capsys.readouterr().err


@pytest.mark.usefixtures("run")
def test_mr_without_a_pipeline(capsys) -> None:
    reads = _reads()
    mr = json.loads(recorded("mr.json"))
    mr["head_pipeline"] = None
    reads[f"{PROJECT}/merge_requests/12"] = json.dumps(mr)
    assert fb.main(["SHOP-42", "orders-api"], runner=FakeGlab(reads)) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["pipeline"] is None
    assert report["failed_jobs"] == []
