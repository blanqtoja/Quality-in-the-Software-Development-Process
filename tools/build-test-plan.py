"""Generate consistent Markdown/DOCX catalogues from the shared test-case registry (API, UI, BDD)."""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from io import BytesIO
import html
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
MAIN_SHA = "af43160fc201760d3d49d66c8f6a4a2b615c9ed0"
DOC_DATE = "06.12.2026"
# Cucumber JSON (and its HTML sibling) that the BDD statuses in the Word catalogue come from.
BDD_RESULTS = "reports/bdd_task5_final.json"
BDD_MINIMUM = 3
AUTHORS = {"aleksander": "Aleksander Kaźmierczak", "lukasz": "Łukasz Murza"}
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
HEADERS = [
    "ID",
    "Kto odpowiada",
    "Priorytet",
    "Metoda / Endpoint, widok UI lub scenariusz BDD",
    "Warunki wstępne",
    "Warunki końcowe",
    "Kroki jakie będą wykonane",
]
GROUPS = [
    ("api", "aleksander"),
    ("api", "lukasz"),
    ("frontend", "aleksander"),
    ("frontend", "lukasz"),
    ("bdd", "aleksander"),
    ("bdd", "lukasz"),
]


def plural(count: int, one: str, few: str, many: str) -> str:
    """Formats a count with the matching Polish noun form."""
    if count == 1:
        form = one
    elif count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        form = few
    else:
        form = many
    return f"{count} {form}"


def executions(cases: list[dict]) -> int:
    """Scenario Outline cases declare `executions` (number of Examples rows); others run once."""
    return sum(c.get("executions", 1) for c in cases)


def counted(cases: list[dict]) -> str:
    return (
        plural(len(cases), "przypadek", "przypadki", "przypadków")
        + " / "
        + plural(executions(cases), "wykonanie", "wykonania", "wykonań")
    )


def owned_bdd(cases: list[dict], owner: str) -> list[dict]:
    return [c for c in cases if c["layer"] == "bdd" and c["owner"] == owner]


def bdd_ids(cases: list[dict]) -> str:
    return ", ".join(c["id"] for c in cases) or "brak przypadków"


def bdd_by_author(cases: list[dict]) -> str:
    return "; ".join(f"{name}: {counted(owned_bdd(cases, owner))}" for owner, name in AUTHORS.items())


def bdd_minimum(cases: list[dict]) -> str:
    parts = []
    for owner, name in AUTHORS.items():
        count = len(owned_bdd(cases, owner))
        state = "spełnione" if count >= BDD_MINIMUM else f"niespełnione, brakuje {BDD_MINIMUM - count}"
        parts.append(f"{name} {count} z wymaganych {BDD_MINIMUM} ({state})")
    return "; ".join(parts)


def bdd_statuses(cases: list[dict]) -> dict[str, str]:
    """Maps each BDD case ID to the result recorded for that very case in `BDD_RESULTS`."""
    path = ROOT / BDD_RESULTS
    features = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    runs: dict[str, list[bool]] = {}
    for element in (e for feature in features for e in feature["elements"]):
        passed = bool(element["steps"]) and all(s["result"]["status"] == "passed" for s in element["steps"])
        for tag in element["tags"]:
            runs.setdefault(tag["name"], []).append(passed)
    statuses = {}
    for case in (c for c in cases if c["layer"] == "bdd"):
        results = runs.get(case["id"], [])
        if not all(results):
            statuses[case["id"]] = "FAILED"
        elif results and len(results) == executions([case]):
            statuses[case["id"]] = "PASSED"
        else:
            statuses[case["id"]] = "INCOMPLETE" if results else "NOT RUN"
    return statuses


def bdd_results_mode() -> str:
    """Reads the backend mode recorded by `tests/conftest.py` in the HTML report of the same run."""
    path = (ROOT / BDD_RESULTS).with_suffix(".html")
    text = html.unescape(path.read_text(encoding="utf-8")) if path.is_file() else ""
    match = re.search(r'"ERP backend mode": "(\w+)"', text)
    return match[1] if match else "nieustalony"


def main_bytes(name: str) -> bytes:
    return subprocess.check_output(["git", "show", f"{MAIN_SHA}:{name}"], cwd=ROOT)


