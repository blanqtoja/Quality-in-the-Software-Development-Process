@lukasz @bdd
Feature: Manufacturing ERP Business Workflows (Lukasz Murza - 251592)
  As an ERP system stakeholder (Warehouse Operator, Accountant, or System Administrator)
  I want purchasing, master data, and authentication rules to be verified through BDD scenarios
  So that business requirements remain executable and readable for the whole team

  # ============================================================================
  # Ready-to-use Gherkin Feature File for Person 2 (Lukasz Murza - 251592)
  # ============================================================================
  # Implement at least 3 scenarios here (TC-BDD-LM-01 .. TC-BDD-LM-03+) and bind
  # them in `tests/bdd/test_bdd_lukasz.py`.
  #
  # All shared steps from `tests/bdd/steps/` are ALREADY registered via
  # `tests/bdd/conftest.py` and ready to use directly in Gherkin:
  #
  # Authentication & RBAC (`tests/bdd/steps/auth_steps.py`):
  #   Given the ERP API is available
  #   Given the user is authenticated with role "<ADMIN|ACCOUNTANT|WAREHOUSE|SALES|GUEST>"
  #   Given the client is unauthenticated
  #   Given the user is signed into the ERP web application as "<role>"
  #   When the user sends a GET request to "<endpoint>"
  #   When the user sends a POST request to "<endpoint>" with an empty payload
  #   When the user sends a "<GET|POST>" request to "<endpoint>"
  #   When the user navigates directly to the Audit Trail page in the web UI
  #
  # Master Data (`tests/bdd/steps/masterdata_steps.py`):
  #   Given an active business partner and stocked raw-material item exist in Master Data
  #   When the admin creates an item named "<name>" with standard cost "<cost>" via API
  #   When the admin creates a business partner named "<name>" with payment terms <days> days via the web UI
  #   Then the created business partner is visible in the Master Data table with payment terms <days> days
  #   Then the created business partner is persisted in the ERP backend API
  #
  # Ledger & Reporting (`tests/bdd/steps/ledger_steps.py`):
  #   Given the current General Ledger trial balance totals are recorded
  #   When the accountant posts a manual journal entry debiting "<dt>" by "<amt>" and crediting "<ct>" by "<amt>"
  #   Then the posted journal entry has status "POSTED" with total "<amt>"
  #   Then the General Ledger trial balance remains balanced with totals increased by "<delta>"
  #   Then the General Ledger trial balance remains balanced with unchanged totals
  #   Then the system reconciliation report confirms all books are healthy and balanced
  #
  # Sales & Purchasing (`tests/bdd/steps/sales_purchasing_steps.py`):
  #   When the warehouse operator creates a purchase order for quantity "<qty>" at unit price "<price>"
  #   When the sales representative creates a sales order for quantity "<qty>" at unit price "<price>"
  #   When the sales representative confirms the created sales order
  #   Then the sales order has status "<DRAFT|CONFIRMED>"
  #   Then retrieving the sales order by ID confirms status "<status>" and ordered quantity "<qty>"
  #
  # Generic Assertions (`tests/bdd/steps/assertion_steps.py`):
  #   Then the API responds with HTTP status <code>
  #   Then the API rejects the request with RFC 9457 status <code> and title "<title>"
  #   Then the API rejects the request with RFC 9457 status <code>, title "<title>", and detail containing "<text>"
  #   Then the web UI displays the 403 Forbidden page
  #
  # Example scenario to copy & adapt:
  #
  #   @happy_path @purchasing @TC-BDD-LM-01
  #   Scenario: TC-BDD-LM-01 Warehouse operator creates a draft purchase order
  #     Given the ERP API is available
  #     And an active business partner and stocked raw-material item exist in Master Data
  #     And the user is authenticated with role "WAREHOUSE"
  #     When the warehouse operator creates a purchase order for quantity "10.000000" at unit price "25.0000"
  #     Then the API responds with HTTP status 201
