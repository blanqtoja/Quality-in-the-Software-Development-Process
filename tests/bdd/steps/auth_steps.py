"""
Reusable Gherkin step definitions for Authentication & RBAC (API + Web UI).

Shared across all team members' `.feature` files via `tests/bdd/conftest.py`.
"""

from __future__ import annotations

from pytest_bdd import given, parsers, when

from tests.bdd.context import BddScenarioContext
from tests.client import ErpApiClient
from tests.config import ErpRole
from tests.pages import AuditPage, LoginPage


def _parse_role(role_name: str) -> ErpRole:
    """Resolves a Gherkin role string (case-insensitive) to an `ErpRole` enum value."""
    normalized = role_name.strip().upper()
    try:
        return ErpRole[normalized]
    except KeyError as exc:
        valid = ", ".join(r.name for r in ErpRole)
        raise ValueError(f"Unknown ERP role '{role_name}'. Expected one of: {valid}") from exc


@given("the ERP API is available")
def given_erp_api_available(base_api_client: ErpApiClient) -> None:
    """Verifies that the session ERP API client (live or reference) is initialized."""
    assert base_api_client is not None


@given(parsers.parse('the user is authenticated with role "{role}"'))
def given_authenticated_role(
    role: str,
    base_api_client: ErpApiClient,
    bdd_context: BddScenarioContext,
) -> None:
    """Authenticates the scenario context as the requested RBAC role."""
    erp_role = _parse_role(role)
    bdd_context.bind_role(base_api_client, erp_role)


@given("the client is unauthenticated")
def given_unauthenticated_client(
    base_api_client: ErpApiClient,
    bdd_context: BddScenarioContext,
) -> None:
    """Binds an unauthenticated HTTP client without a Bearer token."""
    bdd_context.bind_role(base_api_client, None)


@given(parsers.parse('the user is signed into the ERP web application as "{role}"'))
def given_signed_in_web_ui(
    role: str,
    login_page: LoginPage,
    bdd_context: BddScenarioContext,
) -> None:
    """Signs into the React SPA through the `/login` UI using the requested RBAC role."""
    erp_role = _parse_role(role)
    bdd_context.active_role = erp_role
    login_page.login_as_role(erp_role)


@when(parsers.parse('the user sends a GET request to "{endpoint}"'))
def when_send_get_request(
    endpoint: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Executes an HTTP GET request against `endpoint` using the active role client."""
    client = bdd_context.require_client()
    bdd_context.last_response = client.get(endpoint)


@when(parsers.parse('the user sends a POST request to "{endpoint}" with an empty payload'))
def when_send_empty_post_request(
    endpoint: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Executes an HTTP POST request with `{}` against `endpoint` using the active role client."""
    client = bdd_context.require_client()
    bdd_context.last_response = client.post(endpoint, json={})


@when(parsers.parse('the user sends a "{method}" request to "{endpoint}"'))
def when_send_generic_request(
    method: str,
    endpoint: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Executes a parametrized GET or POST request (convenient for Scenario Outlines)."""
    client = bdd_context.require_client()
    verb = method.strip().upper()
    if verb == "GET":
        bdd_context.last_response = client.get(endpoint)
    elif verb == "POST":
        bdd_context.last_response = client.post(endpoint, json={})
    else:
        raise ValueError(f"Unsupported HTTP method in ERP API: {method}")


@when("the user navigates directly to the Audit Trail page in the web UI")
def when_navigate_to_audit_ui(audit_page: AuditPage) -> None:
    """Navigates directly to `/audit` in the browser to test RBAC route guards."""
    audit_page.open_directly()