def scenarios() -> list[list[str]]:
    with ZipFile(BytesIO(main_bytes("Plan_Testow_ERPSystem_Nowy.docx"))) as archive:
        tree = ET.fromstring(archive.read("word/document.xml"))
    for table in tree.findall(".//w:tbl", NS):
        rows = [
            ["".join(t.text or "" for t in cell.findall(".//w:t", NS)) for cell in row.findall("w:tc", NS)]
            for row in table.findall("w:tr", NS)
        ]
        if rows and rows[0][0] == "ID Scenariusza":
            return rows[1:]
    raise ValueError("Scenario table missing in the baseline plan")


def values(case: dict) -> list[str]:
    return [
        case["id"],
        case["author"],
        case["priority"],
        case["view"],
        case["preconditions"],
        case["postconditions"],
        case["steps"],
    ]


def markdown_table(cases: list[dict]) -> str:
    text = "| " + " | ".join(HEADERS) + " |\n|" + "---|" * len(HEADERS) + "\n"
    for case in cases:
        cells = values(case)
        cells[0] = f"**{cells[0]}**"
        text += "| " + " | ".join(str(c).replace("|", "\\|").replace("\n", "<br>") for c in cells) + " |\n"
    return text + "\n"


def groups(cases: list[dict], starting_at: int = 2) -> str:
    text = ""
    section_num = starting_at
    for layer, owner in GROUPS:
        subset = [c for c in cases if c["layer"] == layer and c["owner"] == owner]
        author = AUTHORS[owner]
        if layer == "api":
            label = "REST API"
        elif layer == "frontend":
            label = "Frontend UI"
        else:
            label = "BDD (Cucumber / Gherkin)"
        text += f"## {section_num}. Przypadki {label} - {author}\n\n"
        if subset:
            text += markdown_table(subset)
        else:
            text += "Brak zaimplementowanych przypadków w rejestrze.\n\n"
        section_num += 1
    return text


def coverage_table(cases: list[dict]) -> str:
    text = "| Przypadek | Warstwa | Scenariusz zadania 1 | Pokryty zakres | Implementacja |\n|---|---|---|---|---|\n"
    for case in cases:
        if case["layer"] in ("frontend", "bdd"):
            layer_label = "UI" if case["layer"] == "frontend" else "BDD"
            text += (
                f"| {case['id']} | {layer_label} | {case['scenario_id']} | "
                f"{case['coverage_note']} | `{case['test_file']}::{case['function']}` |\n"
            )
    return text + "\n"


