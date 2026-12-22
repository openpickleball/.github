# SPDX-License-Identifier: Apache-2.0
"""Run the decisions across the organization and carry them out."""

import logging
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Protocol

from stale_prs.config import Config
from stale_prs.decide import Context, decide
from stale_prs.github import GitHubError
from stale_prs.models import Decision, PullRequest, Repo

log = logging.getLogger(__name__)


class Client(Protocol):
    def list_repos(self, org: str) -> list[Repo]: ...
    def list_open_pull_requests(self, org: str, repo: str) -> Iterable[PullRequest]: ...
    def post_comment(self, org: str, repo: str, number: int, body: str) -> None: ...
    def add_label(self, org: str, repo: str, number: int, label: str) -> None: ...
    def remove_label(self, org: str, repo: str, number: int, label: str) -> None: ...
    def close_pull_request(self, org: str, repo: str, number: int) -> None: ...


class Status(StrEnum):
    DONE = "done"
    DRY_RUN = "dry run"
    DEFERRED = "deferred (action limit reached)"
    FAILED = "failed"


@dataclass(frozen=True)
class Outcome:
    pr: PullRequest
    decision: Decision
    status: Status
    error: str | None = None


@dataclass
class RunReport:
    org: str
    dry_run: bool
    max_actions: int
    repos_scanned: list[str] = field(default_factory=list)
    prs_scanned: int = 0
    outcomes: list[Outcome] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def limit_reached(self) -> bool:
        return any(o.status is Status.DEFERRED for o in self.outcomes)


class RepoNotFoundError(Exception):
    pass


def select_repos(repos: Iterable[Repo], config: Config, only: str | None = None) -> list[str]:
    """Names of the repositories to scan: not archived, not forks, not excluded."""
    eligible = [
        r.name
        for r in repos
        if not r.is_archived and not r.is_fork and not config.is_excluded(r.name)
    ]
    if only is None:
        return eligible
    matches = [name for name in eligible if name.casefold() == only.casefold()]
    if not matches:
        raise RepoNotFoundError(
            f"{config.org}/{only} is not a repository this run can scan "
            "(missing, archived, a fork, excluded in the config, or the App isn't installed on it)"
        )
    return matches


def run(
    config: Config,
    client: Client,
    now: datetime,
    *,
    dry_run: bool,
    only_repo: str | None = None,
    bot_login: str | None = None,
) -> RunReport:
    report = RunReport(org=config.org, dry_run=dry_run, max_actions=config.max_actions_per_run)
    budget = config.max_actions_per_run
    repos = select_repos(client.list_repos(config.org), config, only_repo)

    for repo in repos:
        ctx = Context(config.for_repo(repo), now, config.org, bot_login)
        try:
            prs = list(client.list_open_pull_requests(config.org, repo))
        except GitHubError as exc:
            log.error("%s: couldn't list pull requests: %s", repo, exc)
            report.errors.append(f"{repo}: {exc}")
            continue
        report.repos_scanned.append(repo)
        report.prs_scanned += len(prs)

        for pr in prs:
            decision = decide(pr, ctx)
            log.debug("%s#%d: %s (%s)", repo, pr.number, decision.kind, decision.reason)
            if not decision.changes_something:
                continue
            if budget <= 0:
                log.warning(
                    "%s#%d: would %s, but the action limit is reached",
                    repo,
                    pr.number,
                    decision.kind,
                )
                report.outcomes.append(Outcome(pr, decision, Status.DEFERRED))
                continue
            budget -= 1
            if dry_run:
                log.info(
                    "[dry run] %s#%d: would %s (%s)",
                    repo,
                    pr.number,
                    decision.kind,
                    decision.reason,
                )
                report.outcomes.append(Outcome(pr, decision, Status.DRY_RUN))
                continue
            try:
                apply(client, config.org, pr, decision, ctx.settings.stale_label)
            except GitHubError as exc:
                log.error("%s#%d: %s failed: %s", repo, pr.number, decision.kind, exc)
                report.outcomes.append(Outcome(pr, decision, Status.FAILED, str(exc)))
                report.errors.append(f"{repo}#{pr.number}: {exc}")
                continue
            log.info("%s#%d: %s (%s)", repo, pr.number, decision.kind, decision.reason)
            report.outcomes.append(Outcome(pr, decision, Status.DONE))
    return report


def apply(client: Client, org: str, pr: PullRequest, decision: Decision, label: str) -> None:
    """Carry out a decision. The comment goes first, so a failure after it
    leaves a marker the next run sees, and it won't comment twice."""
    if decision.comment is not None:
        client.post_comment(org, pr.repo, pr.number, decision.comment)
    if decision.add_label:
        client.add_label(org, pr.repo, pr.number, label)
    if decision.remove_label:
        client.remove_label(org, pr.repo, pr.number, label)
    if decision.close:
        client.close_pull_request(org, pr.repo, pr.number)
