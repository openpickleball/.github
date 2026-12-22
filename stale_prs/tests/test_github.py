# SPDX-License-Identifier: Apache-2.0
"""Client tests against httpx.MockTransport. No real API calls."""

import json
from collections.abc import Callable
from typing import Any

import httpx
import pytest

from stale_prs.github import (
    GitHubClient,
    GitHubError,
    RateLimitError,
    parse_pull_request,
    rate_limit_wait,
)
from stale_prs.models import EventKind

Handler = Callable[[httpx.Request], httpx.Response]


def make_client(handler: Handler, sleeps: list[float]) -> GitHubClient:
    return GitHubClient(
        "token",
        transport=httpx.MockTransport(handler),
        sleep=sleeps.append,
        clock=lambda: 1_000_000.0,
    )


def pr_node(number: int = 1, **extra: Any) -> dict[str, Any]:
    node = {
        "number": number,
        "title": "Add things",
        "url": f"https://github.com/acme/app/pull/{number}",
        "isDraft": False,
        "createdAt": "2026-10-01T00:00:00Z",
        "author": {"__typename": "User", "login": "alice"},
        "milestone": None,
        "labels": {"nodes": [{"name": "stale"}]},
        "timelineItems": {"filteredCount": 0, "nodes": []},
    }
    node.update(extra)
    return node


def prs_page(nodes: list[dict[str, Any]], next_cursor: str | None = None) -> dict[str, Any]:
    return {
        "data": {
            "rateLimit": {"remaining": 4000, "resetAt": "2026-12-02T13:00:00Z"},
            "repository": {
                "pullRequests": {
                    "pageInfo": {"hasNextPage": next_cursor is not None, "endCursor": next_cursor},
                    "nodes": nodes,
                }
            },
        }
    }


@pytest.mark.parametrize(
    ("status", "headers", "body", "expected"),
    [
        (200, {}, "", None),
        (403, {}, "Resource not accessible by integration", None),
        (429, {"retry-after": "30"}, "", 30.0),
        (403, {"x-ratelimit-remaining": "0", "x-ratelimit-reset": "1000100"}, "", 101.0),
        (403, {}, "You have exceeded a secondary rate limit", 60.0),
    ],
)
def test_rate_limit_wait(
    status: int, headers: dict[str, str], body: str, expected: float | None
) -> None:
    assert rate_limit_wait(status, headers, body, now=1_000_000.0) == expected


def test_parse_pull_request_reads_every_event_kind() -> None:
    nodes = [
        {
            "__typename": "PullRequestCommit",
            "commit": {
                "committedDate": "2026-10-02T00:00:00Z",
                "author": {"name": "Alice", "user": {"login": "alice"}},
            },
        },
        {
            "__typename": "IssueComment",
            "createdAt": "2026-10-03T00:00:00Z",
            "body": "hi",
            "author": {"__typename": "Bot", "login": "github-actions"},
        },
        {"__typename": "PullRequestReview", "submittedAt": None, "author": None},
        {
            "__typename": "PullRequestReview",
            "submittedAt": "2026-10-04T00:00:00Z",
            "author": {"__typename": "User", "login": "bob"},
        },
        {
            "__typename": "LabeledEvent",
            "createdAt": "2026-10-05T00:00:00Z",
            "actor": {"__typename": "Bot", "login": "stale-bot"},
            "label": {"name": "stale"},
        },
        {"__typename": "ReopenedEvent", "createdAt": "2026-10-06T00:00:00Z", "actor": None},
    ]
    pr = parse_pull_request(
        "app",
        pr_node(
            milestone={"title": "v1"},
            timelineItems={"filteredCount": 250, "nodes": nodes},
        ),
    )
    kinds = [e.kind for e in pr.events]
    assert kinds == [
        EventKind.COMMIT,
        EventKind.COMMENT,
        EventKind.REVIEW,
        EventKind.LABELED,
        EventKind.REOPENED,
    ]
    assert pr.events[1].actor is not None and pr.events[1].actor.is_bot
    assert pr.events[3].label == "stale"
    assert pr.events[4].actor is None
    assert pr.milestone == "v1"
    assert pr.labels == frozenset({"stale"})
    assert pr.events_truncated


def test_pull_requests_are_paginated() -> None:
    cursors: list[str | None] = []

    def handler(request: httpx.Request) -> httpx.Response:
        after = json.loads(request.content)["variables"]["after"]
        cursors.append(after)
        if after is None:
            return httpx.Response(200, json=prs_page([pr_node(1)], next_cursor="c1"))
        return httpx.Response(200, json=prs_page([pr_node(2)]))

    with make_client(handler, []) as client:
        numbers = [pr.number for pr in client.list_open_pull_requests("acme", "app")]
    assert numbers == [1, 2]
    assert cursors == [None, "c1"]


def test_retries_after_rate_limit_and_server_error() -> None:
    responses = iter(
        [
            httpx.Response(429, headers={"retry-after": "5"}),
            httpx.Response(502),
            httpx.Response(200, json=prs_page([])),
        ]
    )
    sleeps: list[float] = []
    with make_client(lambda _: next(responses), sleeps) as client:
        assert list(client.list_open_pull_requests("acme", "app")) == []
    assert sleeps == [5.0, 4.0]


def test_too_long_a_rate_limit_stops_the_run() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(
            403, headers={"x-ratelimit-remaining": "0", "x-ratelimit-reset": "1999999"}
        )

    with make_client(handler, []) as client, pytest.raises(RateLimitError):
        list(client.list_open_pull_requests("acme", "app"))


def test_graphql_errors_raise() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"errors": [{"message": "Could not resolve"}]})

    with make_client(handler, []) as client, pytest.raises(GitHubError, match="Could not resolve"):
        client.list_repos("acme")


def test_low_graphql_budget_waits_for_reset() -> None:
    page = prs_page([])
    page["data"]["rateLimit"] = {"remaining": 10, "resetAt": "1970-01-12T13:47:00Z"}
    sleeps: list[float] = []
    with make_client(lambda _: httpx.Response(200, json=page), sleeps) as client:
        list(client.list_open_pull_requests("acme", "app"))
    assert sleeps == [21.0]


def test_mutations_use_the_rest_endpoints() -> None:
    seen: list[tuple[str, str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content) if request.content else None
        seen.append((request.method, request.url.raw_path.decode(), body))
        if request.method == "DELETE":
            return httpx.Response(404)
        return httpx.Response(200, json={})

    with make_client(handler, []) as client:
        client.post_comment("acme", "app", 7, "hello")
        client.add_label("acme", "app", 7, "stale")
        client.remove_label("acme", "app", 7, "needs review")
        client.close_pull_request("acme", "app", 7)
    assert seen == [
        ("POST", "/repos/acme/app/issues/7/comments", {"body": "hello"}),
        ("POST", "/repos/acme/app/issues/7/labels", {"labels": ["stale"]}),
        ("DELETE", "/repos/acme/app/issues/7/labels/needs%20review", None),
        ("PATCH", "/repos/acme/app/pulls/7", {"state": "closed"}),
    ]


def test_failed_mutation_raises() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(403, text="Resource not accessible by integration")

    with make_client(handler, []) as client, pytest.raises(GitHubError, match="HTTP 403"):
        client.post_comment("acme", "app", 7, "hello")