def render_markdown(cases: list[dict]) -> tuple[str, str]:
    api_count = sum(1 for c in cases if c["layer"] == "api")
    ui_count = sum(1 for c in cases if c["layer"] == "frontend")
    bdd = [c for c in cases if c["layer"] == "bdd"]
    bdd_count = len(bdd)
    bdd_files = "\n".join(
        f"  - `features/{owner}_erp_workflows.feature` & `test_bdd_{owner}.py` — {name}: "
        f"{counted(owned_bdd(cases, owner))} ({bdd_ids(owned_bdd(cases, owner))})"
        + ("," if owner != list(AUTHORS)[-1] else ".")
        for owner, name in AUTHORS.items()
    )

    intro = f'''# Plan Testów - Manufacturing ERP: API, UI oraz BDD (Cucumber)

## 1. Zakres, źródła i wymagania

Stan na {DOC_DATE}. Zespół: Aleksander Kaźmierczak (251544), Łukasz Murza (251592).
Wspólny katalog testów w jednym repozytorium obejmuje obecnie **{api_count} API + {ui_count} UI + {bdd_count} BDD**.
Warstwa BDD to {counted(bdd)}, z uwzględnieniem wierszy `Examples` w `Scenario Outline`
({bdd_by_author(cases)}).

Podstawa:
- zadanie 1 (scenariusze `SC-*` w `Plan_Testow_ERPSystem_Nowy.docx`),
- zadanie 2 (REST API: po 8 przypadków na osobę — 4 GET i 4 POST),
- zadanie 3 (Frontend UI: po 4 przypadki na osobę we wspólnym Playwright POM),
- zadanie 5 (BDD / Cucumber: min. 3 przypadki na osobę w jednym wspólnym projekcie z aktualizacją Planu Testów).

Standard identyfikatorów: `TC-{{API|UI|BDD}}-{{AK|LM}}-{{01..NN}}`. Identyfikatory `SC-*`
pozostają identyfikatorami scenariuszy biznesowych.

Źródłem wszystkich tabel jest `docs/test_cases.json`. Generator `tools/build-test-plan.py`
odtwarza ten plan, `PRZYPADKI_TESTOWE_API.md` oraz oba dokumenty Word (`.docx`) w jednolitym
układzie siedmiu kolumn przy zachowaniu bazowych definicji stylów `word/styles.xml`.

'''
    architecture = f'''## 8. Wspólna architektura (API, UI, BDD / Cucumber) i wykonanie

Wszystkie trzy warstwy (REST API, Frontend E2E oraz BDD / Cucumber) działają w **jednym spójnym projekcie**
opartym o stos **Python + pytest + pytest-bdd (Gherkin/Cucumber) + Playwright + HTTPX + Pydantic**:

- **Wspólna warstwa bazowa (`tests/`)**: `config.py` (role RBAC), `client.py` (klient HTTPX z JWT),
  `models.py` (DTO Pydantic v2), `factories.py` (`TestDataFactory`), `assertions.py` (RFC 9457 i `Decimal`),
  `local_erp_server.py` (deterministyczny tryb referencyjny) oraz `pages/` (Page Object Model dla React 19).
- **Nowa warstwa BDD / Cucumber (`tests/bdd/`)**:
  - `context.py` — typowany kontekst scenariusza `BddScenarioContext` (stan odpowiedzi, encje, snapshoty bilansu, automatyczne zamykanie klientów),
  - `conftest.py` — fixtura `bdd_context`, hook `pytest_bdd_apply_tag` dla tagów `@TC-BDD-*` oraz automatyczna rejestracja kroków,
  - `steps/` — współdzielone, reużywalne kroki `Given/When/Then` podzielone domenowo:
    `auth_steps.py`, `masterdata_steps.py`, `ledger_steps.py`, `sales_purchasing_steps.py`, `assertion_steps.py`,
{bdd_files}

```powershell
python -m pip install -r requirements-test.txt
python tools/check-test-plan.py

# Uruchomienie testów BDD (Cucumber) z generacją raportu HTML oraz Cucumber JSON:
python run_tests.py --suite aleksander --layer bdd
python run_tests.py --suite lukasz --layer bdd
python run_tests.py --suite all --layer bdd

# Uruchomienie wszystkich warstw (API + UI + BDD):
python run_tests.py --suite all --layer all --backend-mode live --base-url http://localhost:8080
```

`--layer cucumber` jest aliasem dla `--layer bdd`, a `--layer ui` aliasem dla `--layer frontend`.
Każde uruchomienie warstwy `bdd` (lub `all`) zapisuje zarówno raport HTML (`--html-report`),
jak i oficjalny raport w formacie **Cucumber JSON** (`--cucumber-json reports/cucumber_report.json`).

'''
    plan = intro + groups(cases, starting_at=2) + architecture
    plan += "## 9. Scenariusze zadania 1 i pokrycie (UI oraz BDD)\n\n"
    plan += "| ID scenariusza | Moduł | Nazwa z zadania 1 |\n|---|---|---|\n"
    for row in scenarios():
        plan += f"| {row[0]} | {row[1]} | {row[2]} |\n"
    plan += "\n" + coverage_table(cases)
    plan += f'''## 10. Kryteria wyjścia, metryki i artefakty

Plan i kod utrzymują jednolitą strukturę w jednym projekcie:
- REST API: 16 przypadków (8 Aleksander + 8 Łukasz),
- Frontend UI: 8 przypadków (4 Aleksander + 4 Łukasz),
- BDD (Cucumber / Gherkin): {counted(bdd)} ({bdd_by_author(cases)}).

Minimum BDD na osobę: {bdd_minimum(cases)}.

Weryfikacja statyczna (`python tools/check-test-plan.py`) kontroluje spójność rejestru `docs/test_cases.json`,
plików `.feature`, funkcji w Pytest, dokumentacji Markdown oraz plików `.docx` (wraz z niezmiennością stylów Worda).
Generator dokumentacji: `python tools/build-test-plan.py`.
'''
    catalogue = f'''# Przypadki Testowe API, UI i BDD (Cucumber) - Manufacturing ERP

## 1. Informacje o zadaniu, autorstwie i identyfikatorach

Zespół: Aleksander Kaźmierczak (251544), Łukasz Murza (251592). Stan: {DOC_DATE}.
Katalog zawiera **{plural(api_count, "przypadek", "przypadki", "przypadków")} API, {plural(ui_count, "przypadek", "przypadki", "przypadków")} UI oraz {plural(bdd_count, "przypadek", "przypadki", "przypadków")} BDD (Cucumber / Gherkin)**.
Warstwa BDD: {counted(bdd)} ({bdd_by_author(cases)}).
Standard ID: `TC-{{API|UI|BDD}}-{{AK|LM}}-{{NUMER}}`; scenariusze biznesowe zachowują ID `SC-*`.
Źródło tabel: `docs/test_cases.json`. Nadrzędny plan: [PLAN_TESTOW_API_UI.md](PLAN_TESTOW_API_UI.md).

'''
    catalogue += groups(cases, starting_at=2) + architecture
    catalogue += "### 8.1. Powiązanie przypadków UI i BDD ze scenariuszami\n\n" + coverage_table(cases)
    return plan.rstrip() + "\n", catalogue.rstrip() + "\n"


