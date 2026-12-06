"""
Reusable Gherkin step definitions for Sales (Order-to-Cash) and Purchasing (Procure-to-Pay).

Provides clean lifecycle steps for creating, confirming, and verifying Sales Orders and
Purchase Orders via REST API — ready for reuse by both Aleksander and Lukasz.
"""

from __future__ import annotations

from decimal import Decimal

from pytest_bdd import parsers, then, when

from tests.assertions import assert_decimal_equal, assert_valid_model
from tests.bdd.context import BddScenarioContext
from tests.factories import TestDataFactory
from tests.models import PurchaseOrderResponseModel, SalesOrderResponseModel


@when(
    parsers.parse(
        'the sales representative creates a sales order for quantity "{qty}" at unit price "{price}"'
    )
)
def when_create_sales_order(
    qty: str,
    price: str,
    data_factory: type[TestDataFactory],
    bdd_context: BddScenarioContext,
) -> None:
    """Creates a DRAFT sales order using the scenario's seeded partner and item."""
    client = bdd_context.require_client()
    assert bdd_context.created_partner is not None, "Seed a partner before creating a sales order"
    assert bdd_context.created_item is not None, "Seed an item before creating a sales order"

    payload = data_factory.sales_order_payload(
        partner_id=bdd_context.created_partner.id,
        item_id=bdd_context.created_item.id,
        qty_ordered=Decimal(qty),
        unit_price=Decimal(price),
    )
    resp = client.post("/api/sales/sales-orders", json=payload)
    bdd_context.last_response = resp
    if resp.status_code == 201:
        bdd_context.created_sales_order = assert_valid_model(
            resp, SalesOrderResponseModel, expected_status=201
        )


@when("the sales representative confirms the created sales order")
def when_confirm_sales_order(bdd_context: BddScenarioContext) -> None:
    """Transitions the scenario's created sales order from DRAFT to CONFIRMED."""
    client = bdd_context.require_client()
    assert bdd_context.created_sales_order is not None, "No sales order created in scenario"
    so_id = bdd_context.created_sales_order.id
    resp = client.post(f"/api/sales/sales-orders/{so_id}/confirm")
    bdd_context.last_response = resp
    if resp.status_code == 200:
        bdd_context.created_sales_order = assert_valid_model(
            resp, SalesOrderResponseModel, expected_status=200
        )


@when(
    parsers.parse(
        'the warehouse operator creates a purchase order for quantity "{qty}" at unit price "{price}"'
    )
)
def when_create_purchase_order(
    qty: str,
    price: str,
    data_factory: type[TestDataFactory],
    bdd_context: BddScenarioContext,
) -> None:
    """Creates a DRAFT purchase order using the scenario's seeded partner and item."""
    client = bdd_context.require_client()
    assert bdd_context.created_partner is not None, "Seed a partner before creating a purchase order"
    assert bdd_context.created_item is not None, "Seed an item before creating a purchase order"

    payload = data_factory.purchase_order_payload(
        partner_id=bdd_context.created_partner.id,
        item_id=bdd_context.created_item.id,
        qty_ordered=Decimal(qty),
        unit_price=Decimal(price),
    )
    resp = client.post("/api/purchasing/purchase-orders", json=payload)
    bdd_context.last_response = resp
    if resp.status_code == 201:
        bdd_context.created_purchase_order = assert_valid_model(
            resp, PurchaseOrderResponseModel, expected_status=201
        )


@then(parsers.parse('the sales order has status "{expected_status}"'))
def then_sales_order_has_status(
    expected_status: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Asserts the current sales order DTO status."""
    assert bdd_context.created_sales_order is not None, "No sales order stored in scenario context"
    assert bdd_context.created_sales_order.status == expected_status
    assert bdd_context.created_sales_order.soNumber.startswith("SO-")


@then(
    parsers.parse(
        'retrieving the sales order by ID confirms status "{expected_status}" and ordered quantity "{expected_qty}"'
    )
)
def then_fetch_sales_order_confirms_state(
    expected_status: str,
    expected_qty: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Performs GET /api/sales/sales-orders/{id} to confirm persisted state and Decimal quantity."""
    client = bdd_context.require_client()
    assert bdd_context.created_sales_order is not None
    resp = client.get(f"/api/sales/sales-orders/{bdd_context.created_sales_order.id}")
    fetched = assert_valid_model(resp, SalesOrderResponseModel, expected_status=200)
    assert fetched.status == expected_status
    assert len(fetched.lines) == 1
    assert_decimal_equal(fetched.lines[0].qtyOrdered, expected_qty, label="so.lines[0].qtyOrdered")


@then(
    parsers.parse('the purchase order has status "{expected_status}" and references the seeded supplier')
)
def then_purchase_order_has_status_and_supplier(
    expected_status: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Asserts the created purchase order DTO status and its supplier reference."""
    assert bdd_context.created_purchase_order is not None, "No purchase order stored in scenario context"
    assert bdd_context.created_partner is not None, "No supplier stored in scenario context"
    assert bdd_context.created_purchase_order.status == expected_status
    assert bdd_context.created_purchase_order.partnerId == bdd_context.created_partner.id


@then(
    parsers.parse(
        'retrieving the purchase order by ID confirms status "{expected_status}", the seeded supplier, '
        'and a single line for the seeded item with quantity "{expected_qty}" at unit price "{expected_price}"'
    )
)
def then_fetch_purchase_order_confirms_state(
    expected_status: str,
    expected_qty: str,
    expected_price: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Performs GET /api/purchasing/purchase-orders/{id} to confirm the persisted header and line."""
    client = bdd_context.require_client()
    created = bdd_context.created_purchase_order
    assert created is not None, "No purchase order stored in scenario context"
    assert bdd_context.created_partner is not None, "No supplier stored in scenario context"
    assert bdd_context.created_item is not None, "No item stored in scenario context"

    resp = client.get(f"/api/purchasing/purchase-orders/{created.id}")
    fetched = assert_valid_model(resp, PurchaseOrderResponseModel, expected_status=200)
    assert fetched.id == created.id
    assert fetched.status == expected_status
    assert fetched.partnerId == bdd_context.created_partner.id
    assert len(fetched.lines) == 1
    line = fetched.lines[0]
    assert line.itemId == bdd_context.created_item.id
    assert_decimal_equal(line.qtyOrdered, expected_qty, label="po.lines[0].qtyOrdered")
    assert_decimal_equal(line.unitPrice, expected_price, label="po.lines[0].unitPrice")
