"""
BDD (Cucumber / Gherkin) Test Suite — Owner: Lukasz Murza (Student ID: 251592)

Ready-to-use module for the second team member to implement at least 3 Cucumber/Gherkin
scenarios (TC-BDD-LM-01 .. TC-BDD-LM-03+) in `features/lukasz_erp_workflows.feature`.

All reusable Given/When/Then steps from `tests/bdd/steps/` and the typed `bdd_context`
fixture are automatically registered via `tests/bdd/conftest.py`.

Example binding (uncomment after adding the scenario to `features/lukasz_erp_workflows.feature`):

    @pytest.mark.lukasz
    @pytest.mark.bdd
    @pytest.mark.happy_path
    @scenario(
        FEATURE_FILE,
        "TC-BDD-LM-01 Warehouse operator creates a draft purchase order",
    )
    def test_tc_bdd_lm_01_warehouse_creates_purchase_order() -> None:
        \"\"\"TC-BDD-LM-01 | SC-P2P-01 | P1 | Warehouse operator creates a draft PO.\"\"\"
"""

from __future__ import annotations

from pathlib import Path

import pytest  # noqa: F401
from pytest_bdd import given, parsers, scenario, then, when  # noqa: F401

from tests.bdd.context import BddScenarioContext  # noqa: F401

FEATURE_FILE = str(Path(__file__).resolve().parent / "features" / "lukasz_erp_workflows.feature")