def plain(value: str) -> str:
    value = re.sub(r"<br\s*/?>", "\n", value)
    return html.unescape(re.sub(r"\*\*|`|(?<!\w)\*(?!\s)|(?<!\s)\*(?!\w)", "", value))


def replace_cell(cell, value: str) -> None:
    # Keep the inherited main-branch table font/paragraph formatting for new rows.
    paragraph = cell.paragraphs[0]
    paragraph_properties = deepcopy(paragraph._p.pPr)
    run_properties = deepcopy(paragraph.runs[0]._r.rPr) if paragraph.runs else None
    cell.text = plain(value)
    for paragraph in cell.paragraphs:
        if paragraph._p.pPr is not None:
            paragraph._p.remove(paragraph._p.pPr)
        if paragraph_properties is not None:
            paragraph._p.insert(0, deepcopy(paragraph_properties))
        for run in paragraph.runs:
            if run._r.rPr is not None:
                run._r.remove(run._r.rPr)
            if run_properties is not None:
                run._r.insert(0, deepcopy(run_properties))


def fill_table(table, records: list[list[str]], headers: list[str]) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    template = deepcopy(table.rows[1]._tr)
    for row in list(table.rows)[1:]:
        table._tbl.remove(row._tr)
    for cell, text in zip(table.rows[0].cells, headers):
        replace_cell(cell, text)
    header_props = table.rows[0]._tr.get_or_add_trPr()
    if header_props.find(qn("w:tblHeader")) is None:
        header_props.append(OxmlElement("w:tblHeader"))
    for record in records:
        table._tbl.append(deepcopy(template))
        for cell, value in zip(table.rows[-1].cells, record):
            replace_cell(cell, str(value))


def append_cloned_section_with_table(
    document,
    template_table,
    heading_text: str,
    intro_text: str,
    records: list[list[str]],
    headers: list[str],
) -> None:
    """Appends a new Heading 1 section and a styled clone of `template_table` without altering styles.xml."""
    from docx.table import Table

    heading = document.add_paragraph(heading_text)
    heading.style = document.styles["Heading 1"]
    document.add_paragraph(intro_text)

    cloned_tbl = deepcopy(template_table._tbl)
    # The body-level sectPr must stay last; a table placed after it lands behind later paragraphs.
    document.element.body.sectPr.addprevious(cloned_tbl)
    new_table = Table(cloned_tbl, document)
    fill_table(new_table, records, headers)
    document.add_paragraph()


def workload(cases: list[dict], owner: str) -> str:
    count = Counter(c["layer"] for c in cases if c["owner"] == owner)
    return f"{count['api']} API + {count['frontend']} UI + {count['bdd']} BDD (Cucumber/Gherkin)"


