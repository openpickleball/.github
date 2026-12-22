# SPDX-License-Identifier: Apache-2.0
"""A small GitHub API client: GraphQL for reading, REST for changes.

Reads use one GraphQL query per page of pull requests, which brings each
pull request's labels, milestone, and recent timeline in the same call.
Every request retries on network errors and 5xx responses, waits out
primary and secondary rate limits, and pauses between changes as GitHub
asks of content-creating requests.
"""

import logging
import time
from collections.abc import Callable, Iterator, Mapping
from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote

import httpx

from stale_prs.models import Actor, Event, EventKind, PullRequest, Repo

log = logging.getLogger(__name__)

API_URL = "https://api.github.com"
TIMELINE_WINDOW = 100
PR_PAGE_SIZE = 20
MAX_ATTEMPTS = 5
# Give up rather than sleep longer than this for one rate limit.
MAX_RATE_LIMIT_WAIT = 15 * 60
# Start pausing once the GraphQL budget drops below this many points.
GRAPHQL_RESERVE = 50
# GitHub asks for at least a second between content-creating requests.
MUTATION_GAP = 1.0


class GitHubError(Exception):
    """A request failed and retrying didn't help."""


class RateLimitError(GitHubError):
    """The rate limit resets too far in the future to wait for."""


def rate_limit_wait(status: int, headers: Mapping[str, str], body: str, now: float) -> float | None:
    """Seconds to wait before retrying, or None if this isn't a rate limit."""
    if status not in (403, 429):
        return None
    retry_after = headers.get("retry-after")
    if retry_after is not None:
        try:
            return max(1.0, float(retry_after))
        except ValueError:
            return 60.0
    if headers.get("x-ratelimit-remaining") == "0":
        try:
            reset = float(headers.get("x-ratelimit-reset", ""))
        except ValueError:
            return 60.0
        return max(1.0, reset - now + 1)
    if "rate limit" in body.lower():
        return 60.0
    return None


def backoff(attempt: int) -> float:
    return float(min(2**attempt, 60))


_ACTOR = "{ __typename login }"
PRS_QUERY = f"""
query($owner: String!, $name: String!, $after: String) {{
  rateLimit {{ remaining resetAt }}
  repository(owner: $owner, name: $name) {{
    pullRequests(states: OPEN, first: {PR_PAGE_SIZE}, after: $after,
                 orderBy: {{field: CREATED_AT, direction: ASC}}) {{
      pageInfo {{ hasNextPage endCursor }}
      nodes {{
        number title url isDraft createdAt
        author {_ACTOR}
        milestone {{ title }}
        labels(first: 100) {{ nodes {{ name }} }}
        timelineItems(last: {TIMELINE_WINDOW}, itemTypes: [
          PULL_REQUEST_COMMIT, HEAD_REF_FORCE_PUSHED_EVENT, ISSUE_COMMENT,
          PULL_REQUEST_REVIEW, LABELED_EVENT, UNLABELED_EVENT, REOPENED_EVENT,
          READY_FOR_REVIEW_EVENT]) {{
          filteredCount
          nodes {{
            __typename
            ... on PullRequestCommit {{
              commit {{ committedDate author {{ name user {{ login }} }} }}
            }}
            ... on HeadRefForcePushedEvent {{ createdAt actor {_ACTOR} }}
            ... on IssueComment {{ createdAt body author {_ACTOR} }}
            ... on PullRequestReview {{ submittedAt author {_ACTOR} }}
            ... on LabeledEvent {{ createdAt actor {_ACTOR} label {{ name }} }}
            ... on UnlabeledEvent {{ createdAt actor {_ACTOR} label {{ name }} }}
            ... on ReopenedEvent {{ createdAt actor {_ACTOR} }}
            ... on ReadyForReviewEvent {{ createdAt actor {_ACTOR} }}
          }}
        }}
      }}
    }}
  }}
}}
"""

REPOS_QUERY = """
query($org: String!, $after: String) {
  rateLimit { remaining resetAt }
  organization(login: $org) {
    repositories(first: 100, after: $after, orderBy: {field: NAME, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes { name isArchived isFork }
    }
  }
}
"""


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def _actor(raw: dict[str, Any] | None) -> Actor | None:
    if not raw or not raw.get("login"):
        return None
    return Actor(login=raw["login"], is_bot=raw.get("__typename") == "Bot")


