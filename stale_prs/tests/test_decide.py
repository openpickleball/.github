# SPDX-License-Identifier: Apache-2.0
from dataclasses import replace

import pytest
from factories import BOT, CI_BOT, REVIEWER, Actor, comment, commit, days_ago, labeled, make_pr

from stale_prs.decide import CLOSE_MARKER, WARN_MARKER, Context, decide, last_activity
from stale_prs.models import ActionKind, Event, EventKind


def warning(ago: float) -> Event:
    return comment(ago, BOT, f"stale warning\n\n{WARN_MARKER}")


def closing(ago: float) -> Event:
    return comment(ago, BOT, f"closing\n\n{CLOSE_MARKER}")


# Becoming stale


def test_recent_activity_is_left_alone(ctx: Context) -> None:
    d = decide(make_pr(events=(commit(10),)), ctx)
    assert d.kind is ActionKind.NONE


def test_inactive_for_stale_days_is_warned(ctx: Context) -> None:
    d = decide(make_pr(events=(comment(30),)), ctx)
    assert d.kind is ActionKind.WARN
    assert d.add_label
    assert d.comment is not None and WARN_MARKER in d.comment
    assert not d.close


def test_one_day_short_of_stale_is_left_alone(ctx: Context) -> None:
    assert decide(make_pr(events=(comment(29.9),)), ctx).kind is ActionKind.NONE


def test_new_pr_with_no_events_uses_creation_date(ctx: Context) -> None:
    assert decide(make_pr(created=5), ctx).kind is ActionKind.NONE
    assert decide(make_pr(created=31), ctx).kind is ActionKind.WARN


def test_warning_fills_in_placeholders(ctx: Context) -> None:
    d = decide(make_pr(created=40), ctx)
    assert d.comment is not None
    assert "@alice" in d.comment
    assert "14 days" in d.comment
    assert "2026-12-16" in d.comment


@pytest.mark.parametrize(
    "event",
    [
        commit(5),
        comment(5),
        Event(EventKind.REVIEW, days_ago(5), REVIEWER),
        Event(EventKind.FORCE_PUSH, days_ago(5), REVIEWER),
        labeled(5, "enhancement", REVIEWER),
        Event(EventKind.UNLABELED, days_ago(5), REVIEWER, label="enhancement"),
        Event(EventKind.REOPENED, days_ago(5), REVIEWER),
    ],
)
def test_each_kind_of_activity_resets_the_timer(ctx: Context, event: Event) -> None:
    assert decide(make_pr(created=90, events=(event,)), ctx).kind is ActionKind.NONE


def test_own_bot_activity_does_not_count(ctx: Context) -> None:
    pr = make_pr(created=90, events=(comment(5, BOT, "a note"),))
    assert decide(pr, ctx).kind is ActionKind.WARN


def test_own_bot_matched_with_bot_suffix(ctx: Context) -> None:
    pr = make_pr(created=90, events=(comment(5, Actor("open-stale-bot[bot]"), "note"),))
    assert decide(pr, ctx).kind is ActionKind.WARN


def test_other_bots_ignored_by_default(ctx: Context) -> None:
    pr = make_pr(created=90, events=(comment(5, CI_BOT),))
    assert decide(pr, ctx).kind is ActionKind.WARN


def test_other_bots_count_when_configured(ctx: Context) -> None:
    ctx = replace(ctx, settings=replace(ctx.settings, ignore_bot_activity=False))
    pr = make_pr(created=90, events=(comment(5, CI_BOT),))
    assert decide(pr, ctx).kind is ActionKind.NONE


def test_ignored_actors_do_not_count(ctx: Context) -> None:
    ctx = replace(ctx, settings=replace(ctx.settings, ignored_actors=("Bob",)))
    pr = make_pr(created=90, events=(comment(5, REVIEWER),))
    assert decide(pr, ctx).kind is ActionKind.WARN


def test_truncated_timeline_errs_toward_keeping_open(ctx: Context) -> None:
    only_bot = tuple(comment(5 - i / 100, CI_BOT) for i in range(3))
    pr = make_pr(created=400, events=only_bot, events_truncated=True)
    assert last_activity(pr, ctx) == days_ago(5)
    assert decide(pr, ctx).kind is ActionKind.NONE


# Idempotency


def test_rerun_after_warning_does_nothing(ctx: Context) -> None:
    pr = make_pr(created=90, labels=("stale",), events=(warning(0), labeled(0)))
    assert decide(pr, ctx).kind is ActionKind.NONE


def test_comment_posted_but_label_failed_only_adds_label(ctx: Context) -> None:
    pr = make_pr(created=90, events=(warning(0),))
    d = decide(pr, ctx)
    assert d.kind is ActionKind.WARN
    assert d.add_label
    assert d.comment is None


def test_label_added_by_hand_gets_a_warning_without_relabel(ctx: Context) -> None:
    pr = make_pr(created=90, labels=("stale",), events=(labeled(20, actor=REVIEWER),))
    d = decide(pr, ctx)
    assert d.kind is ActionKind.WARN
    assert d.comment is not None
    assert not d.add_label


