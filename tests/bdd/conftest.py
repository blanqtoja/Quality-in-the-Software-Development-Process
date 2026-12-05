"""
Shared Pytest-BDD configuration and step-library registration (`tests/bdd/conftest.py`).

Importing `tests.bdd.steps.*` here registers every reusable Given/When/Then step
definition automatically for both `test_bdd_aleksander.py` and `test_bdd_lukasz.py`,
ensuring zero step duplication across the team (DRY).
"""

from __future__ import annotations

from typing import Any, Iterator

import pytest

from tests.bdd.context import BddScenarioContext
from tests.bdd.steps import *  # noqa: F401, F403


def pytest_bdd_apply_tag(tag: str, function: Any) -> bool | None:
    """
    Keeps canonical test-case ID tags (e.g. `@TC-BDD-AK-01`, `@TC-BDD-LM-01`) inside
    Cucumber JSON reports without attaching unregistered pytest marks.
    """
    if tag.upper().startswith("TC-BDD-"):
        return True
    return None


@pytest.fixture
def bdd_context() -> Iterator[BddScenarioContext]:
    """Provides a clean, isolated `BddScenarioContext` per Cucumber scenario."""
    ctx = BddScenarioContext()
    try:
        yield ctx
    finally:
        ctx.close()
