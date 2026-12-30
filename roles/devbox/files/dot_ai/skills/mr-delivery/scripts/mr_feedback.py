#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Collect what a review-fix round has to address on one MR, as JSON.

  mr_feedback.py KEY REPO

Reads the MR recorded in the run state, then prints: the unresolved threads the profile's review
bot opened (path, line, body, link), the bot's latest summary review, the number of open human
threads (reported, never answered automatically), and the failed jobs of the head pipeline that
are not allowed to fail, each with the tail of its log. Records the head SHA and the pipeline in
the run state. Every GitLab call is a read.

Exit status: 0 on success, 2 on a profile, ticket, state or glab error.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime  # noqa: TC003  # WHY: pydantic resolves the annotation at run time
from pathlib import Path
from typing import Final

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "tracker-delivery", "ticket-delivery"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import state  # noqa: E402  # WHY: the sibling skills' directories join the path first
from glab_runner import Glab, GlabError, Runner, project  # noqa: E402  # WHY: as above
from profile_load import ProfileError, ReviewBot, load_profile  # noqa: E402  # WHY: as above
from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError  # noqa: E402  # WHY: as above
from ticket_dir import TicketDirError  # noqa: E402  # WHY: as above

PAGE_SIZE: Final[int] = 100
LOG_TAIL_LINES: Final[int] = 60


class _Foreign(BaseModel):
    """GitLab API objects: only the fields used here, the rest ignored."""

    model_config = ConfigDict(extra="ignore")


class Author(_Foreign):
    username: str


class Position(_Foreign):
    new_path: str | None = None
    new_line: int | None = None
    old_path: str | None = None
    old_line: int | None = None


class Note(_Foreign):
    id: int
    body: str
    author: Author
    created_at: datetime
    system: bool = False
    resolvable: bool = False
    resolved: bool | None = None
    position: Position | None = None


class Discussion(_Foreign):
    id: str
    individual_note: bool = False
    notes: list[Note]


class PipelineRef(_Foreign):
    id: int
    status: str
    sha: str | None = None
    web_url: str


class MergeRequest(_Foreign):
    iid: int
    sha: str
    web_url: str
    head_pipeline: PipelineRef | None = None


class Job(_Foreign):
    id: int
    name: str
    stage: str
    status: str
    allow_failure: bool
    failure_reason: str | None = None
    web_url: str


class Thread(BaseModel):
    discussion_id: str
    note_id: int
    author: str
    path: str | None
    line: int | None
    body: str
    url: str


class FailedJob(BaseModel):
    id: int
    name: str
    stage: str
    failure_reason: str | None
    web_url: str
    log_tail: str


class PipelineView(BaseModel):
    id: int
    status: str
    web_url: str


class Feedback(BaseModel):
    repo: str
    mr_iid: int
    mr_url: str
    head_sha: str
    pipeline: PipelineView | None
    threads: list[Thread]
    bot_review: str | None
    human_threads_open: int
    failed_jobs: list[FailedJob]


DISCUSSIONS = TypeAdapter(list[Discussion])
JOBS = TypeAdapter(list[Job])


def _discussions(runner: Runner, base: str, iid: int) -> list[Discussion]:
    found: list[Discussion] = []
    page = 1
    while True:
        batch = DISCUSSIONS.validate_json(
            runner.read(
                ["api", f"{base}/merge_requests/{iid}/discussions?per_page={PAGE_SIZE}&page={page}"]
            ),
        )
        found += batch
        if len(batch) < PAGE_SIZE:
            return found
        page += 1


def _open(discussion: Discussion) -> bool:
    return any(note.resolvable and not note.resolved for note in discussion.notes)


def bot_threads(discussions: list[Discussion], bot: ReviewBot, mr_url: str) -> list[Thread]:
    threads: list[Thread] = []
    for discussion in discussions:
        first = discussion.notes[0]
        if first.system or not bot.matches(first.author.username) or not _open(discussion):
            continue
        position = first.position or Position()
        threads.append(
            Thread(
                discussion_id=discussion.id,
                note_id=first.id,
                author=first.author.username,
                path=position.new_path or position.old_path,
                line=position.new_line or position.old_line,
                body=first.body,
                url=f"{mr_url}#note_{first.id}",
            ),
        )
    return threads


def latest_bot_review(discussions: list[Discussion], bot: ReviewBot) -> str | None:
    reviews = [
        note
        for discussion in discussions
        if discussion.individual_note
        for note in discussion.notes
        if not note.system and not note.resolvable and bot.matches(note.author.username)
    ]
    return max(reviews, key=lambda note: note.created_at).body if reviews else None


def human_open(discussions: list[Discussion], bot: ReviewBot) -> int:
    return sum(
        1
        for discussion in discussions
        if _open(discussion)
        and not discussion.notes[0].system
        and not bot.matches(discussion.notes[0].author.username)
    )


def failed_jobs(runner: Runner, base: str, pipeline: PipelineRef | None) -> list[FailedJob]:
    if pipeline is None:
        return []
    jobs = JOBS.validate_json(
        runner.read(["api", f"{base}/pipelines/{pipeline.id}/jobs?per_page={PAGE_SIZE}"])
    )
    failed: list[FailedJob] = []
    for job in jobs:
        if job.status != "failed" or job.allow_failure:
            continue
        trace = runner.read(["api", f"{base}/jobs/{job.id}/trace"])
        failed.append(
            FailedJob(
                id=job.id,
                name=job.name,
                stage=job.stage,
                failure_reason=job.failure_reason,
                web_url=job.web_url,
                log_tail="\n".join(trace.splitlines()[-LOG_TAIL_LINES:]),
            ),
        )
    return failed


def collect(key: str, repo: str, runner: Runner, profile_name: str | None = None) -> Feedback:
    profile = load_profile(profile_name)
    delivery = state.delivery_dir(profile, key)
    run = state.load_state(delivery)
    record = run.repos.get(repo)
    if record is None or record.mr_iid is None:
        msg = f"{key}: the run has no MR for {repo}: open it with mr_open.py first"
        raise state.StateError(msg)
    base = project(profile.repo(repo).forge_path)
    mr = MergeRequest.model_validate_json(
        runner.read(["api", f"{base}/merge_requests/{record.mr_iid}"])
    )
    discussions = _discussions(runner, base, mr.iid)
    bot = profile.forge.review_bot
    pipeline = mr.head_pipeline
    feedback = Feedback(
        repo=repo,
        mr_iid=mr.iid,
        mr_url=mr.web_url,
        head_sha=mr.sha,
        pipeline=PipelineView(id=pipeline.id, status=pipeline.status, web_url=pipeline.web_url)
        if pipeline
        else None,
        threads=bot_threads(discussions, bot, mr.web_url),
        bot_review=latest_bot_review(discussions, bot),
        human_threads_open=human_open(discussions, bot),
        failed_jobs=failed_jobs(runner, base, pipeline),
    )
    state.update_repo(
        run,
        repo,
        head_sha=mr.sha,
        pipeline=state.Pipeline(id=pipeline.id, status=pipeline.status) if pipeline else None,
    )
    state.save_state(delivery, run)
    return feedback


def main(argv: list[str] | None = None, runner: Runner | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--profile", help="delivery profile name")
    parser.add_argument("key")
    parser.add_argument("repo")
    args = parser.parse_args(argv)
    try:
        feedback = collect(args.key, args.repo, runner or Glab(), args.profile)
    except (ProfileError, TicketDirError, state.StateError, GlabError, ValidationError) as err:
        print(err, file=sys.stderr)
        return 2
    print(json.dumps(feedback.model_dump(mode="json"), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
