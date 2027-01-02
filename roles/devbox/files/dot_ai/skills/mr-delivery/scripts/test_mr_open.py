from __future__ import annotations

import json
import shutil
from pathlib import Path

import mr_open as mo
import pytest
from fake_glab import FakeGlab, recorded

ORDERS = "acme/platform/orders-api"
WEB = "acme/platform/web-ui"
ORDERS_API = "api projects/acme%2Fplatform%2Forders-api"
WEB_API = "api projects/acme%2Fplatform%2Fweb-ui"
EVIDENCE = (
    Path(__file__).parents[2] / "verification-report" / "scripts" / "testdata" / "evidence.json"
)
SHA = "0123456789abcdef0123456789abcdef01234567"


@pytest.fixture
def run(ticket: Path, tmp_path: Path) -> Path:
    st = mo.state
    assert st.main(["init", "SHOP-42"]) == 0
    assert st.main(["gate", "SHOP-42", "G2", "--reviewer", "jdoe"]) == 0
    assert st.main(["repo", "SHOP-42", "orders-api", "--branch", "SHOP-42_refuse"]) == 0
    (tmp_path / "description.md").write_text("Why and what.\n", encoding="utf-8")
    (tmp_path / "report.mr.md").write_text("## Verification\n\nIt worked.\n", encoding="utf-8")
    return ticket / "delivery"


def _open(tmp_path: Path, repo: str = "orders-api", *extra: str) -> list[str]:
    return [
        "open",
        "SHOP-42",
        repo,
        "--title",
        "fix(auth): refuse anonymous order listing",
        "--description-file",
        str(tmp_path / "description.md"),
        "--report",
        str(tmp_path / "report.mr.md"),
        *extra,
    ]


def _mr(iid: int, mr_id: int, url: str, *, state: str = "opened", mwps: bool = False) -> str:
    data = json.loads(recorded("mr.json"))
    data.update(
        {
            "iid": iid,
            "id": mr_id,
            "web_url": url,
            "state": state,
            "merge_when_pipeline_succeeds": mwps,
        },
    )
    return json.dumps(data)


ORDERS_URL = f"https://gitlab.example.com/{ORDERS}/-/merge_requests/12"
WEB_URL = f"https://gitlab.example.com/{WEB}/-/merge_requests/5"


def _create_reads() -> dict[str, str]:
    return {
        f"mr list -R {ORDERS} --source-branch SHOP-42_refuse -F json": "[]",
        f"{ORDERS_API}/merge_requests/12": _mr(12, 900012, ORDERS_URL),
    }


def test_create_first_repo(run: Path, tmp_path: Path, capsys) -> None:
    glab = FakeGlab(_create_reads(), writes={"mr create": f"{ORDERS_URL}\n"})
    assert mo.main(_open(tmp_path), runner=glab) == 0
    body = run / "mr" / "orders-api.md"
    assert glab.writes() == [
        [
            "mr", "create", "-R", ORDERS, "--source-branch", "SHOP-42_refuse",
            "--target-branch", "main", "--title", "fix(auth): refuse anonymous order listing",
            "--description-file", str(body), "--assignee", "@me", "--reviewer", "jdoe",
            "--yes", "--auto-merge",
        ],
    ]  # fmt: skip
    assert body.read_text(encoding="utf-8") == "Why and what.\n\n## Verification\n\nIt worked.\n"
    result = json.loads(capsys.readouterr().out)
    assert result["action"] == "created"
    assert result["iid"] == 12
    assert result["auto_merge"] == "enabled"
    repo = mo.state.load_state(run).repos["orders-api"]
    assert (repo.mr_iid, repo.mr_id, repo.mr_url, repo.auto_merge) == (
        12,
        900012,
        ORDERS_URL,
        "enabled",
    )
    assert repo.head_sha == SHA


def test_existing_mr_is_updated_not_duplicated(run: Path, tmp_path: Path, capsys) -> None:
    listed = _mr(12, 900012, ORDERS_URL)
    reads = {f"mr list -R {ORDERS} --source-branch SHOP-42_refuse -F json": f"[{listed}]"}
    glab = FakeGlab(reads)
    assert mo.main(_open(tmp_path), runner=glab) == 0
    body = str(run / "mr" / "orders-api.md")
    assert glab.writes() == [
        [
            "mr", "update", "12", "-R", ORDERS, "--title",
            "fix(auth): refuse anonymous order listing", "--description-file", body,
            "--assignee", "@me", "--reviewer", "jdoe", "--yes",
        ],
        ["mr", "merge", "12", "-R", ORDERS, "--auto-merge", "--sha", SHA, "--yes"],
    ]  # fmt: skip
    assert json.loads(capsys.readouterr().out)["action"] == "updated"


