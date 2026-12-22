# SPDX-License-Identifier: Apache-2.0
import pytest
from factories import NOW

from stale_prs.config import Settings
from stale_prs.decide import Context


@pytest.fixture
def settings() -> Settings:
    return Settings()


@pytest.fixture
def ctx(settings: Settings) -> Context:
    return Context(settings=settings, now=NOW, org="openpickleball", bot_login="open-stale-bot")
