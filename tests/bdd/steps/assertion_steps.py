"""
Reusable Gherkin Then-step assertions for HTTP status codes, RFC 9457 Problem Details,
and Web UI security guards.
"""

from __future__ import annotations

from pytest_bdd import parsers, then

from tests.assertions import assert_problem_detail, assert_status_code
from tests.bdd.context import BddScenarioContext
from tests.pages import AuditPage


@then(parsers.parse("the API responds with HTTP status {expected_status:d}"))
def then_api_status_code(
    expected_status: int,
    bdd_context: BddScenarioContext,
) -> None:
    """Asserts the HTTP status code of the most recent API response."""
    response = bdd_context.require_response()
    assert_status_code(response, expected_status)


@then(
    parsers.parse(
        'the API rejects the request with RFC 9457 status {expected_status:d} and title "{expected_title}"'
    )
)
def then_api_rejects_with_problem_detail(
    expected_status: int,
    expected_title: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Asserts an RFC 9457 Problem Details response with exact status and title."""
    response = bdd_context.require_response()
    problem = assert_problem_detail(
        response,
        expected_status=expected_status,
        expected_title=expected_title,
    )
    assert problem.detail is not None and len(problem.detail) > 0


@then(
    parsers.parse(
        'the API rejects the request with RFC 9457 status {expected_status:d}, '
        'title "{expected_title}", and detail containing "{substring}"'
    )
)
def then_api_rejects_with_problem_detail_substring(
    expected_status: int,
    expected_title: str,
    substring: str,
    bdd_context: BddScenarioContext,
) -> None:
    """Asserts an RFC 9457 Problem Details response including a detail substring check."""
    response = bdd_context.require_response()
    assert_problem_detail(
        response,
        expected_status=expected_status,
        expected_title=expected_title,
        detail_contains=substring,
    )


@then("the web UI displays the 403 Forbidden page")
def then_ui_displays_403_forbidden(audit_page: AuditPage) -> None:
    """Asserts that the React SPA renders `ForbiddenPage.tsx` (403)."""
    audit_page.expect_forbidden_403_view()
