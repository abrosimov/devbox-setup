#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Open or update the MR of one repository of a delivery run, and upload its screenshots.

  open KEY REPO --title T --description-file F [--report FILE]... [--dry-run [--offline]]
        Reuse the open MR of the run's branch or create one, with the profile's assignee and the
        reviewer the user chose (gate G2). The body is the description, a merge-order block
        naming the neighbouring MRs of the run, and the reports, in that order; it is kept in
        <delivery>/mr/<REPO>.md. Auto-merge follows the profile: on at once for the first MR
        in merge order or after a merged predecessor; with MR dependencies, after the
        predecessor is recorded as blocking; otherwise deferred until the predecessor merged.
        The predecessor's body is refreshed to name this MR.
  upload KEY REPO FILE... [--dry-run]
        Upload screenshots to the project and record each URL as the mr_url of the evidence
        artefact with that path.

--dry-run prints every write (on stderr) instead of running it and leaves the run state alone;
reads still run unless --offline. The branch must already be pushed.

Exit status: 0 on success, 2 on a profile, ticket, state, input or glab error, 3 when the
reviewer has not been chosen.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Final, Literal

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "tracker-delivery", "ticket-delivery", "verification-report"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import profile_load  # noqa: E402  # WHY: the sibling skills' directories join the path first
import render_report  # noqa: E402  # WHY: as above
import state  # noqa: E402  # WHY: as above
from glab_runner import DryRun, Glab, GlabError, OfflineError, Runner, project  # noqa: E402  # WHY: as above
from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError  # noqa: E402  # WHY: as above
from ticket_dir import TicketDirError  # noqa: E402  # WHY: as above

CHAIN_START: Final[str] = "<!-- delivery:merge-order -->"
CHAIN_END: Final[str] = "<!-- /delivery:merge-order -->"
CHAIN_RE: Final[re.Pattern[str]] = re.compile(
    re.escape(CHAIN_START) + r".*?" + re.escape(CHAIN_END),
    re.DOTALL,
)
MR_URL_RE: Final[re.Pattern[str]] = re.compile(r"https?://\S+/-/merge_requests/(\d+)")
NO_REVIEWER_EXIT: Final[int] = 3
AutoMerge = Literal["enabled", "deferred", "off"]


class InputError(Exception):
    """The run lacks something this step needs, or the user has not decided yet."""


class NoReviewerError(InputError):
    """Gate G2: the reviewer is asked every time and has not been chosen."""


class _Foreign(BaseModel):
    model_config = ConfigDict(extra="ignore")


class ListedMr(_Foreign):
    id: int
    iid: int
    state: str
    sha: str
    web_url: str
    merge_when_pipeline_succeeds: bool = False


class BlockingRef(_Foreign):
    id: int


class Block(_Foreign):
    blocking_merge_request: BlockingRef


class Upload(_Foreign):
    url: str
    full_path: str | None = None


MR_LIST = TypeAdapter(list[ListedMr])
BLOCKS = TypeAdapter(list[Block])


class Neighbour(BaseModel):
    repo: str
    iid: int | None
    url: str | None

    def link(self) -> str:
        if self.iid is None or self.url is None:
            return f"`{self.repo}` (MR not open yet)"
        return f"[{self.repo} !{self.iid}]({self.url})"


class OpenResult(BaseModel):
    repo: str
    action: Literal["created", "updated", "planned"]
    iid: int | None
    url: str | None
    auto_merge: AutoMerge
    predecessor: str | None
    successor: str | None
    body_file: str


def chain_block(text: str) -> str:
    return f"{CHAIN_START}\n{text}\n{CHAIN_END}"


def chain_text(predecessor: Neighbour | None, successor: Neighbour | None) -> str | None:
    parts: list[str] = []
    if predecessor:
        parts.append(f"Merges after {predecessor.link()}.")
    if successor:
        parts.append(f"Merges before {successor.link()}.")
    if not parts:
        return None
    return "**Merge order**  \n" + " ".join(parts)


def compose_body(description: str, chain: str | None, reports: list[str]) -> str:
    blocks = [description.strip()]
    if chain:
        blocks.append(chain_block(chain))
    blocks += [report.strip() for report in reports if report.strip()]
    return "\n\n".join(blocks) + "\n"


def _neighbour(run: state.RunState, repo: str | None) -> Neighbour | None:
    if repo is None:
        return None
    record = run.repos.get(repo, state.RepoState())
    return Neighbour(repo=repo, iid=record.mr_iid, url=record.mr_url)


