"""
BDD (Cucumber / Gherkin) Test Suite — Owner: Lukasz Murza (Student ID: 251592)

Binds the 3 Gherkin scenarios from `features/lukasz_erp_workflows.feature`
(TC-BDD-LM-01 .. TC-BDD-LM-03; 5 total scenario executions including Scenario Outline Examples)
using `pytest-bdd` and the shared step library registered in `tests/bdd/conftest.py`.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from pytest_bdd import scenario

FEATURE_FILE = str(Path(__file__).resolve().parent / "features" / "lukasz_erp_workflows.feature")


@pytest.mark.lukasz
@pytest.mark.bdd
@pytest.mark.happy_path
@scenario(
    FEATURE_FILE,
    "TC-BDD-LM-01 Warehouse operator creates a draft purchase order",
)
def test_tc_bdd_lm_01_warehouse_creates_draft_purchase_order() -> None:
    """
    ID: TC-BDD-LM-01 | SC-P2P-01 | P1 (High)
    Owner: Lukasz Murza (251592)
    Feature: tests/bdd/features/lukasz_erp_workflows.feature
    Verifies Purchase Order creation in DRAFT status and its persisted supplier and line data.
    """


@pytest.mark.lukasz
@pytest.mark.bdd
@pytest.mark.negative_path
@scenario(
    FEATURE_FILE,
    "TC-BDD-LM-02 Duplicate SKU is rejected and the original item is preserved",
)
def test_tc_bdd_lm_02_duplicate_sku_rejected_original_item_preserved() -> None:
    """
    ID: TC-BDD-LM-02 | SC-ERR-01 | P1 (High)
    Owner: Lukasz Murza (251592)
    Feature: tests/bdd/features/lukasz_erp_workflows.feature
    Verifies HTTP 409 RFC 9457 rejection of a duplicate SKU and the unchanged original item.
    """


@pytest.mark.lukasz
@pytest.mark.bdd
@pytest.mark.negative_path
@scenario(
    FEATURE_FILE,
    "TC-BDD-LM-03 Role-Based Access Control blocks unauthorized roles on restricted endpoints",
)
def test_tc_bdd_lm_03_rbac_blocks_unauthorized_roles_matrix() -> None:
    """
    ID: TC-BDD-LM-03 | SC-IAM-01 | P1 (High)
    Owner: Lukasz Murza (251592)
    Feature: tests/bdd/features/lukasz_erp_workflows.feature
    Scenario Outline verifying HTTP 403 RFC 9457 rejections for three GUEST/SALES role-endpoint pairs.
    """