def write_docx(cases: list[dict]) -> None:
    from docx import Document

    api = [c for c in cases if c["layer"] == "api"]
    ui = [c for c in cases if c["layer"] == "frontend"]
    bdd = [c for c in cases if c["layer"] == "bdd"]

    for name in ["Plan_Testow_ERPSystem_Nowy.docx", "Przypadki_Testowe_API_ERPSystem.docx"]:
        document = Document(BytesIO(main_bytes(name)))
        if name.startswith("Plan_"):
            fill_table(document.tables[18], [values(c) for c in api], HEADERS)
            fill_table(document.tables[19], [values(c) for c in ui], HEADERS)
            for paragraph in document.paragraphs:
                if paragraph.text.startswith("18."):
                    paragraph.text = f"18. Zestaw przypadków testowych REST API - zespół ({len(api)})"
                elif paragraph.text.startswith("19."):
                    paragraph.text = f"19. Zestaw przypadków testowych Frontend UI - zespół ({len(ui)})"
                elif paragraph.text.startswith("14. Przypadki"):
                    paragraph.text = "14. Historyczne propozycje przypadków zadania 1 (obecna implementacja: rozdziały 18-20)"
                elif paragraph.text.startswith("15.3"):
                    paragraph.text = "15.3 Przykładowa tabela ze wstępnego planu - nie jest bieżącym raportem wykonania"
                elif "Poniższa tabela przedstawia zestaw 4 przypadków" in paragraph.text:
                    paragraph.text = "Poniższa tabela zawiera 8 przypadków UI obu osób we wspólnym Python/pytest/Playwright POM."
                elif "Poniższa tabela" in paragraph.text and "REST API" in paragraph.text:
                    paragraph.text = "Poniższa tabela zawiera 16 przypadków API obu osób: po 4 GET i 4 POST na osobę, zgodnie z uzgodnieniem prowadzącego."

            append_cloned_section_with_table(
                document,
                document.tables[19],
                f"20. Zestaw przypadków testowych BDD (Cucumber / Gherkin — pytest-bdd) ({len(bdd)})",
                "Poniższa tabela przedstawia przypadki testowe BDD zaimplementowane z użyciem Cucumber/Gherkin "
                "(pytest-bdd, pliki .feature w tests/bdd/features/, wspólna biblioteka kroków tests/bdd/steps/ "
                f"oraz raportowanie Cucumber JSON). Sekcja obejmuje {counted(bdd)}, z uwzględnieniem wierszy Examples "
                f"w Scenario Outline ({bdd_by_author(cases)}). Minimum na osobę: {bdd_minimum(cases)}.",
                [values(c) for c in bdd],
                HEADERS,
            )
        else:
            fill_table(document.tables[1], [values(c) for c in api], HEADERS)
            fill_table(document.tables[2], [values(c) for c in ui], HEADERS)
            for paragraph in document.paragraphs:
                if paragraph.text.startswith("3."):
                    paragraph.text = f"3. Zbiorcza tabela przypadków testowych REST API - zespół ({len(api)})"
                elif paragraph.text.startswith("4."):
                    paragraph.text = f"4. Zbiorcza tabela przypadków testowych Frontend UI - zespół ({len(ui)})"
                elif paragraph.text.startswith("6."):
                    paragraph.text = "6. Zbiorczy stan weryfikacji API, UI oraz BDD (Cucumber)"
                elif "Poniższa tabela przedstawia 4 przypadki" in paragraph.text:
                    paragraph.text = "Tabela obejmuje cztery przypadki Aleksandra i cztery przypadki Łukasza we wspólnym Python/pytest/Playwright POM."

            for row in document.tables[0].rows[1:]:
                joined = " ".join(c.text for c in row.cells)
                if "251544" in joined:
                    replace_cell(
                        row.cells[-1],
                        f"{workload(cases, 'aleksander')}, architektura DRY/SRP/POM, biblioteka kroków tests/bdd/steps/ i orkiestrator",
                    )
                elif "251592" in joined:
                    replace_cell(
                        row.cells[-1],
                        f"{workload(cases, 'lukasz')}, scenariusze w tests/bdd/features/lukasz_erp_workflows.feature i wspólne kroki zakupów, Master Data oraz asercji",
                    )

            layer_labels = {"api": "API", "frontend": "UI", "bdd": "BDD (Cucumber)"}
            statuses = bdd_statuses(cases)
            reports = [
                [
                    c["id"],
                    layer_labels[c["layer"]],
                    c["function"],
                    c["kind"],
                    plain(c["view"]),
                    statuses[c["id"]] if c["layer"] == "bdd" else ("NIE POWTÓRZONO" if c["owner"] == "aleksander" or c["layer"] == "api" else "NOT RUN"),
                ]
                for c in cases
            ]
            fill_table(
                document.tables[4],
                reports,
                ["ID Testu", "Warstwa", "Funkcja testowa w Pytest", "Typ ścieżki", "Weryfikowany obszar", "Status"],
            )

            architecture = document.tables[3]
            for row in architecture.rows[1:]:
                if row.cells[0].text.strip() == "tests/test_frontend_lukasz.py":
                    replace_cell(row.cells[2], "Implementacja czterech przypadków TC-UI-LM-01..04")
                    replace_cell(row.cells[3], "Wspólne fixtury pytest i POM w tests/pages/")
                elif row.cells[0].text.strip() == "run_tests.py":
                    replace_cell(row.cells[2], "Obsługa przełączników --suite (aleksander|lukasz|all) oraz --layer (api|frontend|bdd|all).")
                    replace_cell(row.cells[3], "Jedna komenda uruchamia wybraną warstwę lub całość i generuje raport HTML, a dla BDD także Cucumber JSON.")
            extra_arch_rows = [
                ("tests/pages/purchasing_page.py", "Frontend UI", "Walidacja pozycji zamówienia zakupu", "Wspólny BaseErpPage i fixtury pytest"),
                ("tests/pages/reporting_page.py", "Frontend UI", "Zgodność tabeli bilansu próbnego z odpowiedzią API", "Wspólny BaseErpPage i fixtury pytest"),
                ("tests/bdd/context.py & conftest.py", "BDD (Cucumber)", "Typowany BddScenarioContext, rejestracja kroków i obsługa tagów TC-BDD", "Zero powielania kodu klejącego i bezpieczne zamykanie sesji per scenariusz"),
                ("tests/bdd/steps/", "BDD (Cucumber)", "Wspólna biblioteka kroków Given/When/Then (auth, masterdata, ledger, sales/purchasing, assertions)", "Obie osoby korzystają z tych samych kroków w swoich scenariuszach Gherkin"),
            ]
            extra_arch_rows += [
                (
                    f"tests/bdd/features/{owner}_erp_workflows.feature & test_bdd_{owner}.py",
                    "BDD (Cucumber)",
                    f"{name}: {counted(owned_bdd(cases, owner))} ({bdd_ids(owned_bdd(cases, owner))})",
                    "Specyfikacja wykonywalna Gherkin generująca raport Cucumber JSON",
                )
                for owner, name in AUTHORS.items()
            ]
            for mod, layer_name, role, benefit in extra_arch_rows:
                architecture._tbl.append(deepcopy(architecture.rows[-1]._tr))
                for cell, value in zip(architecture.rows[-1].cells, [mod, layer_name, role, benefit]):
                    replace_cell(cell, value)

            append_cloned_section_with_table(
                document,
                document.tables[2],
                f"7. Zbiorcza tabela przypadków testowych BDD (Cucumber / Gherkin) ({len(bdd)})",
                "Tabela przedstawia scenariusze BDD zaimplementowane w Cucumber/Gherkin (pytest-bdd) "
                f"w katalogu tests/bdd/features/: {counted(bdd)} ({bdd_by_author(cases)}). "
                f"Statusy BDD w rozdziale 6 pochodzą z raportu {BDD_RESULTS} (tryb backendu: {bdd_results_mode()}).",
                [values(c) for c in bdd],
                HEADERS,
            )

        document.add_paragraph(
            f"Aktualizacja {DOC_DATE}: {len(api)} API + {len(ui)} UI + {len(bdd)} BDD (Cucumber/Gherkin), "
            "jednolite identyfikatory TC-{API|UI|BDD}-{AK|LM}-{NN}. "
            f"Definicje, architektura BDD i pokrycie: PLAN_TESTOW_API_UI.md; raport Cucumber JSON: {BDD_RESULTS}."
        )
        document.core_properties.subject = f"Wspólny katalog API, UI i BDD - {len(api)} API + {len(ui)} UI + {len(bdd)} BDD"
        document.save(ROOT / name)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--markdown-only", action="store_true")
    args = parser.parse_args()
    cases = json.loads((ROOT / "docs/test_cases.json").read_text(encoding="utf-8"))
    plan, catalogue = render_markdown(cases)
    (ROOT / "PLAN_TESTOW_API_UI.md").write_text(plan, encoding="utf-8", newline="\n")
    (ROOT / "PRZYPADKI_TESTOWE_API.md").write_text(catalogue, encoding="utf-8", newline="\n")
    if not args.markdown_only:
        write_docx(cases)
    bdd_count = sum(1 for c in cases if c["layer"] == "bdd")
    print(f"Generated shared plan/catalogue: 16 API + 8 UI + {bdd_count} BDD (Cucumber)")


if __name__ == "__main__":
    main()