class Opener:
    def __init__(
        self,
        profile: profile_load.DeliveryProfile,
        key: str,
        repo: str,
        runner: Runner,
        *,
        dry_run: bool,
    ) -> None:
        self.profile = profile
        self.key = key
        self.repo = repo
        self.runner = runner
        self.dry_run = dry_run
        self.delivery = state.delivery_dir(profile, key)
        self.run = state.load_state(self.delivery)
        self.config = profile.repo(repo)
        self.order = profile.merge_order(list(self.run.repos))
        index = self.order.index(repo) if repo in self.order else -1
        self.predecessor = self.order[index - 1] if index > 0 else None
        self.successor = self.order[index + 1] if 0 <= index < len(self.order) - 1 else None

    def _read(self, argv: list[str]) -> str | None:
        try:
            return self.runner.read(argv)
        except OfflineError:
            return None

    def _existing(self, branch: str) -> ListedMr | None:
        listed = self._read(
            ["mr", "list", "-R", self.config.forge_path, "--source-branch", branch, "-F", "json"],
        )
        if listed is None:
            return None
        found = [mr for mr in MR_LIST.validate_json(listed) if mr.state == "opened"]
        return found[0] if found else None

    def _mr(self, path: str, iid: int) -> ListedMr | None:
        raw = self._read(["api", f"{project(path)}/merge_requests/{iid}"])
        return ListedMr.model_validate_json(raw) if raw is not None else None

    def _predecessor_merged(self) -> bool:
        if self.predecessor is None:
            return True
        record = self.run.repos[self.predecessor]
        if record.merged or record.mr_iid is None:
            return record.merged
        live = self._mr(self.profile.repo(self.predecessor).forge_path, record.mr_iid)
        return live is not None and live.state == "merged"

    def _plan_auto_merge(self) -> AutoMerge:
        if not self.profile.forge.auto_merge:
            return "off"
        if self._predecessor_merged():
            return "enabled"
        predecessor = self.run.repos[self.predecessor or ""]
        if self.profile.forge.merge_dependencies and predecessor.mr_id is not None:
            return "enabled"
        return "deferred"

    def _depend(self, mr: ListedMr) -> None:
        predecessor = self.run.repos[self.predecessor or ""]
        base = project(self.config.forge_path)
        existing = self._read(["api", f"{base}/merge_requests/{mr.iid}/blocks"])
        if existing is not None:
            ids = {block.blocking_merge_request.id for block in BLOCKS.validate_json(existing)}
            if predecessor.mr_id in ids:
                return
        self.runner.write(
            [
                "api", "-X", "POST", f"{base}/merge_requests/{mr.iid}/blocks",
                "-f", f"blocking_merge_request_id={predecessor.mr_id}",
            ],
        )  # fmt: skip

    def _refresh_predecessor(self, this: Neighbour) -> None:
        if self.predecessor is None:
            return
        record = self.run.repos[self.predecessor]
        body_file = self.delivery / "mr" / f"{self.predecessor}.md"
        if record.mr_iid is None or not body_file.is_file():
            return
        position = self.order.index(self.predecessor)
        before = self.order[position - 1] if position > 0 else None
        chain = chain_text(_neighbour(self.run, before), this)
        text = body_file.read_text(encoding="utf-8")
        if chain is None or not CHAIN_RE.search(text):
            return
        body_file.write_text(CHAIN_RE.sub(lambda _: chain_block(chain), text), encoding="utf-8")
        path = self.profile.repo(self.predecessor).forge_path
        self.runner.write(
            [
                "mr", "update", str(record.mr_iid), "-R", path,
                "--description-file", str(body_file), "--yes",
            ],
        )  # fmt: skip

    def open(self, title: str, description: Path, reports: list[Path]) -> OpenResult:
        reviewer = self.run.gates.G2.reviewer
        if not reviewer:
            usual = self.profile.forge.reviewer
            msg = (
                f"{self.key}: the reviewer is not chosen (gate G2). Ask the user, suggesting "
                f"{usual.default_name} ({usual.default}), then record it with "
                "`state.py gate KEY G2 --reviewer LOGIN`."
            )
            raise NoReviewerError(msg)
        record = self.run.repos.get(self.repo)
        if record is None or not record.branch:
            msg = f"{self.key}: no branch is recorded for {self.repo}: `state.py repo ... --branch`"
            raise InputError(msg)
        branch = record.branch
        assignee = self.profile.forge.assignee
        path = self.config.forge_path

        body_file = self.delivery / "mr" / f"{self.repo}.md"
        body_file.parent.mkdir(parents=True, exist_ok=True)
        chain = chain_text(
            _neighbour(self.run, self.predecessor), _neighbour(self.run, self.successor)
        )
        body_file.write_text(
            compose_body(
                description.read_text(encoding="utf-8"),
                chain,
                [report.read_text(encoding="utf-8") for report in reports],
            ),
            encoding="utf-8",
        )
        auto_merge = self._plan_auto_merge()
        needs_dependency = auto_merge == "enabled" and not self._predecessor_merged()

        existing = self._existing(branch)
        if existing is not None:
            self.runner.write(
                [
                    "mr", "update", str(existing.iid), "-R", path, "--title", title,
                    "--description-file", str(body_file), "--assignee", assignee,
                    "--reviewer", reviewer, "--yes",
                ],
            )  # fmt: skip
            mr: ListedMr | None = existing
            action: Literal["created", "updated", "planned"] = "updated"
        else:
            argv = [
                "mr", "create", "-R", path, "--source-branch", branch,
                "--target-branch", self.config.default_branch, "--title", title,
                "--description-file", str(body_file), "--assignee", assignee,
                "--reviewer", reviewer, "--yes",
            ]  # fmt: skip
            if auto_merge == "enabled" and not needs_dependency:
                argv.append("--auto-merge")
            created = MR_URL_RE.search(self.runner.write(argv))
            mr = self._mr(path, int(created.group(1))) if created else None
            action = "created" if mr else "planned"

        if mr is not None:
            if needs_dependency:
                self._depend(mr)
            if (
                auto_merge == "enabled"
                and not mr.merge_when_pipeline_succeeds
                and (action == "updated" or needs_dependency)
            ):
                self.runner.write(
                    [
                        "mr",
                        "merge",
                        str(mr.iid),
                        "-R",
                        path,
                        "--auto-merge",
                        "--sha",
                        mr.sha,
                        "--yes",
                    ],
                )
            self._refresh_predecessor(Neighbour(repo=self.repo, iid=mr.iid, url=mr.web_url))
            if not self.dry_run:
                state.update_repo(
                    self.run,
                    self.repo,
                    mr_iid=mr.iid,
                    mr_id=mr.id,
                    mr_url=mr.web_url,
                    head_sha=mr.sha,
                    auto_merge=auto_merge,
                )
                state.save_state(self.delivery, self.run)
        return OpenResult(
            repo=self.repo,
            action=action,
            iid=mr.iid if mr else None,
            url=mr.web_url if mr else None,
            auto_merge=auto_merge,
            predecessor=self.predecessor,
            successor=self.successor,
            body_file=str(body_file),
        )


