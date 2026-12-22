# SPDX-License-Identifier: Apache-2.0
"""Command line entry point.

    GITHUB_TOKEN=... uv run --project stale_prs python -m stale_prs \\
        --config stale-config.yml [--repo NAME] [--dry-run | --live] [--summary PATH]

Without --dry-run or --live, the config's `dry_run` setting decides.
"""

import argparse
import logging
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from stale_prs.config import ConfigError, load_config
from stale_prs.github import GitHubClient, GitHubError
from stale_prs.runner import RepoNotFoundError, run
from stale_prs.summary import render_summary

log = logging.getLogger("stale_prs")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="stale_prs", description=__doc__.splitlines()[0])
    parser.add_argument("--config", type=Path, default=Path("stale-config.yml"))
    parser.add_argument("--repo", help="only this repository (name without the org)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", dest="dry_run", action="store_true", default=None)
    mode.add_argument("--live", dest="dry_run", action="store_false")
    parser.add_argument("--summary", type=Path, help="append the Markdown summary to this file")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(message)s",
    )
    for noisy in ("httpx", "httpcore"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    try:
        config = load_config(args.config)
    except ConfigError as exc:
        log.error("config: %s", exc)
        return 2
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        log.error("set GITHUB_TOKEN to an installation token (or a personal token for a dry run)")
        return 2

    dry_run = config.dry_run if args.dry_run is None else args.dry_run
    bot_login = os.environ.get("STALE_BOT_LOGIN", "").strip() or None
    log.info(
        "%s run on %s%s",
        "Dry" if dry_run else "LIVE",
        config.org,
        f"/{args.repo}" if args.repo else "",
    )

    try:
        with GitHubClient(token) as client:
            report = run(
                config,
                client,
                datetime.now(UTC),
                dry_run=dry_run,
                only_repo=args.repo or None,
                bot_login=bot_login,
            )
    except (GitHubError, RepoNotFoundError) as exc:
        log.error("%s", exc)
        return 1

    summary = render_summary(report)
    if args.summary is not None:
        with args.summary.open("a", encoding="utf-8") as fh:
            fh.write(summary + "\n")
    else:
        sys.stdout.write(summary + "\n")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