@pytest.mark.usefixtures("run")
def test_existing_mr_with_auto_merge_on_is_left_alone(tmp_path: Path) -> None:
    listed = _mr(12, 900012, ORDERS_URL, mwps=True)
    reads = {f"mr list -R {ORDERS} --source-branch SHOP-42_refuse -F json": f"[{listed}]"}
    glab = FakeGlab(reads)
    assert mo.main(_open(tmp_path), runner=glab) == 0
    assert [argv[1] for argv in glab.writes()] == ["update"]


def _second_repo(run: Path) -> None:
    st = mo.state
    (run / "mr").mkdir(exist_ok=True)
    (run / "mr" / "orders-api.md").write_text(
        "Why and what.\n\n" + mo.chain_block("**Merge order**  \nFirst of the run.") + "\n",
        encoding="utf-8",
    )
    run_state = st.load_state(run)
    st.update_repo(run_state, "orders-api", mr_iid=12, mr_id=900012, mr_url=ORDERS_URL)
    st.update_repo(run_state, "web-ui", branch="SHOP-42_refuse")
    st.save_state(run, run_state)


def test_successor_depends_on_its_predecessor(run: Path, tmp_path: Path, capsys) -> None:
    _second_repo(run)
    reads = {
        f"mr list -R {WEB} --source-branch SHOP-42_refuse -F json": "[]",
        f"{ORDERS_API}/merge_requests/12": _mr(12, 900012, ORDERS_URL),
        f"{WEB_API}/merge_requests/5": _mr(5, 900005, WEB_URL),
        f"{WEB_API}/merge_requests/5/blocks": "[]",
    }
    glab = FakeGlab(reads, writes={"mr create": f"{WEB_URL}\n"})
    assert mo.main(_open(tmp_path, "web-ui"), runner=glab) == 0
    writes = glab.writes()
    assert writes[0][:2] == ["mr", "create"]
    assert "--auto-merge" not in writes[0]
    assert writes[1] == [
        "api", "-X", "POST", "projects/acme%2Fplatform%2Fweb-ui/merge_requests/5/blocks",
        "-f", "blocking_merge_request_id=900012",
    ]  # fmt: skip
    assert writes[2] == ["mr", "merge", "5", "-R", WEB, "--auto-merge", "--sha", SHA, "--yes"]
    assert writes[3] == [
        "mr", "update", "12", "-R", ORDERS, "--description-file",
        str(run / "mr" / "orders-api.md"), "--yes",
    ]  # fmt: skip
    body = (run / "mr" / "web-ui.md").read_text(encoding="utf-8")
    assert f"Merges after [orders-api !12]({ORDERS_URL})." in body
    predecessor = (run / "mr" / "orders-api.md").read_text(encoding="utf-8")
    assert f"Merges before [web-ui !5]({WEB_URL})." in predecessor
    assert predecessor.count(mo.CHAIN_START) == 1
    assert json.loads(capsys.readouterr().out)["auto_merge"] == "enabled"


def test_existing_dependency_is_not_added_twice(run: Path, tmp_path: Path) -> None:
    _second_repo(run)
    reads = {
        f"mr list -R {WEB} --source-branch SHOP-42_refuse -F json": f"[{_mr(5, 900005, WEB_URL)}]",
        f"{ORDERS_API}/merge_requests/12": _mr(12, 900012, ORDERS_URL),
        f"{WEB_API}/merge_requests/5/blocks": json.dumps(
            [{"id": 1, "blocking_merge_request": {"id": 900012, "iid": 12}}],
        ),
    }
    glab = FakeGlab(reads)
    assert mo.main(_open(tmp_path, "web-ui"), runner=glab) == 0
    assert not any("blocks" in " ".join(argv) for argv in glab.writes())


