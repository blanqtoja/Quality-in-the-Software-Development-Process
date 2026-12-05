"""
Reusable Gherkin step definitions for General Ledger & Financial Reconciliation.

Encapsulates trial balance snapshots, manual journal entry posting (balanced & unbalanced),
and Reconciliation Hero Check validation using exact `decimal.Decimal` arithmetic.
"""

from __future__ import annotations

from decimal import Decimal

from pytest_bdd import given, parsers, then, when

from tests.assertions import assert_decimal_equal, assert_valid_model
from tests.bdd.context import BddScenarioContext
from tests.client import ErpApiClient
from tests.factories import TestDataFactory
from tests.models import (
    JournalEntryResponseModel,
    ReconciliationReportModel,
    TrialBalanceReportModel,
)


@given("the current General Ledger trial balance totals are recorded")
def given_record_trial_balance(
    accountant_client: ErpApiClient,
    bdd_context: BddScenarioContext,
) -> None:
    """Snapshots the General Ledger trial balance before mutating operations."""
    resp = accountant_client.get("/api/ledger/trial-balance")
    tb = assert_valid_model(resp, TrialBalanceReportModel, expected_status=200)
    assert tb.balanced is True, "Precondition failed: Trial balance is not initially balanced"
    bdd_context.trial_balance_before = tb


@when(
    parsers.parse(
        'the accountant posts a manual journal entry debiting "{debit_account}" by "{debit_amount}" '
        'and crediting "{credit_account}" by "{credit_amount}"'
    )
)
def when_post_manual_journal_entry(
    debit_account: str,
    debit_amount: str,
    credit_account: str,
    credit_amount: str,
    data_factory: type[TestDataFactory],
    bdd_context: BddScenarioContext,
) -> None:
    """Posts a two-leg manual journal entry via POST /api/ledger/journal-entries."""
    client = bdd_context.require_client()
    payload = data_factory.journal_entry_payload(
        posting_date="2026-06-15",
        memo=f"BDD journal entry Dt {debit_account}={debit_amount} / Ct {credit_account}={credit_amount}",
        debit_account=debit_account,
        credit_account=credit_account,
        debit_amount=Decimal(debit_amount),
        credit_amount=Decimal(credit_amount),
    )
    resp = client.post("/api/ledger/journal-entries", json=payload)
    bdd_context.last_response = resp
    if resp.status_code == 201:
        bdd_context.created_journal_entry = assert_valid_model(
            resp, JournalEntryResponseModel, expected_status=201
        )


@then(
    parsers.parse('the posted journal entry has status "{expected_status}" with total "{expected_total}"')
)
def then_verify_posted_journal_entry(
    expected_status: str,
    expected_total: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Validates the posted journal entry DTO status and exact Decimal totals."""
    resp = bdd_context.require_response()
    entry = bdd_context.created_journal_entry or assert_valid_model(
        resp, JournalEntryResponseModel, expected_status=201
    )
    assert entry.status == expected_status
    assert entry.entryNo > 0
    assert_decimal_equal(entry.totalDebit, expected_total, label="journalEntry.totalDebit")
    assert_decimal_equal(entry.totalCredit, expected_total, label="journalEntry.totalCredit")


@then(
    parsers.parse('the General Ledger trial balance remains balanced with totals increased by "{delta}"')
)
def then_trial_balance_increased_by(
    delta: str,
    accountant_client: ErpApiClient,
    bdd_context: BddScenarioContext,
) -> None:
    """Verifies that both totalDebit and totalCredit increased symmetrically by `delta`."""
    assert bdd_context.trial_balance_before is not None, "Initial trial balance was not recorded"
    tb_after = assert_valid_model(
        accountant_client.get("/api/ledger/trial-balance"),
        TrialBalanceReportModel,
        expected_status=200,
    )
    bdd_context.trial_balance_after = tb_after
    delta_dec = Decimal(delta)

    assert tb_after.balanced is True
    assert_decimal_equal(tb_after.totalDebit, tb_after.totalCredit, label="TrialBalance Debit==Credit")
    assert_decimal_equal(
        tb_after.totalDebit,
        bdd_context.trial_balance_before.totalDebit + delta_dec,
        label="TrialBalance totalDebit delta",
    )
    assert_decimal_equal(
        tb_after.totalCredit,
        bdd_context.trial_balance_before.totalCredit + delta_dec,
        label="TrialBalance totalCredit delta",
    )


@then("the General Ledger trial balance remains balanced with unchanged totals")
def then_trial_balance_unchanged(
    accountant_client: ErpApiClient,
    bdd_context: BddScenarioContext,
) -> None:
    """Verifies rollback atomicity: General Ledger totals remain identical to the baseline."""
    assert bdd_context.trial_balance_before is not None, "Initial trial balance was not recorded"
    tb_after = assert_valid_model(
        accountant_client.get("/api/ledger/trial-balance"),
        TrialBalanceReportModel,
        expected_status=200,
    )
    bdd_context.trial_balance_after = tb_after

    assert tb_after.balanced is True
    assert_decimal_equal(
        tb_after.totalDebit,
        bdd_context.trial_balance_before.totalDebit,
        label="Unchanged totalDebit",
    )
    assert_decimal_equal(
        tb_after.totalCredit,
        bdd_context.trial_balance_before.totalCredit,
        label="Unchanged totalCredit",
    )


@then("the system reconciliation report confirms all books are healthy and balanced")
def then_reconciliation_healthy(
    accountant_client: ErpApiClient,
    bdd_context: BddScenarioContext,
) -> None:
    """Verifies GET /api/reporting/reconciliation hero check invariants."""
    resp = accountant_client.get("/api/reporting/reconciliation")
    report = assert_valid_model(resp, ReconciliationReportModel, expected_status=200)
    bdd_context.reconciliation_report = report

    assert report.healthy is True
    assert report.trialBalanceBalanced is True
    assert len(report.subledgerChecks) > 0
    for check in report.subledgerChecks:
        assert check.reconciled is True, f"Subledger {check.label} ({check.accountCode}) not reconciled"
        assert_decimal_equal(check.subledger, check.glControl, label=f"Subledger {check.accountCode}")
