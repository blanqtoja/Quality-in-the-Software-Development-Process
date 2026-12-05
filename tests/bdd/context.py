"""
Typed Scenario Context (`BddScenarioContext`) for BDD tests (SRP).

Replaces ad-hoc dictionaries with an explicit, strongly typed per-scenario state container
shared across Given/When/Then steps. Automatically manages the lifecycle of any role-scoped
`ErpApiClient` instances created during a scenario.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

import httpx

from tests.client import ErpApiClient
from tests.config import ErpRole
from tests.models import (
    ItemResponseModel,
    JournalEntryResponseModel,
    PartnerResponseModel,
    PurchaseOrderResponseModel,
    ReconciliationReportModel,
    SalesOrderResponseModel,
    TrialBalanceReportModel,
)


@dataclass
class BddScenarioContext:
    """Mutable per-scenario state shared cleanly between Gherkin steps."""

    active_role: Optional[ErpRole] = None
    active_client: Optional[ErpApiClient] = None
    last_response: Optional[httpx.Response] = None

    # General Ledger & Reporting snapshots
    trial_balance_before: Optional[TrialBalanceReportModel] = None
    trial_balance_after: Optional[TrialBalanceReportModel] = None
    reconciliation_report: Optional[ReconciliationReportModel] = None

    # Domain artifacts created or referenced during the scenario
    created_partner: Optional[PartnerResponseModel] = None
    created_partner_code: Optional[str] = None
    created_partner_name: Optional[str] = None
    created_item: Optional[ItemResponseModel] = None
    created_journal_entry: Optional[JournalEntryResponseModel] = None
    created_sales_order: Optional[SalesOrderResponseModel] = None
    created_purchase_order: Optional[PurchaseOrderResponseModel] = None

    # Extensible scratchpad for additional custom scenario data (e.g. Person 2 extensions)
    extra: dict[str, Any] = field(default_factory=dict)

    # Internal pool of role-scoped clients closed automatically on teardown
    _managed_clients: list[ErpApiClient] = field(default_factory=list, repr=False)

    def bind_role(self, base_api_client: ErpApiClient, role: Optional[ErpRole]) -> ErpApiClient:
        """Creates and activates a role-scoped API client tracked for teardown cleanup."""
        client = base_api_client.with_role(role)
        self._managed_clients.append(client)
        self.active_role = role
        self.active_client = client
        return client

    def require_client(self) -> ErpApiClient:
        """Returns the active scenario API client or raises a clear diagnostic error."""
        if self.active_client is None:
            raise AssertionError(
                "No active API client in BddScenarioContext. "
                "Add a Given step such as 'Given the user is authenticated with role \"ADMIN\"'."
            )
        return self.active_client

    def require_response(self) -> httpx.Response:
        """Returns the last recorded HTTP response or raises a clear diagnostic error."""
        if self.last_response is None:
            raise AssertionError(
                "No HTTP response recorded in BddScenarioContext. "
                "Ensure a When step executes an API request before asserting on the response."
            )
        return self.last_response

    def close(self) -> None:
        """Closes all managed role-scoped HTTP clients created during the scenario."""
        for client in self._managed_clients:
            client.close()
        self._managed_clients.clear()
        self.active_client = None
