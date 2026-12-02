# SPDX-License-Identifier: Apache-2.0
"""Decide what to do with one pull request. Pure functions, no I/O.

The rules:
- Last activity is the latest commit, force push, comment, review, label
  change, reopen, or ready-for-review on the pull request, or its creation
  if there's none. It leaves out this bot's own activity, other bots'
  activity when `ignore_bot_activity` is on, `ignored_actors`, the bot's
  marked comments, and the `stale` label being added (by anyone), so
  marking a pull request stale doesn't count as activity on it.
- No stale label, inactive for `days_until_stale` days: warn (comment, then
  label).
- Stale label, and activity since it was marked: remove the label.
- Stale label, warned at least `days_until_close` days ago with no activity
  since: comment, then close. The close clock starts at the warning comment,
  so an author always gets the full notice.

Comments carry a hidden marker, so a rerun after a partial failure finishes
the job instead of posting a second comment.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta

from stale_prs.config import Settings
from stale_prs.models import ActionKind, Actor, Decision, Event, EventKind, PullRequest

WARN_MARKER = "<!-- stale-prs:warn -->"
CLOSE_MARKER = "<!-- stale-prs:close -->"


def normalize_login(login: str) -> str:
    login = login.strip().casefold()
    return login.removesuffix("[bot]")


@dataclass(frozen=True)
class Context:
    settings: Settings
    now: datetime
    org: str
    # The bot's own login, if known. Its activity never counts.
    bot_login: str | None = None


def exemption(pr: PullRequest, settings: Settings) -> str | None:
    """Why this pull request must be left alone, or None."""
    if settings.skip_drafts and pr.is_draft:
        return "draft"
    exempt = {label.casefold() for label in settings.exempt_labels}
    for label in sorted(pr.labels):
        if label.casefold() in exempt:
            return f"exempt label `{label}`"
    if pr.author is not None:
        authors = {normalize_login(a) for a in settings.exempt_authors}
        if normalize_login(pr.author.login) in authors:
            return f"opened by {pr.author.login}"
    if settings.skip_milestones and pr.milestone is not None:
        return f"in milestone `{pr.milestone}`"
    return None


def _is_marker_comment(event: Event) -> bool:
    return event.kind is EventKind.COMMENT and (
        WARN_MARKER in event.body or CLOSE_MARKER in event.body
    )


def _is_stale_labeled(event: Event, settings: Settings) -> bool:
    return (
        event.kind is EventKind.LABELED
        and event.label is not None
        and event.label.casefold() == settings.stale_label.casefold()
    )


def _ignored_actor(actor: Actor | None, ctx: Context) -> bool:
    if actor is None:
        # A deleted account shows as no actor. Count what it did.
        return False
    login = normalize_login(actor.login)
    if ctx.bot_login is not None and login == normalize_login(ctx.bot_login):
        return True
    if ctx.settings.ignore_bot_activity and (actor.is_bot or actor.login.endswith("[bot]")):
        return True
    return login in {normalize_login(a) for a in ctx.settings.ignored_actors}


def counts_as_activity(event: Event, ctx: Context) -> bool:
    if _is_marker_comment(event) or _is_stale_labeled(event, ctx.settings):
        return False
    return not _ignored_actor(event.actor, ctx)


def last_activity(pr: PullRequest, ctx: Context) -> datetime:
    times = [e.at for e in pr.events if counts_as_activity(e, ctx)]
    if times:
        return max(pr.created_at, *times)
    if pr.events_truncated and pr.events:
        # Activity happened before the window we fetched. Assume it was just
        # before the window: that errs toward leaving the pull request open.
        return max(pr.created_at, min(e.at for e in pr.events))
    return pr.created_at


def _latest(events: list[datetime]) -> datetime | None:
    return max(events) if events else None


def render(template: str, pr: PullRequest, ctx: Context, marker: str) -> str:
    s = ctx.settings
    values = {
        "author": pr.author.login if pr.author else "ghost",
        "days_until_stale": s.days_until_stale,
        "days_until_close": s.days_until_close,
        "close_date": (ctx.now + timedelta(days=s.days_until_close)).date().isoformat(),
        "stale_label": s.stale_label,
        "org": ctx.org,
        "repo": pr.repo,
        "number": pr.number,
    }
    return f"{template.format_map(values)}\n\n{marker}"


def decide(pr: PullRequest, ctx: Context) -> Decision:
    s = ctx.settings
    reason = exemption(pr, s)
    if reason is not None:
        return Decision(ActionKind.SKIP, reason)

    active_at = last_activity(pr, ctx)
    has_label = any(label.casefold() == s.stale_label.casefold() for label in pr.labels)

    def marked(marker: str) -> list[datetime]:
        return [
            e.at
            for e in pr.events
            if e.kind is EventKind.COMMENT and marker in e.body and e.at >= active_at
        ]

    warned_at = _latest(marked(WARN_MARKER))
    labeled_at = _latest([e.at for e in pr.events if _is_stale_labeled(e, s) and e.at >= active_at])

    if has_label:
        if warned_at is None and labeled_at is None:
            return Decision(
                ActionKind.UNSTALE,
                f"activity on {active_at.date().isoformat()} since it was marked stale",
                remove_label=True,
            )
        if warned_at is None:
            # Labelled by hand, or a run stopped before its comment. Warn now,
            # and the close clock starts from this comment.
            return Decision(
                ActionKind.WARN,
                "marked stale without a warning comment",
                comment=render(s.warning_comment, pr, ctx, WARN_MARKER),
            )
        close_at = warned_at + timedelta(days=s.days_until_close)
        if ctx.now >= close_at:
            already_said = bool(marked(CLOSE_MARKER))
            return Decision(
                ActionKind.CLOSE,
                f"no activity since the warning on {warned_at.date().isoformat()}",
                comment=None if already_said else render(s.close_comment, pr, ctx, CLOSE_MARKER),
                close=True,
            )
        return Decision(ActionKind.NONE, f"stale, closes on or after {close_at.date().isoformat()}")

    idle_days = (ctx.now - active_at).days
    if ctx.now - active_at >= timedelta(days=s.days_until_stale):
        return Decision(
            ActionKind.WARN,
            f"no activity for {idle_days} days",
            comment=None if warned_at else render(s.warning_comment, pr, ctx, WARN_MARKER),
            add_label=True,
        )
    return Decision(ActionKind.NONE, f"active {idle_days} days ago")
