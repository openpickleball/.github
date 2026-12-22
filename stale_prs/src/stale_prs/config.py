# SPDX-License-Identifier: Apache-2.0
"""Load and validate `stale-config.yml`.

Pull request settings sit at the top level of the file and apply to every
repository. A repository can override any of them under `repos.<name>`.
The run settings (`org`, `dry_run`, `max_actions_per_run`, `exclude_repos`)
apply to the whole run and can't be overridden per repository.
"""

import string
from dataclasses import dataclass, field, fields, replace
from pathlib import Path
from typing import Any

import yaml

PLACEHOLDERS = frozenset(
    {
        "author",
        "days_until_stale",
        "days_until_close",
        "close_date",
        "stale_label",
        "org",
        "repo",
        "number",
    }
)


class ConfigError(Exception):
    """The config file is missing, unreadable, or has a bad value."""


@dataclass(frozen=True)
class Settings:
    """Settings for the pull requests in one repository."""

    days_until_stale: int = 30
    days_until_close: int = 14
    stale_label: str = "stale"
    exempt_labels: tuple[str, ...] = ("pinned", "security", "work-in-progress", "status:blocked")
    skip_drafts: bool = True
    skip_milestones: bool = True
    exempt_authors: tuple[str, ...] = ("dependabot", "renovate")
    ignore_bot_activity: bool = True
    ignored_actors: tuple[str, ...] = ()
    warning_comment: str = (
        "Thanks for this pull request, @{author}. It has had no activity for "
        "{days_until_stale} days, so it is now marked `{stale_label}`.\n\n"
        "If nothing happens in the next {days_until_close} days, it will be closed "
        "on {close_date}. Any comment or push keeps it open."
    )
    close_comment: str = (
        "Thanks again for this pull request, @{author}. It had no activity for "
        "{days_until_close} days after it was marked `{stale_label}`, so it is now closed. "
        "The branch has not been deleted, and you can reopen it at any time."
    )


@dataclass(frozen=True)
class Config:
    org: str
    dry_run: bool = True
    max_actions_per_run: int = 25
    exclude_repos: frozenset[str] = frozenset()
    defaults: Settings = field(default_factory=Settings)
    overrides: dict[str, Settings] = field(default_factory=dict)

    def for_repo(self, repo: str) -> Settings:
        return self.overrides.get(repo.casefold(), self.defaults)

    def is_excluded(self, repo: str) -> bool:
        return repo.casefold() in self.exclude_repos


_RUN_KEYS = frozenset({"org", "dry_run", "max_actions_per_run", "exclude_repos", "repos"})
_SETTING_FIELDS = {f.name: f for f in fields(Settings)}


def load_config(path: Path) -> Config:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ConfigError(f"can't read {path}: {exc}") from exc
    except yaml.YAMLError as exc:
        raise ConfigError(f"{path} is not valid YAML: {exc}") from exc
    return parse_config(raw)


def parse_config(raw: object) -> Config:
    if not isinstance(raw, dict):
        raise ConfigError("the config must be a mapping")
    unknown = set(raw) - _RUN_KEYS - set(_SETTING_FIELDS)
    if unknown:
        raise ConfigError(f"unknown config keys: {', '.join(sorted(map(str, unknown)))}")

    org = raw.get("org")
    if not isinstance(org, str) or not org.strip():
        raise ConfigError("`org` must be the organization's login")
    dry_run = _check_bool(raw.get("dry_run", True), "dry_run")
    max_actions = raw.get("max_actions_per_run", 25)
    if not isinstance(max_actions, int) or isinstance(max_actions, bool) or max_actions < 0:
        raise ConfigError("`max_actions_per_run` must be a whole number, 0 or more")
    exclude = _check_str_list(raw.get("exclude_repos", []), "exclude_repos")

    defaults = _apply_settings(Settings(), {k: v for k, v in raw.items() if k in _SETTING_FIELDS})

    repos = raw.get("repos") or {}
    if not isinstance(repos, dict):
        raise ConfigError("`repos` must map repository names to settings")
    overrides: dict[str, Settings] = {}
    for name, values in repos.items():
        where = f"repos.{name}"
        if not isinstance(values, dict):
            raise ConfigError(f"`{where}` must be a mapping of settings")
        bad = set(values) - set(_SETTING_FIELDS)
        if bad:
            raise ConfigError(f"unknown keys in `{where}`: {', '.join(sorted(map(str, bad)))}")
        overrides[str(name).casefold()] = _apply_settings(defaults, values, where)

    return Config(
        org=org.strip(),
        dry_run=dry_run,
        max_actions_per_run=max_actions,
        exclude_repos=frozenset(name.casefold() for name in exclude),
        defaults=defaults,
        overrides=overrides,
    )


def _apply_settings(base: Settings, values: dict[str, Any], where: str = "") -> Settings:
    changes: dict[str, Any] = {}
    for key, value in values.items():
        name = f"{where}.{key}" if where else key
        match key:
            case "days_until_stale" | "days_until_close":
                if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                    raise ConfigError(f"`{name}` must be a whole number of days, 1 or more")
                changes[key] = value
            case "stale_label":
                if not isinstance(value, str) or not value.strip():
                    raise ConfigError(f"`{name}` must be a label name")
                changes[key] = value.strip()
            case "skip_drafts" | "skip_milestones" | "ignore_bot_activity":
                changes[key] = _check_bool(value, name)
            case "exempt_labels" | "exempt_authors" | "ignored_actors":
                changes[key] = _check_str_list(value, name)
            case "warning_comment" | "close_comment":
                if not isinstance(value, str) or not value.strip():
                    raise ConfigError(f"`{name}` must be a non-empty comment template")
                _check_template(value, name)
                changes[key] = value.strip()
    return replace(base, **changes)


def _check_bool(value: object, name: str) -> bool:
    if not isinstance(value, bool):
        raise ConfigError(f"`{name}` must be true or false")
    return value


def _check_str_list(value: object, name: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list) or not all(isinstance(v, str) and v.strip() for v in value):
        raise ConfigError(f"`{name}` must be a list of names")
    return tuple(v.strip() for v in value)


def _check_template(template: str, name: str) -> None:
    try:
        parsed = list(string.Formatter().parse(template))
    except ValueError as exc:
        raise ConfigError(f"`{name}` has a broken placeholder: {exc}") from exc
    for _, field_name, _, _ in parsed:
        if field_name is not None and field_name not in PLACEHOLDERS:
            allowed = ", ".join(f"{{{p}}}" for p in sorted(PLACEHOLDERS))
            raise ConfigError(
                f"`{name}` uses unknown placeholder {{{field_name}}}. Allowed: {allowed}. "
                "Write {{ and }} for literal braces."
            )
