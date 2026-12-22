# SPDX-License-Identifier: Apache-2.0
"""Render a run as a Markdown job summary."""

from itertools import groupby

from stale_prs.models import ActionKind
from stale_prs.runner import Outcome, RunReport

_VERB = {
    ActionKind.WARN: "Warned",
    ActionKind.CLOSE: "Closed",
    ActionKind.UNSTALE: "Un-staled",
}


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def render_summary(report: RunReport) -> str:
    mode = "Dry run: nothing was changed" if report.dry_run else "Live run"
    lines = [
        f"# Stale pull requests in {report.org}",
        "",
        f"**{mode}.** Scanned {report.prs_scanned} open pull requests in "
        f"{len(report.repos_scanned)} repositories.",
        "",
    ]
    counts = {kind: 0 for kind in _VERB}
    for outcome in report.outcomes:
        counts[outcome.decision.kind] += 1
    lines.append(" | ".join(f"{_VERB[k]}: {n}" for k, n in counts.items()))
    lines.append("")

    if report.limit_reached:
        lines += [
            f"> The limit of {report.max_actions} actions per run was reached. "
            "The deferred pull requests are handled on the next run.",
            "",
        ]

    if not report.outcomes:
        lines += ["No pull request needed an action.", ""]

    def by_repo(o: Outcome) -> str:
        return o.pr.repo

    for repo, group in groupby(sorted(report.outcomes, key=by_repo), key=by_repo):
        lines += [
            f"## {repo}",
            "",
            "| Pull request | Title | Action | Status | Why |",
            "| --- | --- | --- | --- | --- |",
        ]
        for o in sorted(group, key=lambda o: o.pr.number):
            status = o.status.value if o.error is None else f"{o.status.value}: {o.error}"
            lines.append(
                f"| [#{o.pr.number}]({o.pr.url}) | {_cell(o.pr.title)} | "
                f"{_VERB[o.decision.kind]} | {_cell(status)} | {_cell(o.decision.reason)} |"
            )
        lines.append("")

    if report.errors:
        lines += ["## Errors", ""]
        lines += [f"- {_cell(e)}" for e in report.errors]
        lines.append("")
    return "\n".join(lines)