def test_without_dependencies_auto_merge_waits_for_the_predecessor(
    run: Path,
    tmp_path: Path,
    capsys,
) -> None:
    _second_repo(run)
    profile = Path(mo.profile_load.profile_dir()) / "acme.yaml"
    profile.write_text(
        profile.read_text(encoding="utf-8").replace(
            "merge_dependencies: true", "merge_dependencies: false"
        ),
        encoding="utf-8",
    )
    reads = {
        f"mr list -R {WEB} --source-branch SHOP-42_refuse -F json": "[]",
        f"{ORDERS_API}/merge_requests/12": _mr(12, 900012, ORDERS_URL),
        f"{WEB_API}/merge_requests/5": _mr(5, 900005, WEB_URL),
    }
    glab = FakeGlab(reads, writes={"mr create": f"{WEB_URL}\n"})
    assert mo.main(_open(tmp_path, "web-ui"), runner=glab) == 0
    assert not any(argv[1] == "merge" for argv in glab.writes())
    result = json.loads(capsys.readouterr().out)
    assert result["auto_merge"] == "deferred"
    assert mo.state.load_state(run).repos["web-ui"].auto_merge == "deferred"


def test_merged_predecessor_lets_auto_merge_on_at_once(run: Path, tmp_path: Path) -> None:
    _second_repo(run)
    profile = Path(mo.profile_load.profile_dir()) / "acme.yaml"
    profile.write_text(
        profile.read_text(encoding="utf-8").replace(
            "merge_dependencies: true", "merge_dependencies: false"
        ),
        encoding="utf-8",
    )
    reads = {
        f"mr list -R {WEB} --source-branch SHOP-42_refuse -F json": "[]",
        f"{ORDERS_API}/merge_requests/12": _mr(12, 900012, ORDERS_URL, state="merged"),
        f"{WEB_API}/merge_requests/5": _mr(5, 900005, WEB_URL),
    }
    glab = FakeGlab(reads, writes={"mr create": f"{WEB_URL}\n"})
    assert mo.main(_open(tmp_path, "web-ui"), runner=glab) == 0
    assert "--auto-merge" in glab.writes()[0]


@pytest.mark.usefixtures("ticket")
def test_reviewer_must_be_chosen_first(tmp_path: Path, capsys) -> None:
    st = mo.state
    st.main(["init", "SHOP-42"])
    st.main(["repo", "SHOP-42", "orders-api", "--branch", "b"])
    (tmp_path / "description.md").write_text("x\n", encoding="utf-8")
    (tmp_path / "report.mr.md").write_text("y\n", encoding="utf-8")
    assert mo.main(_open(tmp_path), runner=FakeGlab({})) == 3
    assert "reviewer" in capsys.readouterr().err


@pytest.mark.usefixtures("run")
def test_repo_without_a_branch_exits_2(tmp_path: Path, capsys) -> None:
    assert mo.main(_open(tmp_path, "web-ui"), runner=FakeGlab({})) == 2
    assert "branch" in capsys.readouterr().err


def test_offline_dry_run_prints_and_changes_no_state(run: Path, tmp_path: Path, capsys) -> None:
    assert mo.main([*_open(tmp_path), "--dry-run", "--offline"]) == 0
    captured = capsys.readouterr()
    assert "[dry-run] glab mr create -R acme/platform/orders-api" in captured.err
    assert "--reviewer jdoe" in captured.err
    result = json.loads(captured.out)
    assert result["action"] == "planned"
    assert result["iid"] is None
    assert mo.state.load_state(run).repos["orders-api"].mr_iid is None


@pytest.mark.usefixtures("tmp_path")
def test_upload_records_the_url_in_the_evidence(run: Path, capsys) -> None:
    evidence_dir = run / "evidence"
    shutil.copy(EVIDENCE, evidence_dir / "evidence.json")
    data = json.loads((evidence_dir / "evidence.json").read_text(encoding="utf-8"))
    del data["scenarios"][0]["artefacts"][0]["mr_url"]
    (evidence_dir / "evidence.json").write_text(json.dumps(data), encoding="utf-8")
    shot = evidence_dir / "01-anonymous.png"
    shot.write_bytes(b"png")
    glab = FakeGlab({}, writes={"api -X POST": recorded("upload.json")})
    assert mo.main(["upload", "SHOP-42", "orders-api", str(shot)], runner=glab) == 0
    assert glab.writes() == [
        [
            "api",
            "-X",
            "POST",
            "projects/acme%2Fplatform%2Forders-api/uploads",
            "--form",
            f"file=@{shot}",
        ],
    ]
    updated = json.loads((evidence_dir / "evidence.json").read_text(encoding="utf-8"))
    assert updated["scenarios"][0]["artefacts"][0]["mr_url"] == (
        "https://gitlab.example.com/-/project/42/uploads/66dbcd21ec5d24ed6ea225176098d52b/"
        "01-anonymous.png"
    )
    assert "01-anonymous.png" in capsys.readouterr().out