def upload(
    profile: profile_load.DeliveryProfile,
    key: str,
    repo: str,
    files: list[Path],
    runner: Runner,
) -> dict[str, str | None]:
    delivery = state.delivery_dir(profile, key)
    evidence_dir = delivery / "evidence"
    evidence_file = evidence_dir / "evidence.json"
    base = project(profile.repo(repo).forge_path)
    urls: dict[str, str | None] = {}
    for file in files:
        if not file.is_file():
            msg = f"{file} does not exist"
            raise InputError(msg)
        output = runner.write(["api", "-X", "POST", f"{base}/uploads", "--form", f"file=@{file}"])
        if not output:
            urls[str(file)] = None
            continue
        answer = Upload.model_validate_json(output)
        urls[str(file)] = (
            f"https://{profile.forge.host}{answer.full_path}" if answer.full_path else answer.url
        )
    if evidence_file.is_file() and any(urls.values()):
        data = json.loads(evidence_file.read_text(encoding="utf-8"))
        for scenario in data.get("scenarios", []):
            for artefact in scenario.get("artefacts", []):
                for file, url in urls.items():
                    if (
                        url
                        and (evidence_dir / artefact.get("path", "")).resolve()
                        == Path(file).resolve()
                    ):
                        artefact["mr_url"] = url
        render_report.Evidence.model_validate(data)
        evidence_file.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return urls


def main(argv: list[str] | None = None, runner: Runner | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--profile", help="delivery profile name")
    sub = parser.add_subparsers(dest="command", required=True)
    open_cmd = sub.add_parser("open")
    open_cmd.add_argument("key")
    open_cmd.add_argument("repo")
    open_cmd.add_argument("--title", required=True)
    open_cmd.add_argument("--description-file", type=Path, required=True)
    open_cmd.add_argument("--report", type=Path, action="append", default=[])
    upload_cmd = sub.add_parser("upload")
    upload_cmd.add_argument("key")
    upload_cmd.add_argument("repo")
    upload_cmd.add_argument("files", type=Path, nargs="+")
    for command in (open_cmd, upload_cmd):
        command.add_argument("--dry-run", action="store_true")
        command.add_argument(
            "--offline", action="store_true", help="with --dry-run: no reads either"
        )
    args = parser.parse_args(argv)
    if args.offline and not args.dry_run:
        parser.error("--offline needs --dry-run")
    chosen: Runner = runner or (DryRun(offline=args.offline) if args.dry_run else Glab())

    try:
        profile = profile_load.load_profile(args.profile)
        if args.command == "upload":
            print(json.dumps(upload(profile, args.key, args.repo, args.files, chosen), indent=2))
            return 0
        result = Opener(profile, args.key, args.repo, chosen, dry_run=args.dry_run).open(
            args.title,
            args.description_file,
            args.report,
        )
    except NoReviewerError as err:
        print(err, file=sys.stderr)
        return NO_REVIEWER_EXIT
    except (
        profile_load.ProfileError,
        TicketDirError,
        state.StateError,
        InputError,
        GlabError,
        ValidationError,
        OSError,
    ) as err:
        print(err, file=sys.stderr)
        return 2
    print(result.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
