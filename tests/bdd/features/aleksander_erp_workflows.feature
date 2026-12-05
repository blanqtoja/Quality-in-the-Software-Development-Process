@aleksander @bdd
Feature: Manufacturing ERP Core Business Workflows (Aleksander Kazmierczak - 251544)
  As an ERP system stakeholder (Accountant, Sales Representative, or Security Auditor)
  I want core double-entry accounting, order-to-cash lifecycle, and RBAC rules to be enforced
  So that financial ledgers remain balanced and unauthorized operations are prevented

  Background:
    Given the ERP API is available

  @happy_path @ledger @TC-BDD-AK-01
  Scenario: TC-BDD-AK-01 Balanced manual journal entry preserves ledger and reconciliation integrity
    Given the user is authenticated with role "ACCOUNTANT"
    And the current General Ledger trial balance totals are recorded
    When the accountant posts a manual journal entry debiting "1010" by "450.0000" and crediting "3100" by "450.0000"
    Then the API responds with HTTP status 201
    And the posted journal entry has status "POSTED" with total "450.0000"
    And the General Ledger trial balance remains balanced with totals increased by "450.0000"
    And the system reconciliation report confirms all books are healthy and balanced

  @negative_path @ledger @TC-BDD-AK-02
  Scenario: TC-BDD-AK-02 Unbalanced manual journal entry is rejected atomically without mutating the ledger
    Given the user is authenticated with role "ACCOUNTANT"
    And the current General Ledger trial balance totals are recorded
    When the accountant posts a manual journal entry debiting "1010" by "250.0000" and crediting "4100" by "190.0000"
    Then the API rejects the request with RFC 9457 status 422 and title "Unprocessable Entity"
    And the General Ledger trial balance remains balanced with unchanged totals

  @happy_path @sales @TC-BDD-AK-03
  Scenario: TC-BDD-AK-03 Order-to-Cash sales order lifecycle from draft creation to confirmation
    Given an active business partner and stocked raw-material item exist in Master Data
    And the user is authenticated with role "SALES"
    When the sales representative creates a sales order for quantity "5.000000" at unit price "120.0000"
    Then the API responds with HTTP status 201
    And the sales order has status "DRAFT"
    When the sales representative confirms the created sales order
    Then the API responds with HTTP status 200
    And the sales order has status "CONFIRMED"
    And retrieving the sales order by ID confirms status "CONFIRMED" and ordered quantity "5.000000"

  @negative_path @rbac @TC-BDD-AK-04
  Scenario Outline: TC-BDD-AK-04 Role-Based Access Control blocks unauthorized roles on restricted endpoints
    Given the user is authenticated with role "<role>"
    When the user sends a "<method>" request to "<endpoint>"
    Then the API rejects the request with RFC 9457 status 403, title "Forbidden", and detail containing "permission"

    Examples:
      | role      | method | endpoint                 |
      | GUEST     | GET    | /api/audit               |
      | SALES     | GET    | /api/audit               |
      | GUEST     | POST   | /api/masterdata/partners |
