# QitSDP - wspólne testy API, UI oraz BDD (Cucumber) dla Manufacturing ERP

Projekt korzysta z jednego wspólnego stosu **Python + pytest + pytest-bdd (Cucumber / Gherkin) + Playwright + HTTPX + Pydantic**, z współdzielonym Page Object Model w `tests/pages/` oraz reużywalną biblioteką kroków BDD w `tests/bdd/steps/`.

Łączny aktualny katalog zespołu: **16 API + 8 UI + 6 BDD**. Warstwa BDD to 6 przypadków / 8 wykonań z uwzględnieniem `Scenario Outline`: Aleksander 3 przypadki / 3 wykonania, Łukasz 3 przypadki / 5 wykonań. Obie osoby spełniają minimum zadania 5 (3 przypadki BDD na osobę).

- [Nadrzędny Plan Testów](PLAN_TESTOW_API_UI.md)
- [Wspólny katalog przypadków](PRZYPADKI_TESTOWE_API.md)
- [Plan Testów (Word)](Plan_Testow_ERPSystem_Nowy.docx)
- [Przypadki Testowe (Word)](Przypadki_Testowe_API_ERPSystem.docx)

## 1. Instalacja i weryfikacja

Python 3.12+; PowerShell w katalogu repozytorium:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tools/check-test-plan.py
```

## 2. Uruchamianie testów BDD (Cucumber / Gherkin)

```powershell
# Uruchomienie scenariuszy BDD Aleksandra (generuje HTML + oficjalny reports/cucumber_report.json):
python run_tests.py --suite aleksander --layer bdd

# Alias --layer cucumber:
python run_tests.py --suite aleksander --layer cucumber

# Uruchomienie scenariuszy BDD Łukasza:
python run_tests.py --suite lukasz --layer bdd

# Uruchomienie wszystkich testów BDD zespołu przeciwko działającemu serwerowi Java:
python run_tests.py --suite all --layer bdd --backend-mode live --base-url http://localhost:8080

# Weryfikacja całej warstwy BDD na atrapie referencyjnej (z tego raportu generator odczytuje statusy BDD):
python run_tests.py --suite all --layer bdd --backend-mode reference --html-report reports/bdd_task5_final.html --cucumber-json reports/bdd_task5_final.json
```

## 3. Architektura BDD (`tests/bdd/`) dla obu członków zespołu

```text
tests/bdd/
├── context.py                              # Typowany BddScenarioContext (stan HTTP, DTO, bilans, cleanup)
├── conftest.py                             # Fixtura bdd_context, hook @TC-BDD-*, auto-rejestracja kroków
├── steps/
│   ├── auth_steps.py                       # Logowanie API/UI, żądania GET/POST, role RBAC
│   ├── masterdata_steps.py                 # Seed i weryfikacja kontrahentów oraz towarów (API + UI)
│   ├── ledger_steps.py                     # Dekrety ręczne, bilans próbny (Decimal), uzgodnienie
│   ├── sales_purchasing_steps.py           # Cykl Sales Orders (DRAFT -> CONFIRMED) oraz Purchase Orders
│   └── assertion_steps.py                  # Asercje HTTP, RFC 9457 ProblemDetail oraz 403 UI
├── features/
│   ├── aleksander_erp_workflows.feature    # 3 scenariusze (TC-BDD-AK-01..03)
│   └── lukasz_erp_workflows.feature        # 3 scenariusze (TC-BDD-LM-01..03, w tym Scenario Outline) i lista wspólnych kroków
├── test_bdd_aleksander.py                  # Powiązanie scenariuszy Aleksandra
└── test_bdd_lukasz.py                      # Powiązanie scenariuszy Łukasza
```

### Zakres BDD Aleksandra Kaźmierczaka (`251544`)

| ID | Scenariusz | Typ Gherkin | Cel |
|---|---|---|---|
| **TC-BDD-AK-01** | SC-GL-01 / SC-REP-01 | `Scenario` (Happy Path) | Zbilansowany dekret ręczny (`450.0000`) utrzymuje równowagę bilansu i uzgodnienia |
| **TC-BDD-AK-02** | SC-GL-01 | `Scenario` (Negative Path) | Niezbilansowany dekret zostaje odrzucony (`422` RFC 9457) bez zmiany bilansu |
| **TC-BDD-AK-03** | SC-O2C-01 | `Scenario` (Happy Path) | Pełne przejście zamówienia sprzedaży `DRAFT -> CONFIRMED` z weryfikacją trwałości |

### Zakres BDD Łukasza Murzy (`251592`)

| ID | Scenariusz | Typ Gherkin | Cel |
|---|---|---|---|
| **TC-BDD-LM-01** | SC-P2P-01 | `Scenario` (Happy Path) | Operator magazynu tworzy zamówienie zakupu w statusie `DRAFT`; odczyt po ID potwierdza dostawcę i pozycję |
| **TC-BDD-LM-02** | SC-ERR-01 | `Scenario` (Negative Path) | Powtórzone SKU zostaje odrzucone (`409` RFC 9457), a oryginalny towar zachowuje ID, SKU i nazwę |
| **TC-BDD-LM-03** | SC-IAM-01 | `Scenario Outline` (`Examples`: 3) | Odmowa dostępu (`403 Forbidden` RFC 9457) dla trzech kombinacji ról `GUEST` i `SALES` z chronionymi zasobami |

## 4. Uruchamianie testów API i UI

```powershell
# API + UI + BDD:
python run_tests.py --suite all --layer all --backend-mode live --base-url http://localhost:8080 --frontend-url http://localhost:8081

# Tylko REST API lub tylko Frontend UI:
python run_tests.py --suite all --layer api
python run_tests.py --suite all --layer frontend --backend-mode live --base-url http://localhost:8080 --frontend-url http://localhost:8081
```

Pozostałe opcje orkiestratora: `--backend-mode auto|live|reference`, `--collect-only`, `--ui-channel chrome|msedge|chromium`, `--headed`, `--html-report`, `--cucumber-json`.

## 5. Regeneracja i kontrola Planu Testów (Markdown + DOCX)

Standard ID: `TC-{API|UI|BDD}-{AK|LM}-{NN}`. Źródło prawdy: `docs/test_cases.json`.

```powershell
python tools/build-test-plan.py
python tools/check-test-plan.py
```
