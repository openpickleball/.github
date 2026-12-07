# SPDX-License-Identifier: Apache-2.0
from pathlib import Path

import pytest

from stale_prs.config import ConfigError, Settings, load_config, parse_config

REPO_CONFIG = Path(__file__).resolve().parents[2] / "stale-config.yml"


def test_repository_config_loads() -> None:
    config = load_config(REPO_CONFIG)
    assert config.org == "openpickleball"
    assert config.dry_run is True
    assert config.defaults.days_until_stale == 30
    assert config.defaults.days_until_close == 14
    assert "status:blocked" in config.defaults.exempt_labels


def test_minimal_config_uses_defaults_with_dry_run_on() -> None:
    config = parse_config({"org": "acme"})
    assert config.dry_run is True
    assert config.defaults == Settings()


def test_per_repo_override_inherits_top_level_settings() -> None:
    config = parse_config(
        {
            "org": "acme",
            "days_until_stale": 45,
            "repos": {"Backend": {"days_until_close": 7}},
        }
    )
    backend = config.for_repo("backend")
    assert backend.days_until_stale == 45
    assert backend.days_until_close == 7
    assert config.for_repo("frontend").days_until_close == 14


def test_excluded_repos_match_case_insensitively() -> None:
    config = parse_config({"org": "acme", "exclude_repos": ["Brand-Assets"]})
    assert config.is_excluded("brand-assets")
    assert not config.is_excluded("backend")


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        ([], "mapping"),
        ({}, "org"),
        ({"org": "acme", "days_until_stal": 3}, "unknown config keys"),
        ({"org": "acme", "days_until_stale": 0}, "days_until_stale"),
        ({"org": "acme", "days_until_close": "14"}, "days_until_close"),
        ({"org": "acme", "dry_run": "no"}, "dry_run"),
        ({"org": "acme", "max_actions_per_run": -1}, "max_actions_per_run"),
        ({"org": "acme", "exempt_labels": "pinned"}, "exempt_labels"),
        ({"org": "acme", "warning_comment": "hi {name}"}, "unknown placeholder {name}"),
        ({"org": "acme", "close_comment": "hi {"}, "broken placeholder"),
        ({"org": "acme", "repos": {"x": {"dry_run": False}}}, "unknown keys in `repos.x`"),
        ({"org": "acme", "repos": {"x": {"days_until_stale": 0}}}, "repos.x.days_until_stale"),
    ],
)
def test_bad_values_are_rejected(raw: object, message: str) -> None:
    with pytest.raises(ConfigError, match=message.replace("{", r"\{").replace("}", r"\}")):
        parse_config(raw)


def test_literal_braces_are_allowed() -> None:
    config = parse_config({"org": "acme", "warning_comment": "use {{braces}} @{author}"})
    assert "{{braces}}" in config.defaults.warning_comment


def test_missing_file_is_a_config_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="can't read"):
        load_config(tmp_path / "nope.yml")
