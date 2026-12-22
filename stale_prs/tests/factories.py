# SPDX-License-Identifier: Apache-2.0
"""Builders for fixture pull request data. Nothing in the tests calls GitHub."""

from datetime import UTC, datetime, timedelta

from stale_prs.models import Actor, Event, EventKind, PullRequest

NOW = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)
AUTHOR = Actor("alice")
REVIEWER = Actor("bob")
BOT = Actor("open-stale-bot", is_bot=True)
CI_BOT = Actor("github-actions", is_bot=True)


def days_ago(n: float) -> datetime:
    return NOW - timedelta(days=n)


def make_pr(
    *,
    created: float = 60,
    events: tuple[Event, ...] = (),
    labels: tuple[str, ...] = (),
    number: int = 1,
    repo: str = "backend",
    author: Actor | None = AUTHOR,
    **kwargs: object,
) -> PullRequest:
    return PullRequest(
        repo=repo,
        number=number,
        title=f"Pull request {number}",
        url=f"https://github.com/openpickleball/{repo}/pull/{number}",
        author=author,
        created_at=days_ago(created),
        labels=frozenset(labels),
        events=events,
        **kwargs,  # type: ignore[arg-type]
    )


def comment(ago: float, actor: Actor = REVIEWER, body: str = "looks good") -> Event:
    return Event(EventKind.COMMENT, days_ago(ago), actor, body=body)


def commit(ago: float, actor: Actor = AUTHOR) -> Event:
    return Event(EventKind.COMMIT, days_ago(ago), actor)


def labeled(ago: float, label: str = "stale", actor: Actor = BOT) -> Event:
    return Event(EventKind.LABELED, days_ago(ago), actor, label=label)
