"""
Exports all shared Gherkin step definition modules so `tests/bdd/conftest.py`
can register them automatically for every BDD test module in the repository.
"""

from tests.bdd.steps.assertion_steps import *  # noqa: F401, F403
from tests.bdd.steps.auth_steps import *  # noqa: F401, F403
from tests.bdd.steps.ledger_steps import *  # noqa: F401, F403
from tests.bdd.steps.masterdata_steps import *  # noqa: F401, F403
from tests.bdd.steps.sales_purchasing_steps import *  # noqa: F401, F403
