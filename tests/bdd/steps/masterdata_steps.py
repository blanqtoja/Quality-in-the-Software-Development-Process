"""
Reusable Gherkin step definitions for Master Data (Items, Business Partners, Warehouses).

Covers both REST API setup/verification and Playwright UI interactions via `MasterDataPage`.
"""

from __future__ import annotations

from pytest_bdd import given, parsers, then, when

from tests.assertions import assert_valid_model
from tests.bdd.context import BddScenarioContext
from tests.client import ErpApiClient
from tests.factories import TestDataFactory
from tests.models import ItemResponseModel, PartnerResponseModel
from tests.pages import MasterDataPage


@given("an active business partner and stocked raw-material item exist in Master Data")
def given_seeded_partner_and_item(
    admin_client: ErpApiClient,
    data_factory: type[TestDataFactory],
    bdd_context: BddScenarioContext,
) -> None:
    """Seeds a unique business partner and raw-material item via the ADMIN API."""
    partner_resp = admin_client.post(
        "/api/masterdata/partners",
        json=data_factory.partner_payload(
            name="BDD Master Partner Ltd.",
            vendor=True,
            customer=True,
            payment_terms_days=30,
        ),
    )
    bdd_context.created_partner = assert_valid_model(
        partner_resp, PartnerResponseModel, expected_status=201
    )
    bdd_context.created_partner_code = bdd_context.created_partner.code
    bdd_context.created_partner_name = bdd_context.created_partner.name

    item_resp = admin_client.post(
        "/api/masterdata/items",
        json=data_factory.item_payload(
            name="BDD Raw Steel S235",
            item_type="RAW",
            standard_cost="25.500000",
        ),
    )
    bdd_context.created_item = assert_valid_model(
        item_resp, ItemResponseModel, expected_status=201
    )


@when(
    parsers.parse(
        'the admin creates a business partner named "{name}" with payment terms {days:d} days via the web UI'
    )
)
def when_admin_creates_partner_in_ui(
    name: str,
    days: int,
    master_data_page: MasterDataPage,
    data_factory: type[TestDataFactory],
    bdd_context: BddScenarioContext,
) -> None:
    """Navigates to Master Data -> Partners and creates a unique partner through the modal UI."""
    payload = data_factory.partner_payload(
        name=name,
        vendor=True,
        customer=True,
        payment_terms_days=days,
    )
    bdd_context.created_partner_code = payload["code"]
    bdd_context.created_partner_name = name
    bdd_context.extra["partner_payment_terms_days"] = days

    master_data_page.navigate_via_sidebar("Master Data")
    master_data_page.expect_pathname("/masterdata")
    master_data_page.create_partner_via_modal(
        code=payload["code"],
        name=name,
        vendor=True,
        customer=True,
        tax_id=payload["taxId"],
        payment_terms_days=days,
        ap_account_code="2100",
        ar_account_code="1200",
    )


@given(parsers.parse('the admin creates an item named "{name}" with standard cost "{cost}" via API'))
@when(parsers.parse('the admin creates an item named "{name}" with standard cost "{cost}" via API'))
def when_admin_creates_item_via_api(
    name: str,
    cost: str,
    data_factory: type[TestDataFactory],
    bdd_context: BddScenarioContext,
) -> None:
    """Creates a Master Data item using the active client and stores the response."""
    client = bdd_context.require_client()
    payload = data_factory.item_payload(name=name, item_type="RAW", standard_cost=cost)
    resp = client.post("/api/masterdata/items", json=payload)
    bdd_context.last_response = resp
    if resp.status_code == 201:
        bdd_context.created_item = assert_valid_model(resp, ItemResponseModel, expected_status=201)


@when(parsers.parse('the admin submits another item named "{name}" with the SKU of the created item'))
def when_admin_submits_duplicate_sku(
    name: str,
    data_factory: type[TestDataFactory],
    bdd_context: BddScenarioContext,
) -> None:
    """Posts a structurally valid item reusing an existing SKU; `created_item` stays the original."""
    client = bdd_context.require_client()
    original = bdd_context.created_item
    assert original is not None, "Create an item before submitting a duplicate SKU"
    assert name != original.name, "The duplicate must have a different name than the original item"
    bdd_context.last_response = client.post(
        "/api/masterdata/items",
        json=data_factory.item_payload(sku=original.sku, name=name),
    )


@then("looking up the SKU returns the originally created item with unchanged ID, SKU, and name")
def then_original_item_unchanged(bdd_context: BddScenarioContext) -> None:
    """Performs GET /api/masterdata/items/by-sku and compares the result with the original item."""
    client = bdd_context.require_client()
    original = bdd_context.created_item
    assert original is not None, "No item stored in scenario context"
    resp = client.get("/api/masterdata/items/by-sku", params={"sku": original.sku})
    fetched = assert_valid_model(resp, ItemResponseModel, expected_status=200)
    assert fetched.id == original.id
    assert fetched.sku == original.sku
    assert fetched.name == original.name


@then(
    parsers.parse(
        "the created business partner is visible in the Master Data table with payment terms {days:d} days"
    )
)
def then_partner_visible_in_ui_table(
    days: int,
    master_data_page: MasterDataPage,
    bdd_context: BddScenarioContext,
) -> None:
    """Verifies that the partner created via UI appears in the Master Data table."""
    assert bdd_context.created_partner_code is not None
    assert bdd_context.created_partner_name is not None
    master_data_page.expect_partner_in_table(
        code=bdd_context.created_partner_code,
        name=bdd_context.created_partner_name,
        vendor=True,
        customer=True,
        payment_terms_days=days,
    )


@then("the created business partner is persisted in the ERP backend API")
def then_partner_persisted_in_api(
    admin_client: ErpApiClient,
    bdd_context: BddScenarioContext,
) -> None:
    """Cross-verifies backend persistence via GET /api/masterdata/partners."""
    assert bdd_context.created_partner_code is not None
    resp = admin_client.get("/api/masterdata/partners")
    assert resp.status_code == 200
    partners = [PartnerResponseModel.model_validate(row) for row in resp.json()]
    matches = [p for p in partners if p.code == bdd_context.created_partner_code]
    assert len(matches) == 1, f"Expected partner {bdd_context.created_partner_code} in backend"
    bdd_context.created_partner = matches[0]
    if bdd_context.created_partner_name is not None:
        assert matches[0].name == bdd_context.created_partner_name
    expected_days = bdd_context.extra.get("partner_payment_terms_days")
    if expected_days is not None:
        assert matches[0].paymentTermsDays == expected_days
