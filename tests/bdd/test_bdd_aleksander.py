"""
BDD (Cucumber / Gherkin) Test Suite — Owner: Aleksander Kazmierczak (Student ID: 251544)

Binds the 4 Gherkin scenarios from `features/aleksander_erp_workflows.feature`
(TC-BDD-AK-01 .. TC-BDD-AK-04; 6 total scenario executions including Scenario Outline Examples)
using `pytest-bdd` and the shared step library registered in `tests/bdd/conftest.py`.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from pytest_bdd import scenario

FEATURE_FILE = str(Path(__file__).resolve().parent / "features" / "aleksander_erp_workflows.feature")


@pytest.mark.aleksander
@pytest.mark.bdd
@pytest.mark.happy_path
@scenario(
    FEATURE_FILE,
    "TC-BDD-AK-01 Balanced manual journal entry preserves ledger and reconciliation integrity",
)
def test_tc_bdd_ak_01_balanced_journal_entry_preserves_reconciliation() -> None:
    """
    ID: TC-BDD-AK-01 | SC-GL-01 / SC-REP-01 | P0 (Critical)
    Owner: Aleksander Kazmierczak (251544)
    Feature: tests/bdd/features/aleksander_erp_workflows.feature
    Verifies balanced double-entry posting, trial balance delta, and reconciliation health check.
    """


@pytest.mark.aleksander
@pytest.mark.bdd
@pytest.mark.negative_path
@scenario(
    FEATURE_FILE,
    "TC-BDD-AK-02 Unbalanced manual journal entry is rejected atomically without mutating the ledger",
)
def test_tc_bdd_ak_02_unbalanced_journal_entry_rejected_atomically() -> None:
    """
    ID: TC-BDD-AK-02 | SC-GL-01 | P0 (Critical)
    Owner: Aleksander Kazmierczak (251544)
    Feature: tests/bdd/features/aleksander_erp_workflows.feature
    Verifies HTTP 422 RFC 9457 rejection and transactional rollback for asymmetric journal entries.
    """


@pytest.mark.aleksander
@pytest.mark.bdd
@pytest.mark.happy_path
@scenario(
    FEATURE_FILE,
    "TC-BDD-AK-03 Order-to-Cash sales order lifecycle from draft creation to confirmation",
)
def test_tc_bdd_ak_03_sales_order_draft_to_confirmed_lifecycle() -> None:
    """
    ID: TC-BDD-AK-03 | SC-O2C-01 | P1 (High)
    Owner: Aleksander Kazmierczak (251544)
    Feature: tests/bdd/features/aleksander_erp_workflows.feature
    Verifies end-to-end Sales Order creation (DRAFT) and confirmation (CONFIRMED) with persistence.
    """


@pytest.mark.aleksander
@pytest.mark.bdd
@pytest.mark.negative_path
@scenario(
    FEATURE_FILE,
    "TC-BDD-AK-04 Role-Based Access Control blocks unauthorized roles on restricted endpoints",
)
def test_tc_bdd_ak_04_rbac_blocks_unauthorized_roles_matrix() -> None:
    """
    ID: TC-BDD-AK-04 | SC-IAM-01 | P1 (High)
    Owner: Aleksander Kazmierczak (251544)
    Feature: tests/bdd/features/aleksander_erp_workflows.feature
    Scenario Outline verifying HTTP 403 Forbidden RBAC matrix across GUEST and SALES roles.
    """
