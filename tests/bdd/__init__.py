"""
BDD (Behavior-Driven Development) test suite using Cucumber/Gherkin via pytest-bdd.

Shared architecture for both team members (Aleksander Kazmierczak & Lukasz Murza):
- `context.py`: typed per-scenario state bag (`BddScenarioContext`)
- `conftest.py`: shared fixtures and automatic registration of domain step libraries
- `steps/`: modular Given/When/Then step definitions organized by ERP bounded context
- `features/`: business-readable Cucumber `.feature` specifications in Gherkin syntax
"""
