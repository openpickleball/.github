# SPDX-License-Identifier: Apache-2.0
"""Plain data shared by the decision logic, the API client, and the runner."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class EventKind(StrEnum):
    COMMIT = "commit"
    FORCE_PUSH = "force_push"
    COMMENT = "comment"
    REVIEW = "review"
    LABELED = "labeled"
    UNLABELED = "unlabeled"
    REOPENED = "reopened"
    READY_FOR_REVIEW = "ready_for_review"


@dataclass(frozen=True)
class Actor:
    """Who did something. GraphQL gives a bot's login without the `[bot]` suffix."""

    login: str
    is_bot: bool = False


@dataclass(frozen=True)
class Event:
    """One item on a pull request's timeline."""

    kind: EventKind
    at: datetime
    actor: Actor | None
    label: str | None = None
    body: str = ""


@dataclass(frozen=True)
class Repo:
    name: str
    is_archived: bool = False
    is_fork: bool = False


@dataclass(frozen=True)
class PullRequest:
    repo: str
    number: int
    title: str
    url: str
    author: Actor | None
    created_at: datetime
    is_draft: bool = False
    labels: frozenset[str] = frozenset()
    milestone: str | None = None
    events: tuple[Event, ...] = ()
    # True when the timeline had more items than the client fetched, so
    # `events` holds only the most recent ones.
    events_truncated: bool = False


class ActionKind(StrEnum):
    NONE = "none"
    SKIP = "skip"
    WARN = "warn"
    CLOSE = "close"
    UNSTALE = "unstale"


@dataclass(frozen=True)
class Decision:
    """What to do with one pull request, as the steps to run in order:
    post the comment, then add or remove the label, then close."""

    kind: ActionKind
    reason: str
    comment: str | None = None
    add_label: bool = False
    remove_label: bool = False
    close: bool = False

    @property
    def changes_something(self) -> bool:
        return self.kind in (ActionKind.WARN, ActionKind.CLOSE, ActionKind.UNSTALE)