def test_close_comment_posted_but_close_failed_only_closes(ctx: Context) -> None:
    pr = make_pr(created=90, labels=("stale",), events=(warning(15), labeled(15), closing(0)))
    d = decide(pr, ctx)
    assert d.kind is ActionKind.CLOSE
    assert d.close
    assert d.comment is None


# Closing


def test_closes_after_close_days(ctx: Context) -> None:
    pr = make_pr(created=90, labels=("stale",), events=(warning(14), labeled(14)))
    d = decide(pr, ctx)
    assert d.kind is ActionKind.CLOSE
    assert d.close
    assert d.comment is not None and CLOSE_MARKER in d.comment
    assert not d.remove_label


def test_waits_until_close_days_have_passed(ctx: Context) -> None:
    pr = make_pr(created=90, labels=("stale",), events=(warning(13), labeled(13)))
    d = decide(pr, ctx)
    assert d.kind is ActionKind.NONE
    assert "2026-12-03" in d.reason


def test_close_clock_starts_at_the_warning_not_the_label(ctx: Context) -> None:
    pr = make_pr(created=90, labels=("stale",), events=(labeled(30, actor=REVIEWER), warning(2)))
    assert decide(pr, ctx).kind is ActionKind.NONE


def test_bot_activity_while_stale_does_not_block_closing(ctx: Context) -> None:
    events = (warning(20), labeled(20), comment(3, CI_BOT))
    pr = make_pr(created=90, labels=("stale",), events=events)
    assert decide(pr, ctx).kind is ActionKind.CLOSE


# Un-staling


@pytest.mark.parametrize("event", [comment(3), commit(3)])
def test_activity_after_warning_removes_label(ctx: Context, event: Event) -> None:
    pr = make_pr(created=90, labels=("stale",), events=(warning(10), labeled(10), event))
    d = decide(pr, ctx)
    assert d.kind is ActionKind.UNSTALE
    assert d.remove_label
    assert d.comment is None
    assert not d.close


def test_activity_after_close_date_still_unstales(ctx: Context) -> None:
    pr = make_pr(created=90, labels=("stale",), events=(warning(20), labeled(20), comment(1)))
    assert decide(pr, ctx).kind is ActionKind.UNSTALE


def test_label_name_matches_case_insensitively(ctx: Context) -> None:
    pr = make_pr(
        created=90, labels=("Stale",), events=(warning(10), labeled(10, "Stale"), comment(1))
    )
    assert decide(pr, ctx).kind is ActionKind.UNSTALE


def test_reopened_after_close_is_not_closed_again(ctx: Context) -> None:
    reopened = Event(EventKind.REOPENED, days_ago(1), Actor("alice"))
    events = (warning(20), labeled(20), closing(6), reopened)
    pr = make_pr(created=90, labels=("stale",), events=events)
    assert decide(pr, ctx).kind is ActionKind.UNSTALE


# Exemptions


@pytest.mark.parametrize(
    "label", ["pinned", "security", "work-in-progress", "status:blocked", "PINNED"]
)
def test_exempt_labels(ctx: Context, label: str) -> None:
    d = decide(make_pr(created=90, labels=(label,)), ctx)
    assert d.kind is ActionKind.SKIP


def test_exempt_label_on_stale_pr_is_not_touched(ctx: Context) -> None:
    events = (warning(20), labeled(20))
    d = decide(make_pr(created=90, labels=("stale", "pinned"), events=events), ctx)
    assert d.kind is ActionKind.SKIP


def test_drafts_skipped_by_default(ctx: Context) -> None:
    assert decide(make_pr(created=90, is_draft=True), ctx).kind is ActionKind.SKIP


def test_drafts_handled_when_configured(ctx: Context) -> None:
    ctx = replace(ctx, settings=replace(ctx.settings, skip_drafts=False))
    assert decide(make_pr(created=90, is_draft=True), ctx).kind is ActionKind.WARN


@pytest.mark.parametrize("login", ["dependabot", "renovate", "dependabot[bot]", "Renovate[bot]"])
def test_dependency_bots_skipped(ctx: Context, login: str) -> None:
    pr = make_pr(created=90, author=Actor(login, is_bot=True))
    assert decide(pr, ctx).kind is ActionKind.SKIP


def test_dependency_bots_handled_when_configured(ctx: Context) -> None:
    ctx = replace(ctx, settings=replace(ctx.settings, exempt_authors=()))
    pr = make_pr(created=90, author=Actor("dependabot", is_bot=True))
    assert decide(pr, ctx).kind is ActionKind.WARN


def test_milestone_skipped_by_default(ctx: Context) -> None:
    assert decide(make_pr(created=90, milestone="v1.0"), ctx).kind is ActionKind.SKIP


def test_milestone_handled_when_configured(ctx: Context) -> None:
    ctx = replace(ctx, settings=replace(ctx.settings, skip_milestones=False))
    assert decide(make_pr(created=90, milestone="v1.0"), ctx).kind is ActionKind.WARN


def test_ghost_author_is_named_ghost(ctx: Context) -> None:
    d = decide(make_pr(created=90, author=None), ctx)
    assert d.comment is not None and "@ghost" in d.comment