_SIMPLE_EVENTS = {
    "HeadRefForcePushedEvent": EventKind.FORCE_PUSH,
    "ReopenedEvent": EventKind.REOPENED,
    "ReadyForReviewEvent": EventKind.READY_FOR_REVIEW,
}


def parse_event(node: dict[str, Any]) -> Event | None:
    match node.get("__typename"):
        case "PullRequestCommit":
            commit = node["commit"]
            author = commit.get("author") or {}
            user = author.get("user")
            name = author.get("name") or ""
            actor = (
                Actor(user["login"], is_bot=user["login"].endswith("[bot]"))
                if user
                else Actor(name, is_bot=name.endswith("[bot]"))
                if name
                else None
            )
            return Event(EventKind.COMMIT, parse_time(commit["committedDate"]), actor)
        case "IssueComment":
            return Event(
                EventKind.COMMENT,
                parse_time(node["createdAt"]),
                _actor(node.get("author")),
                body=node.get("body") or "",
            )
        case "PullRequestReview":
            if not node.get("submittedAt"):
                return None  # a pending review only its author can see
            return Event(
                EventKind.REVIEW, parse_time(node["submittedAt"]), _actor(node.get("author"))
            )
        case "LabeledEvent" | "UnlabeledEvent" as typename:
            kind = EventKind.LABELED if typename == "LabeledEvent" else EventKind.UNLABELED
            label = (node.get("label") or {}).get("name")
            return Event(
                kind, parse_time(node["createdAt"]), _actor(node.get("actor")), label=label
            )
        case typename if typename in _SIMPLE_EVENTS:
            return Event(
                _SIMPLE_EVENTS[typename], parse_time(node["createdAt"]), _actor(node.get("actor"))
            )
    return None


def parse_pull_request(repo: str, node: dict[str, Any]) -> PullRequest:
    timeline = node.get("timelineItems") or {}
    nodes = timeline.get("nodes") or []
    events = tuple(e for e in (parse_event(n) for n in nodes if n) if e is not None)
    return PullRequest(
        repo=repo,
        number=node["number"],
        title=node["title"],
        url=node["url"],
        author=_actor(node.get("author")),
        created_at=parse_time(node["createdAt"]),
        is_draft=bool(node.get("isDraft")),
        labels=frozenset(n["name"] for n in (node.get("labels") or {}).get("nodes") or []),
        milestone=(node.get("milestone") or {}).get("title"),
        events=events,
        events_truncated=(timeline.get("filteredCount") or 0) > len(nodes),
    )


