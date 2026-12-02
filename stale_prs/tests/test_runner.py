# SPDX-License-Identifier: Apache-2.0
"""Runner and summary tests with a fake client."""

from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from pathlib import Path

import pytest
from factories import BOT, NOW, comment, labeled, make_pr

from stale_prs.config import Config, parse_config
from stale_prs.decide import WARN_MARKER
from stale_prs.github import GitHubError
from stale_prs.models import Event, PullRequest, Repo
from stale_prs.runner import RepoNotFoundError, Status, run, select_repos
from stale_prs.summary import render_summary


@dataclass
class FakeClient:
    repos: list[Repo]
    prs: dict[str, list[PullRequest]]
    fail_on: set[tuple[str, int]] = field(default_factory=set)
    calls: list[tuple[str, ...]] = field(default_factory=list)

    def list_repos(self, org: str) -> list[Repo]:
        return self.repos

    def list_open_pull_requests(self, org: str, repo: str) -> Iterable[PullRequest]:
        return self.prs.get(repo, [])

    def _call(self, *args: object) -> None:
        if (args[1], args[2]) in self.fail_on:
            raise GitHubError("boom")
        self.calls.append(tuple(str(a) for a in args))

    def post_comment(self, org: str, repo: str, number: int, body: str) -> None:
        self._call("comment", repo, number)

    def add_label(self, org: str, repo: str, number: int, label: str) -> None:
        self._call("add_label", repo, number, label)

    def remove_label(self, org: str, repo: str, number: int, label: str) -> None:
        self._call("remove_label", repo, number, label)

    def close_pull_request(self, org: str, repo: str, number: int) -> None:
        self._call("close", repo, number)


def warning(ago: float) -> Event:
    return comment(ago, BOT, f"warn\n\n{WARN_MARKER}")


STALE = make_pr(number=1, created=60)
CLOSABLE = make_pr(number=2, created=90, labels=("stale",), events=(warning(20), labeled(20)))
REVIVED = make_pr(
    number=3, created=90, labels=("stale",), events=(warning(10), labeled(10), comment(1))
)
FRESH = make_pr(number=4, created=2)
PINNED = make_pr(number=5, created=90, labels=("pinned",))


@pytest.fixture
def config() -> Config:
    return parse_config({"org": "openpickleball", "exclude_repos": ["brand-assets"]})


@pytest.fixture
def client() -> FakeClient:
    return FakeClient(
        repos=[
            Repo("backend"),
            Repo("old", is_archived=True),
            Repo("forked", is_fork=True),
            Repo("brand-assets"),
        ],
        prs={"backend": [STALE, CLOSABLE, REVIVED, FRESH, PINNED]},
    )


def test_select_repos_skips_archived_forks_and_excluded(config: Config, client: FakeClient) -> None:
    assert select_repos(client.repos, config) == ["backend"]
    assert select_repos(client.repos, config, only="Backend") == ["backend"]
    with pytest.raises(RepoNotFoundError):
        select_repos(client.repos, config, only="brand-assets")


def test_live_run_warns_closes_and_unstales(config: Config, client: FakeClient) -> None:
    report = run(config, client, NOW, dry_run=False, bot_login="open-stale-bot")
    assert client.calls == [
        ("comment", "backend", "1"),
        ("add_label", "backend", "1", "stale"),
        ("comment", "backend", "2"),
        ("close", "backend", "2"),
        ("remove_label", "backend", "3", "stale"),
    ]
    assert [o.status for o in report.outcomes] == [Status.DONE] * 3
    assert report.prs_scanned == 5


def test_dry_run_changes_nothing(config: Config, client: FakeClient) -> None:
    report = run(config, client, NOW, dry_run=True)
    assert client.calls == []
    assert [o.status for o in report.outcomes] == [Status.DRY_RUN] * 3


def test_action_limit_defers_the_rest(client: FakeClient) -> None:
    config = parse_config({"org": "openpickleball", "max_actions_per_run": 1})
    report = run(config, client, NOW, dry_run=False)
    assert [o.status for o in report.outcomes] == [Status.DONE, Status.DEFERRED, Status.DEFERRED]
    assert report.limit_reached
    assert len({c[2] for c in client.calls}) == 1


def test_a_failure_is_reported_and_the_run_continues(config: Config, client: FakeClient) -> None:
    client.fail_on = {("backend", 1)}
    report = run(config, client, NOW, dry_run=False)
    assert [o.status for o in report.outcomes] == [Status.FAILED, Status.DONE, Status.DONE]
    assert report.errors == ["backend#1: boom"]


def test_second_run_after_live_run_does_nothing(config: Config) -> None:
    """Simulate the state after the first run and check nothing repeats."""
    after = [
        make_pr(number=1, created=60, labels=("stale",), events=(warning(0), labeled(0))),
        make_pr(number=3, created=90, events=(warning(10), labeled(10), comment(1))),
    ]
    client = FakeClient(repos=[Repo("backend")], prs={"backend": after})
    report = run(config, client, NOW, dry_run=False)
    assert client.calls == []
    assert report.outcomes == []


def test_summary_groups_by_repo(config: Config, client: FakeClient) -> None:
    client.prs["frontend"] = [make_pr(number=9, repo="frontend", created=60)]
    client.repos.append(Repo("frontend"))
    summary = render_summary(run(config, client, NOW, dry_run=True))
    assert "Dry run: nothing was changed" in summary
    assert "Warned: 2 | Closed: 1 | Un-staled: 1" in summary
    assert summary.index("## backend") < summary.index("## frontend")
    assert "| [#2](https://github.com/openpickleball/backend/pull/2) |" in summary


def test_summary_escapes_pipes_in_titles(config: Config) -> None:
    pr = make_pr(number=1, created=60)
    pr = replace(pr, title="a | b")
    client = FakeClient(repos=[Repo("backend")], prs={"backend": [pr]})
    assert "a \\| b" in render_summary(run(config, client, NOW, dry_run=True))


def test_cli_rejects_missing_token(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from stale_prs.__main__ import main

    cfg = tmp_path / "c.yml"
    cfg.write_text("org: acme\n")
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    assert main(["--config", str(cfg)]) == 2