class GitHubClient:
    def __init__(
        self,
        token: str,
        *,
        base_url: str = API_URL,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self._http = httpx.Client(
            base_url=base_url,
            transport=transport,
            timeout=30.0,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "stale-prs",
            },
        )
        self._sleep = sleep
        self._clock = clock
        self._last_mutation: float | None = None

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "GitHubClient":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _wait(self, seconds: float, why: str) -> None:
        if seconds > MAX_RATE_LIMIT_WAIT:
            raise RateLimitError(f"{why}: resets in {seconds:.0f}s, too long to wait")
        log.warning("%s, waiting %.0fs", why, seconds)
        self._sleep(seconds)

    def _request(self, method: str, path: str, json: object = None) -> httpx.Response:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            last = attempt == MAX_ATTEMPTS
            try:
                resp = self._http.request(method, path, json=json)
            except httpx.TransportError as exc:
                if last:
                    raise GitHubError(f"{method} {path}: {exc}") from exc
                log.warning("%s %s failed (%s), retrying", method, path, exc)
                self._sleep(backoff(attempt))
                continue
            wait = rate_limit_wait(resp.status_code, resp.headers, resp.text, self._clock())
            if wait is not None and not last:
                self._wait(wait, f"rate limited on {method} {path}")
                continue
            if resp.status_code >= 500 and not last:
                log.warning("%s %s returned %s, retrying", method, path, resp.status_code)
                self._sleep(backoff(attempt))
                continue
            return resp
        raise AssertionError("unreachable")

    def _check(self, resp: httpx.Response, what: str, ok: tuple[int, ...] = ()) -> None:
        if resp.is_success or resp.status_code in ok:
            return
        raise GitHubError(f"{what}: HTTP {resp.status_code}: {resp.text[:300]}")

    def graphql(self, query: str, variables: dict[str, Any]) -> dict[str, Any]:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            resp = self._request("POST", "/graphql", json={"query": query, "variables": variables})
            self._check(resp, "GraphQL query")
            payload = resp.json()
            errors = payload.get("errors") or []
            if any(e.get("type") == "RATE_LIMITED" for e in errors) and attempt < MAX_ATTEMPTS:
                self._wait(60.0 * attempt, "GraphQL rate limited")
                continue
            if errors:
                messages = "; ".join(str(e.get("message")) for e in errors)
                raise GitHubError(f"GraphQL errors: {messages}")
            data: dict[str, Any] = payload["data"]
            self._respect_budget(data.get("rateLimit"))
            return data
        raise GitHubError("GraphQL query still rate limited after retries")

    def _respect_budget(self, rate: dict[str, Any] | None) -> None:
        if not rate or rate.get("remaining", GRAPHQL_RESERVE) >= GRAPHQL_RESERVE:
            return
        reset = parse_time(rate["resetAt"]).timestamp()
        self._wait(max(1.0, reset - self._clock() + 1), "GraphQL budget nearly spent")

    def list_repos(self, org: str) -> list[Repo]:
        repos: list[Repo] = []
        after: str | None = None
        while True:
            data = self.graphql(REPOS_QUERY, {"org": org, "after": after})
            if data.get("organization") is None:
                raise GitHubError(f"organization {org} not found or not visible to this token")
            conn = data["organization"]["repositories"]
            repos.extend(
                Repo(n["name"], is_archived=n["isArchived"], is_fork=n["isFork"])
                for n in conn["nodes"]
            )
            if not conn["pageInfo"]["hasNextPage"]:
                return repos
            after = conn["pageInfo"]["endCursor"]

    def list_open_pull_requests(self, org: str, repo: str) -> Iterator[PullRequest]:
        after: str | None = None
        while True:
            data = self.graphql(PRS_QUERY, {"owner": org, "name": repo, "after": after})
            if data.get("repository") is None:
                raise GitHubError(f"repository {org}/{repo} not found or not visible to this token")
            conn = data["repository"]["pullRequests"]
            for node in conn["nodes"]:
                yield parse_pull_request(repo, node)
            if not conn["pageInfo"]["hasNextPage"]:
                return
            after = conn["pageInfo"]["endCursor"]

    def _mutate(
        self, method: str, path: str, json: object, what: str, ok: tuple[int, ...] = ()
    ) -> None:
        if self._last_mutation is not None:
            gap = MUTATION_GAP - (time.monotonic() - self._last_mutation)
            if gap > 0:
                self._sleep(gap)
        try:
            self._check(self._request(method, path, json=json), what, ok)
        finally:
            self._last_mutation = time.monotonic()

    def post_comment(self, org: str, repo: str, number: int, body: str) -> None:
        self._mutate(
            "POST",
            f"/repos/{org}/{repo}/issues/{number}/comments",
            {"body": body},
            f"comment on {repo}#{number}",
        )

    def add_label(self, org: str, repo: str, number: int, label: str) -> None:
        # Creates the label in the repository if it doesn't exist yet.
        self._mutate(
            "POST",
            f"/repos/{org}/{repo}/issues/{number}/labels",
            {"labels": [label]},
            f"label {repo}#{number}",
        )

    def remove_label(self, org: str, repo: str, number: int, label: str) -> None:
        # 404 means the label is already gone, which is the goal.
        self._mutate(
            "DELETE",
            f"/repos/{org}/{repo}/issues/{number}/labels/{quote(label, safe='')}",
            None,
            f"unlabel {repo}#{number}",
            ok=(404,),
        )

    def close_pull_request(self, org: str, repo: str, number: int) -> None:
        self._mutate(
            "PATCH",
            f"/repos/{org}/{repo}/pulls/{number}",
            {"state": "closed"},
            f"close {repo}#{number}",
        )
