"""
Generate the official Test Execution Report (Raport z wykonania testów) for Tasks 2 & 3
in both Microsoft Word (.docx) and PDF (.pdf) formats, strictly following the course template
(`Szablony_dokumentow_jakosc_w_procesie_wytwarzania_oprogramowania.docx`).

Outputs:
    - Raport_z_Testow_ERPSystem.docx
    - Raport_z_Testow_ERPSystem.pdf
"""

from __future__ import annotations

import html
from pathlib import Path
from typing import Sequence

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.shared import Cm, Pt, RGBColor
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUT_DOCX = ROOT / "Raport_z_Testow_ERPSystem.docx"
OUT_PDF = ROOT / "Raport_z_Testow_ERPSystem.pdf"

# Visual design tokens (aligned with Plan_Testow_ERPSystem_Nowy.docx)
PRIMARY_HEX = "123F3C"
PRIMARY_RGB = RGBColor(0x12, 0x3F, 0x3C)
ACCENT_RGB = RGBColor(0x16, 0x4E, 0x4A)
TEXT_RGB = RGBColor(0x1E, 0x29, 0x3B)
MUTED_RGB = RGBColor(0x64, 0x74, 0x8B)
BORDER_HEX = "CBD5E1"
ZEBRA_HEX = "F4F7F7"
CALLOUT_BG_HEX = "EDF5F4"
PASS_BG_HEX = "DCFCE7"
PASS_TEXT_RGB = RGBColor(0x16, 0x65, 0x34)


# ==============================================================================
# DOCX Low-level Styling Helpers
# ==============================================================================


def set_cell_shading(cell, hex_color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    for existing in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(existing)
    tc_pr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top: int = 80, bottom: int = 80, left: int = 110, right: int = 110) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_table_borders(table: Table, border_color: str = BORDER_HEX) -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{PRIMARY_HEX}"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{PRIMARY_HEX}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f"</w:tblBorders>"
    )
    tbl_pr.append(borders)


def set_paragraph_bottom_border(paragraph: Paragraph, color: str = PRIMARY_HEX, sz: str = "12") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color}"/>'
        f"</w:pBdr>"
    )
    p_pr.append(p_bdr)


def add_field(run, field_text: str) -> None:
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {field_text} "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_end)


def configure_document(doc: Document) -> None:
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(1.8)
        section.bottom_margin = Cm(1.8)
        section.left_margin = Cm(1.6)
        section.right_margin = Cm(1.6)
        section.different_first_page_header_footer = True

        # Running header on pages 2+
        hdr = section.header
        hp = hdr.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("Raport z wykonania testów — Manufacturing ERP (Zadania 2 i 3) | RAP-ERP-2026-12-08-01")
        hrun.font.name = "Calibri"
        hrun.font.size = Pt(8.5)
        hrun.font.color.rgb = MUTED_RGB

        # Running footer with page numbers on pages 2+
        ftr = section.footer
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for text_chunk, field in (
            ("Jakość w procesie wytwarzania oprogramowania  •  Strona ", None),
            ("", "PAGE"),
            (" z ", None),
            ("", "NUMPAGES"),
        ):
            r = fp.add_run(text_chunk)
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            r.font.color.rgb = MUTED_RGB
            if field:
                add_field(r, field)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = TEXT_RGB
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.18


def add_section_heading(doc: Document, text: str) -> Paragraph:
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 1"]
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = PRIMARY_RGB
    set_paragraph_bottom_border(p, color="CBD5E1", sz="6")
    return p


def add_sub_heading(doc: Document, text: str) -> Paragraph:
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 2"]
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)
    r.font.bold = True
    r.font.color.rgb = ACCENT_RGB
    return p


def add_body_p(doc: Document, text: str, *, bold_prefix: str | None = None) -> Paragraph:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.18
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.5)
        rb.font.bold = True
        rb.font.color.rgb = PRIMARY_RGB
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = TEXT_RGB
    return p


def add_bullet(doc: Document, lead: str, body: str) -> Paragraph:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    if lead:
        r1 = p.add_run(lead)
        r1.font.name = "Calibri"
        r1.font.size = Pt(10)
        r1.font.bold = True
        r1.font.color.rgb = TEXT_RGB
    r2 = p.add_run(body)
    r2.font.name = "Calibri"
    r2.font.size = Pt(10)
    r2.font.color.rgb = TEXT_RGB
    return p


def add_callout(doc: Document, title: str, text: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(17.8)
    set_cell_shading(cell, CALLOUT_BG_HEX)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=140)
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_pr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="B7D4D1"/>'
            f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="B7D4D1"/>'
            f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{PRIMARY_HEX}"/>'
            f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="B7D4D1"/>'
            f"</w:tcBorders>"
        )
    )
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    rt = p.add_run(title + "\n")
    rt.font.name = "Calibri"
    rt.font.size = Pt(10.5)
    rt.font.bold = True
    rt.font.color.rgb = PRIMARY_RGB
    rb = p.add_run(text)
    rb.font.name = "Calibri"
    rb.font.size = Pt(9.8)
    rb.font.color.rgb = TEXT_RGB
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_styled_table(
    doc: Document,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths_cm: Sequence[float],
    *,
    font_size: float = 9.0,
    status_col_index: int | None = None,
) -> Table:
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    # Header row with tblHeader & cantSplit
    hdr_row = table.rows[0]
    hdr_tr_pr = hdr_row._tr.get_or_add_trPr()
    hdr_tr_pr.append(OxmlElement("w:tblHeader"))
    hdr_tr_pr.append(OxmlElement("w:cantSplit"))

    for idx, title in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = Cm(col_widths_cm[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, PRIMARY_HEX)
        set_cell_margins(cell, top=85, bottom=85, left=90, right=90)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx == status_col_index else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(title)
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        row = table.add_row()
        tr_pr = row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
        bg = ZEBRA_HEX if r_idx % 2 == 1 else "FFFFFF"

        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_margins(cell, top=65, bottom=65, left=85, right=85)

            is_status_pass = status_col_index is not None and c_idx == status_col_index and str(val).upper().startswith("PASS")
            set_cell_shading(cell, PASS_BG_HEX if is_status_pass else bg)

            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            if is_status_pass:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER

            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            if is_status_pass:
                r.font.bold = True
                r.font.color.rgb = PASS_TEXT_RGB
            elif c_idx == 0:
                r.font.bold = True
                r.font.color.rgb = PRIMARY_RGB
            else:
                r.font.color.rgb = TEXT_RGB

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)
    return table


# ==============================================================================
# Report Data (Tasks 2 & 3 — 16 API + 8 Frontend UI = 24 Tests, Live Java Run)
# ==============================================================================

TEST_EXECUTION_ROWS: list[tuple[str, str, str, str, str, str]] = [
    # --- ZADANIE 2: REST API — Aleksander Kaźmierczak (8 testów) ---
    (
        "SC-REP-01\nRaport uzgodnienia Hero Check\n(Zadanie 2 — API)",
        "TC-API-AK-01\nGET /api/reporting/reconciliation\n(Happy Path, P0)\nAleksander Kaźmierczak",
        "HTTP 200 OK; poprawny JSON zgodny z ReconciliationReportModel; flagi healthy=True i trialBalanceBalanced=True; dla każdej podksięgi subledger == glControl (Decimal).",
        "HTTP 200 OK; healthy=True, trialBalanceBalanced=True; wszystkie podksięgi (1310, 1330, 2100, 1200) uzgodnione co do grosza; konta przejściowe wyzerowane.",
        "PASSED",
        "Wykonano na żywym Spring Boot (:8080) + PostgreSQL 16; brak modyfikacji stanu bazy.",
    ),
    (
        "SC-INV-01\nKartoteki towarowe Master Data\n(Zadanie 2 — API)",
        "TC-API-AK-02\nGET /api/masterdata/items/by-sku\n(Happy Path, P1)\nAleksander Kaźmierczak",
        "HTTP 200 OK; zwrócony DTO ItemResponseModel zgodny z utworzonym przez fixturę seeded_item rekordem (id, sku, name, itemType=RAW, standardCost).",
        "HTTP 200 OK; pełna zgodność pól id, sku, name, itemType oraz standardCost (Decimal) z rekordem utworzonym w bazie.",
        "PASSED",
        "Zweryfikowano poprawny enum ItemType.RAW i deterministyczny seed fixtury.",
    ),
    (
        "SC-ERR-01\nKontrakt błędów RFC 9457\n(Zadanie 2 — API)",
        "TC-API-AK-03\nGET /api/masterdata/items/{id}\n(Negative Path, P2)\nAleksander Kaźmierczak",
        "HTTP 404 Not Found dla id=999999999; nagłówek application/problem+json; ProblemDetailModel ze status=404, title='Not Found' i niepustym detail.",
        "HTTP 404 Not Found w formacie RFC 9457 (application/problem+json, status=404, title='Not Found').",
        "PASSED",
        "Brak wycieku stack trace; ustrukturyzowany kontrakt błędu zachowany.",
    ),
    (
        "SC-IAM-01\nMacierz uprawnień RBAC\n(Zadanie 2 — API)",
        "TC-API-AK-04\nGET /api/audit\n(Negative Path, P1)\nAleksander Kaźmierczak",
        "HTTP 403 Forbidden dla roli GUEST (brak ROLE_ADMIN); RFC 9457 ProblemDetailModel ze status=403, title='Forbidden' i informacją o braku uprawnień.",
        "HTTP 403 Forbidden (application/problem+json, title='Forbidden', detail zawiera 'permission'); logi audytu chronione.",
        "PASSED",
        "Spring Security skutecznie blokuje odczyt rejestru audytu przez GUEST.",
    ),
    (
        "SC-IAM-01\nZarządzanie kontrahentami\n(Zadanie 2 — API)",
        "TC-API-AK-05\nPOST /api/masterdata/partners\n(Happy Path, P1)\nAleksander Kaźmierczak",
        "HTTP 201 Created; PartnerResponseModel z id>0, active=True, vendor=True, customer=True, paymentTermsDays=45; rekord dostępny przez GET /partners/{id}.",
        "HTTP 201 Created; wygenerowany kontrahent PRT-... zapisany w PostgreSQL i potwierdzony kontrolnym zapytaniem GET 200 OK.",
        "PASSED",
        "Pełna idempotentność dzięki unikalnym kodom z TestDataFactory.",
    ),
    (
        "SC-GL-01\nIntegralność podwójnego zapisu\n(Zadanie 2 — API)",
        "TC-API-AK-06\nPOST /api/ledger/journal-entries\n(Happy Path, P0)\nAleksander Kaźmierczak",
        "HTTP 201 Created; dekret status='POSTED', totalDebit == totalCredit == 350.0000 (Decimal); bilans próbny (GET /trial-balance) pozostaje balanced=True.",
        "HTTP 201 Created; status='POSTED', entryNo>0, Dt=350.0000 == Ct=350.0000; bilans próbny zachowuje równowagę (balanced=True).",
        "PASSED",
        "Zgodność schematu TrialBalanceLine (code/name/totalDebit/totalCredit) potwierdzona.",
    ),
    (
        "SC-GL-01\nIntegralność podwójnego zapisu\n(Zadanie 2 — API)",
        "TC-API-AK-07\nPOST /api/ledger/journal-entries\n(Negative Path, P0)\nAleksander Kaźmierczak",
        "HTTP 422 Unprocessable Content/Entity dla asymetrycznego dekretu (Dt 100.0000 != Ct 95.0000); rollback transakcji — brak zmiany sum bilansu próbnego.",
        "HTTP 422 (RFC 9457, title='Unprocessable Content'); sumy totalDebit i totalCredit w bilansie próbnym pozostały identyczne.",
        "PASSED",
        "Kluczowy niezmiennik księgowy zweryfikowany na transakcji PostgreSQL.",
    ),
    (
        "SC-O2C-01 / SC-ERR-01\nWalidacja zamówienia sprzedaży\n(Zadanie 2 — API)",
        "TC-API-AK-08\nPOST /api/sales/sales-orders\n(Negative Path, P2)\nAleksander Kaźmierczak",
        "HTTP 400 Bad Request dla pustego JSON {}; RFC 9457 ProblemDetailModel ze status=400, title='Bad Request' i niepustym opisem brakujących pól.",
        "HTTP 400 Bad Request (application/problem+json, title='Bad Request'); nie utworzono uszkodzonego zamówienia.",
        "PASSED",
        "Walidacja adnotacji @NotNull / @NotEmpty w SalesController działa poprawnie.",
    ),
    # --- ZADANIE 2: REST API — Łukasz Murza (8 testów) ---
    (
        "SC-IAM-01\nUwierzytelnienie i profil JWT\n(Zadanie 2 — API)",
        "TC-API-LM-01\nGET /api/auth/me\n(Happy Path, P1)\nŁukasz Murza",
        "HTTP 200 OK; CurrentUserResponseModel z username='admin' i pełnym zestawem ról {ADMIN, ACCOUNTANT, HR, SALES, WAREHOUSE}.",
        "HTTP 200 OK; zwrócony profil admin z dokładnie 5 oczekiwanymi rolami RBAC.",
        "PASSED",
        "Token JWT z SecurityConfig poprawnie mapuje role na profil użytkownika.",
    ),
    (
        "SC-INV-01\nWycena zapasów magazynowych\n(Zadanie 2 — API)",
        "TC-API-LM-02\nGET /api/inventory/items/1/on-hand\n(Happy Path, P1)\nŁukasz Murza",
        "HTTP 200 OK; 5 pól (itemId=1, sku='RM-DEMO', onHandQty>0, avgUnitCost>0, totalValue); zachowany wzór totalValue == onHandQty * avgUnitCost (Decimal).",
        "HTTP 200 OK; RM-DEMO: onHandQty=50.000000, avgUnitCost=10.000000, totalValue=500.0000 (zgodne z iloczynem Decimal).",
        "PASSED",
        "Skorygowano asercję z sztywnego mocka (100) na niezmiennik rachunkowy żywej bazy (50).",
    ),
    (
        "SC-ERR-01\nKontrakt błędów RFC 9457\n(Zadanie 2 — API)",
        "TC-API-LM-03\nGET /api/masterdata/items/by-sku\n(Negative Path, P2)\nŁukasz Murza",
        "HTTP 404 Not Found dla nieistniejącego SKU 'LUK-NONEXISTENT-SKU'; RFC 9457 ProblemDetailModel z title='Not Found' i wzmianką o SKU.",
        "HTTP 404 Not Found (application/problem+json, title='Not Found', detail wskazuje brakujący SKU).",
        "PASSED",
        "Brak zmian w bazie danych; poprawny format błędu.",
    ),
    (
        "SC-IAM-01\nOchrona przed dostępem bez tokenu\n(Zadanie 2 — API)",
        "TC-API-LM-04\nGET /api/auth/me\n(Negative Path, P1)\nŁukasz Murza",
        "HTTP 401 Unauthorized przy braku nagłówka Authorization; RFC 9457 ProblemDetailModel z title='Unauthorized' i detail='Authentication required'.",
        "HTTP 401 Unauthorized (application/problem+json, detail='Authentication required').",
        "PASSED",
        "Brak nagłówka WWW-Authenticate — zgodność z założeniem SPA.",
    ),
    (
        "SC-INV-01\nTworzenie towarów Master Data\n(Zadanie 2 — API)",
        "TC-API-LM-05\nPOST /api/masterdata/items\n(Happy Path, P1)\nŁukasz Murza",
        "HTTP 201 Created; ItemResponseModel z id>0 oraz dokładnymi wartościami Decimal (42.750000, 7.000000, 21.000000); potwierdzenie odczytem GET /items/{id}.",
        "HTTP 201 Created; towar utworzony w PostgreSQL i potwierdzony odczytem GET 200 OK.",
        "PASSED",
        "Unikalny kod SKU z fabryki zapobiega konfliktom przy powtórzeniach.",
    ),
    (
        "SC-INV-01\nZarządzanie magazynami\n(Zadanie 2 — API)",
        "TC-API-LM-06\nPOST /api/masterdata/warehouses\n(Happy Path, P2)\nŁukasz Murza",
        "HTTP 201 Created; WarehouseResponseModel z active=True i nadanym id>0; nowy magazyn widoczny na liście GET /api/masterdata/warehouses.",
        "HTTP 201 Created; aktywny magazyn 'Lukasz Test Warehouse' zapisany i odnaleziony na liście.",
        "PASSED",
        "Zweryfikowano trwałość w bazie danych.",
    ),
    (
        "SC-P2P-01 / SC-ERR-01\nIntegralność referencyjna PO\n(Zadanie 2 — API)",
        "TC-API-LM-07\nPOST /api/purchasing/purchase-orders\n(Negative Path, P1)\nŁukasz Murza",
        "HTTP 400 Bad Request dla nieistniejącego/niedostawczego partnerId=999999999; RFC 9457 z title='Bad Request' i detail wskazującym partnera.",
        "HTTP 400 Bad Request (detail='partner 999999999 is not a vendor'); zamówienie zakupu nie zostało utworzone.",
        "PASSED",
        "Skorygowano oczekiwany kod z mocka (404) na rzeczywisty kontrakt Spring Boot (400).",
    ),
    (
        "SC-IAM-01\nOdrzucenie błędnych poświadczeń\n(Zadanie 2 — API)",
        "TC-API-LM-08\nPOST /api/auth/login\n(Negative Path, P1)\nŁukasz Murza",
        "HTTP 401 Unauthorized dla błędnego loginu/hasła; RFC 9457 z title='Unauthorized' i detail='Authentication required'; brak wydanego tokenu.",
        "HTTP 401 Unauthorized (application/problem+json, detail='Authentication required').",
        "PASSED",
        "Dopasowano tekst szczegółu do SecurityConfig.java; zachowano bezpieczeństwo logowania.",
    ),
    # --- ZADANIE 3: FRONTEND UI — Aleksander Kaźmierczak (4 testy) ---
    (
        "SC-REP-01\nRaport uzgodnienia Hero Check\n(Zadanie 3 — UI)",
        "TC-UI-AK-01\nDashboard (/) — ReconciliationHero\n(Happy Path, P0)\nAleksander Kaźmierczak",
        "Po zalogowaniu jako accountant Dashboard wyświetla tożsamość ACCOUNTANT, nagłówek 'Books reconcile', badge 'Trial balance balanced', ikony 'Reconciled' dla podksiąg i 'Cleared' dla kont przejściowych.",
        "Dashboard wyrenderował 'Books reconcile', 'Trial balance balanced', 4 podksięgi ze statusem 'Reconciled' oraz 3 konta przejściowe 'Cleared'.",
        "PASSED",
        "Playwright + Edge przeciwko React 19 SPA połączonemu z żywym Spring Boot (:8080).",
    ),
    (
        "SC-IAM-01\nMacierz uprawnień RBAC w UI\n(Zadanie 3 — UI)",
        "TC-UI-AK-02\nAppShell & /audit (ForbiddenPage)\n(Negative Path, P1)\nAleksander Kaźmierczak",
        "Po wejściu jako GUEST link 'Audit Trail' jest ukryty w menu bocznym; bezpośrednia nawigacja na /audit renderuje ekran 403 Forbidden; 'Back to dashboard' wraca na '/'.",
        "Link 'Audit Trail' ukryty; bezpośrednie /audit zablokowane przez <RequireRole role='ADMIN'> (ekran 403); powrót na '/' działa poprawnie.",
        "PASSED",
        "Pełna spójność ochrony RBAC między backendem (403) i frontendem SPA.",
    ),
    (
        "SC-IAM-01\nTworzenie kontrahenta w UI\n(Zadanie 3 — UI)",
        "TC-UI-AK-03\nMaster Data (/masterdata) — Partners\n(Happy Path, P1)\nAleksander Kaźmierczak",
        "Zalogowany ADMIN tworzy kontrahenta w modalu 'New partner' (Vendor+Customer, 45 dni); toast 'Partner PRT-... created'; wiersz widoczny w tabeli UI i potwierdzony w API.",
        "Modal zapisał kontrahenta, wyświetlono toast, wiersz odnaleziono w tabeli DataTable (z obsługą paginacji) oraz potwierdzono w GET /api/masterdata/partners.",
        "PASSED",
        "Weryfikacja end-to-end UI → REST API → PostgreSQL.",
    ),
    (
        "SC-GL-01\nStrażnik podwójnego zapisu w UI\n(Zadanie 3 — UI)",
        "TC-UI-AK-04\nLedger (/ledger) — ManualEntryPanel\n(Negative + Happy, P0)\nAleksander Kaźmierczak",
        "Dla asymetrii 100.00 / 95.00 UI pokazuje badge 'Unbalanced' i blokuje 'Post entry' (disabled); po wyrównaniu na 350.00 / 350.00 badge zmienia się na 'Balanced', wpis księguje się z toastem, a bilans API pozostaje zbilansowany.",
        "Badge 'Unbalanced' i blokada przycisku zadziałały poprawnie; po korekcie na 350.00 dekret zaksięgowany ('Journal entry #... posted'), bilans API balanced=True.",
        "PASSED",
        "Weryfikacja zarówno ochrony po stronie klienta, jak i równowagi księgi w backendzie.",
    ),
    # --- ZADANIE 3: FRONTEND UI — Łukasz Murza (4 testy) ---
    (
        "SC-IAM-01\nTryb tylko do odczytu GUEST w UI\n(Zadanie 3 — UI)",
        "TC-UI-LM-01\nMaster Data / Partners\n(Negative Path, P1)\nŁukasz Murza",
        "Zalogowany GUEST widzi w tabeli konkretny kod i nazwę kontrahenta pobranego z API, ale nie ma przycisku 'New partner' ani dostępu do modalu tworzenia.",
        "Konkretny kontrahent z API odnaleziony i widoczny w tabeli; liczba przycisków 'New partner' i okien dialogowych wynosi 0.",
        "PASSED",
        "Naprawiono race condition skeletonów i iterowanie po paginacji >25 wierszy w MasterDataPage.",
    ),
    (
        "SC-GL-03\nOdwracanie zapisów — brak wpisu\n(Zadanie 3 — UI)",
        "TC-UI-LM-02\nLedger / Reversal\n(Negative Path, P1)\nŁukasz Murza",
        "Dla nieistniejącego numeru wpisu 999999999 kliknięcie 'Load' zwraca GET 404, pokazuje komunikat 'No entry #999999999', nie renderuje formularza storna i nie wysyła żadnego POST.",
        "Otrzymano GET 404, wyświetlono komunikat 'No entry #999999999', formularz storna nie pojawił się, zarejestrowano 0 żądań POST do /api/ledger/.",
        "PASSED",
        "Przypadek odrębny od TC-UI-AK-04; potwierdzono brak niepożądanych zapisów.",
    ),
    (
        "SC-P2P-01\nWalidacja pozycji zamówienia PO\n(Zadanie 3 — UI)",
        "TC-UI-LM-03\nPurchasing / Purchase orders\n(Negative Path, P1)\nŁukasz Murza",
        "Po wybraniu dostawcy i pozostawieniu pustej pozycji kliknięcie 'Create' pokazuje komunikat 'Add at least one complete line', modal pozostaje otwarty, a POST nie zostaje wysłany.",
        "Wyświetlono błąd walidacji 'Add at least one complete line', modal pozostał otwarty, przechwycono 0 żądań POST /api/purchasing/purchase-orders.",
        "PASSED",
        "Walidacja formularza UI skutecznie chroni backend przed niekompletnymi zamówieniami.",
    ),
    (
        "SC-REP-01\nPrezentacja bilansu próbnego w UI\n(Zadanie 3 — UI)",
        "TC-UI-LM-04\nReporting / Trial balance\n(Happy Path, P1)\nŁukasz Murza",
        "Zakładka Trial balance pobiera GET 200 /api/reporting/trial-balance i renderuje w tabeli zgodny status Balanced/Unbalanced, sumy Winien/Ma w stopce oraz dane pierwszego konta (formatowanie 2 miejsca po przecinku).",
        "Przechwycono GET 200; oznaczenie 'Balanced', sumy stopki oraz nazwa i kwoty pierwszego konta w tabeli UI zgadzają się 1:1 z odpowiedzią API.",
        "PASSED",
        "Test bez stubów — bezpośrednia weryfikacja zgodności danych finansowych API ↔ UI.",
    ),
]


# ==============================================================================
# Build DOCX Document
# ==============================================================================


def build_docx() -> None:
    doc = Document()
    configure_document(doc)

    # --- TITLE HEADER / METADATA BLOCK ---
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(6)
    title_p.paragraph_format.space_after = Pt(4)
    rt = title_p.add_run("RAPORT Z WYKONANIA TESTÓW")
    rt.font.name = "Calibri"
    rt.font.size = Pt(22)
    rt.font.bold = True
    rt.font.color.rgb = PRIMARY_RGB

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_p.paragraph_format.space_after = Pt(12)
    rs = sub_p.add_run(
        "System Manufacturing ERP — Podsumowanie testów REST API (Zadanie 2) oraz Frontend UI (Zadanie 3)"
    )
    rs.font.name = "Calibri"
    rs.font.size = Pt(11.5)
    rs.font.italic = True
    rs.font.color.rgb = ACCENT_RGB
    set_paragraph_bottom_border(sub_p, color=PRIMARY_HEX, sz="12")

    # Document metadata card table
    add_styled_table(
        doc,
        ["Atrybut dokumentu", "Wartość"],
        [
            ["Identyfikator raportu", "RAP-ERP-2026-12-08-01"],
            ["Przedmiot", "Jakość w procesie wytwarzania oprogramowania (Politechnika Łódzka)"],
            ["Prowadzący", "mgr inż. Michał Pawlak, mgr inż. Krzysztof Stępień"],
            ["Testowany system (SUT)", "Manufacturing ERP (Backend: Spring Boot 4.1 / OpenJDK 21 / PostgreSQL 16; Frontend: React 19 / TypeScript / Mantine v9)"],
            ["Zespół testerski", "Aleksander Kaźmierczak (251544) — Osoba 1\nŁukasz Murza (251592) — Osoba 2"],
            ["Zakres raportu", "Zadanie 2 (16 testów REST API) oraz Zadanie 3 (8 testów Frontend UI) — łącznie 24 przypadki testowe (+ informacyjnie 6 scenariuszy BDD z Zadania 5)"],
            ["Data ostatniego pełnego wykonania", "07.12.2026 (tryb --backend-mode live przeciwko http://localhost:8080)"],
            ["Data sporządzenia raportu / Wersja", "08.12.2026  •  Wersja 1.0 (Finalna)"],
            ["Wynik końcowy (Zadania 2 i 3)", "24 / 24 PASSED (100% zdawalności) — rekomendacja: AKCEPTACJA testowanego zakresu"],
        ],
        [5.8, 12.0],
        font_size=9.5,
    )

    add_callout(
        doc,
        "Streszczenie wykonawcze (Executive Summary)",
        "Wszystkie 24 przypadki testowe zaplanowane i zaimplementowane w ramach Zadań 2 (16 testów REST API) oraz 3 "
        "(8 testów Frontend E2E) zostały wykonane przeciwko rzeczywistemu środowisku systemu Manufacturing ERP "
        "(Spring Boot + PostgreSQL 16 + React 19 SPA w przeglądarce Playwright/Edge). Po usunięciu 4 rozbieżności "
        "wykrytych w trakcie integracji ze środowiskiem live osiągnięto 100% wykonania (24/24) oraz 100% zdawalności "
        "(24/24 PASSED) przy zerowej liczbie otwartych defektów krytycznych (P0/P1) w testowanym systemie.",
    )

    # --- SECTION 1: PODSUMOWANIE ---
    add_section_heading(doc, "1. Podsumowanie")
    add_body_p(
        doc,
        "Niniejszy dokument stanowi zbiorczy raport z wykonania automatycznych testów funkcjonalnych, kontraktowych "
        "oraz interfejsu użytkownika systemu Manufacturing ERP, zrealizowanych przez dwuosobowy zespół w ramach "
        "Zadań 2 (testy REST API) oraz 3 (testy Frontend UI). Cały zestaw testowy został zbudowany jako jeden spójny "
        "projekt inżynieryjny w technologii Python 3.14 + Pytest + HTTPX + Pydantic v2 + Playwright, przestrzegający "
        "zasad DRY (Don't Repeat Yourself), SRP (Single Responsibility Principle) oraz wzorca Page Object Model (POM).",
    )
    add_sub_heading(doc, "1.1. Co było testowane")
    add_bullet(
        doc,
        "Warstwa REST API (Zadanie 2 — 16 przypadków, po 8 na osobę): ",
        "uwierzytelnianie JWT (/api/auth/login, /api/auth/me), kontrola dostępu RBAC (role ADMIN, ACCOUNTANT, WAREHOUSE, SALES, GUEST), "
        "kartoteki Master Data (towary, kontrahenci, magazyny), zasada podwójnego zapisu w Księdze Głównej (zapis zbilansowany "
        "i atomowe odrzucenie asymetrycznego dekretu 422), raport uzgodnienia Hero Check (/api/reporting/reconciliation), "
        "wycena zapasów (/api/inventory/items/{id}/on-hand), walidacja zamówień zakupu i sprzedaży oraz kontrakt błędów RFC 9457 (application/problem+json).",
    )
    add_bullet(
        doc,
        "Warstwa Frontend UI (Zadanie 3 — 8 przypadków, po 4 na osobę): ",
        "rzeczywiste logowanie przez formularz /login i tryb gościa, prezentacja kafelków KPI i sekcji ReconciliationHero na Dashboardzie (/), "
        "egzekwowanie uprawnień RBAC w nawigacji bocznej AppShell oraz na trasie /audit (ekran 403 Forbidden), tryb tylko do odczytu "
        "dla roli GUEST w tabeli kontrahentów, tworzenie kontrahenta przez modal z weryfikacją zapisu w PostgreSQL, strażnik "
        "równowagi (Unbalanced/Balanced) w ManualEntryPanel, obsługa nieistniejącego wpisu w zakładce Reversal, walidacja "
        "niekompletnej pozycji zamówienia zakupu oraz zgodność tabeli Trial Balance z rzeczywistą odpowiedzią API.",
    )
    add_bullet(
        doc,
        "Środowisko uruchomieniowe: ",
        "Windows 11, PostgreSQL 16 (kontener Docker test-pg na porcie 5432), Spring Boot 4.1 (OpenJDK 21 na porcie 8080 z profilem seed), "
        "zbudowany produkcyjnie frontend React 19 + Mantine v9 (ERPSystem/frontend/dist serwowany przez ErpFrontendSpaServer z reverse-proxy /api/*) "
        "oraz przeglądarka Microsoft Edge sterowana przez Playwright 1.64.",
    )
    add_sub_heading(doc, "1.2. Ograniczenia testów")
    add_bullet(
        doc,
        "Brak metod HTTP PUT i DELETE w SUT: ",
        "system Manufacturing ERP jest architektonicznie niezmienny (append-only / immutable ledger) — korekty wykonuje się dokumentami "
        "stornowania (POST .../reverse), dlatego testy API obejmują wyłącznie realnie dostępne metody GET oraz POST.",
    )
    add_bullet(
        doc,
        "Zakres środowiskowy i niefunkcjonalny: ",
        "testy uruchomiono na pojedynczej instancji lokalnej w przeglądarce opartej o silnik Chromium (Microsoft Edge, rozdzielczość desktop 1440×900, "
        "język EN). Poza zakresem Zadań 2 i 3 pozostały testy obciążeniowe/współbieżności (SC-INV-02), automatyczny audyt WCAG AA (axe-core), "
        "testy penetracyjne oraz pełne cykle rozliczeniowe (fakturowanie, płatności, zamknięcie roku i moduł HR/Payroll).",
    )
    add_bullet(
        doc,
        "Charakter danych w bazie testowej: ",
        "testy zapisu (POST oraz tworzenie w UI) dopisują unikalne rekordy do współdzielonej bazy PostgreSQL (brak operacji DELETE); "
        "zapewniono idempotentność poprzez generowanie unikalnych kodów (TestDataFactory), ale długotrwała eksploatacja wymaga okresowego resetu bazy.",
    )

    # --- SECTION 2: ODCHYLENIA OD PLANU ---
    add_section_heading(doc, "2. Odchylenia od planu")
    add_body_p(
        doc,
        "W trakcie realizacji Zadań 2 i 3 odnotowano pięć kontrolowanych odchyleń od pierwotnego wstępnego Planu Testów "
        "(Zadanie 1). Każde odchylenie zostało udokumentowane w repozytorium i zaakceptowane na etapie realizacji projektu:",
    )
    add_styled_table(
        doc,
        ["Obszar", "Założenie w pierwotnym planie", "Stan zrealizowany (odchylenie)", "Uzasadnienie i wpływ na jakość"],
        [
            [
                "Metody HTTP w Zadaniu 2",
                "Testowanie pełnego zestawu CRUD (GET, POST, PUT, DELETE).",
                "Zaimplementowano po 4× GET i 4× POST na osobę (łącznie 8× GET + 8× POST).",
                "Architektura ERP (append-only) nie udostępnia PUT/DELETE. Odchylenie uzgodnione z prowadzącym; zachowano wymóg 8 różnych testów na osobę i podział Happy/Negative.",
            ],
            [
                "Stos technologiczny UI w Zadaniu 3",
                "Dopuszczalna dowolna technologia — pierwotnie Osoba 2 przygotowała osobną suitę w Node.js/JavaScript.",
                "Zunifikowano cały projekt w jednym stosie Python + Pytest + Playwright z wspólnym Page Object Model (tests/pages/).",
                "Eliminacja duplikacji kodu i dwóch oddzielnych runnerów; oba zestawy (24 testy) uruchamia się jedną komendą run_tests.py.",
            ],
            [
                "Przypadek TC-UI-LM-02 (eliminacja duplikacji)",
                "Wstępna wersja UI-LUK-002 powielała walidację niezbilansowanego dekretu z TC-UI-AK-04.",
                "Zastąpiono testem ujemnej ścieżki storna (Ledger / Reversal — brak wpisu 999999999, SC-GL-03).",
                "Zwiększono realne pokrycie funkcjonalne bez sztucznego duplikowania przypadków między członkami zespołu.",
            ],
            [
                "Standaryzacja ID i generacja dokumentów",
                "Ręcznie utrzymywane tabele w dwóch niezależnych plikach Word i rozbieżne prefiksy (LUK-001 / UI-LUK-001).",
                "Wprowadzono jednolity standard TC-{API|UI|BDD}-{AK|LM}-{NN}, centralny rejestr docs/test_cases.json oraz automatyczny generator i walidator.",
                "Wykluczono rozjazdy między kodem a dokumentacją; stylistyka bazowych plików Word zachowana w 100%.",
            ],
            [
                "Korekta kontraktu 3 testów API pod żywy Spring Boot",
                "Testy TC-API-LM-02, LM-07, LM-08 zakładały początkowo wartości z lokalnego symulatora (qty=100, 404 dla nieznanego dostawcy, tekst 'Invalid username or password').",
                "Dostosowano asercje i symulator do realnego Spring Boot (niezmiennik totalValue == qty * avgCost dla qty=50; 400 Bad Request 'partner ... is not a vendor'; 401 'Authentication required').",
                "Zapewniono pełną zgodność z rzeczywistym kodem produkcyjnym Javy i 100% przechodzenia w trybie --backend-mode live oraz reference.",
            ],
        ],
        [3.1, 4.3, 4.9, 5.5],
        font_size=8.6,
    )

    # --- SECTION 3: OCENA KOMPLETNOŚCI TESTÓW ---
    add_section_heading(doc, "3. Ocena kompletności testów")
    add_body_p(
        doc,
        "Kompletność procesu testowego oceniono względem wymagań Zadań 2 i 3 oraz kryteriów wyjścia zdefiniowanych "
        "w Planie Testów. Wszystkie kluczowe cele ilościowe i jakościowe dla obu etapów zostały spełnione w 100%:",
    )
    add_styled_table(
        doc,
        ["Kryterium / Zakres", "Wymóg planu", "Stan realizacji", "Pokrycie", "Ocena"],
        [
            ["Testy REST API — Aleksander Kaźmierczak", "8 różnych testów (min. 2/metodę, Happy + Negative)", "8 testów (4× GET, 4× POST; 4 Happy, 4 Negative)", "100%", "PASSED"],
            ["Testy REST API — Łukasz Murza", "8 różnych testów (min. 2/metodę, Happy + Negative)", "8 testów (4× GET, 4× POST; 4 Happy, 4 Negative)", "100%", "PASSED"],
            ["Testy Frontend UI — Aleksander Kaźmierczak", "4 przypadki UI w spójnej architekturze (POM)", "4 testy E2E Playwright (TC-UI-AK-01..04)", "100%", "PASSED"],
            ["Testy Frontend UI — Łukasz Murza", "4 przypadki UI w spójnej architekturze (POM)", "4 testy E2E Playwright (TC-UI-LM-01..04)", "100%", "PASSED"],
            ["Uruchomienie na żywym systemie (Spring Boot + PG16 + React)", "Weryfikacja wszystkich 24 testów bez mocków", "24/24 testy przeszły w trybie --backend-mode live", "100%", "PASSED"],
            ["Wspólny projekt i zasady inżynieryjne (DRY/SRP/POM)", "Jeden runner, reużywalne narzędzia dla zespołu", "run_tests.py, tests/pages/, client.py, factories.py, assertions.py", "100%", "PASSED"],
            ["Spójność dokumentacji (Markdown + DOCX)", "Aktualny Plan Testów i katalog przypadków", "Walidator tools/check-test-plan.py — 0 błędów", "100%", "PASSED"],
        ],
        [4.8, 4.3, 4.8, 1.8, 2.1],
        font_size=8.7,
        status_col_index=4,
    )
    add_body_p(
        doc,
        "Pokrycie scenariuszy biznesowych z Zadania 1: w ramach Zadań 2 i 3 pokryto (w całości lub kluczowych wycinkach) "
        "8 głównych obszarów: SC-GL-01 (integralność podwójnego zapisu — API i UI), SC-GL-03 (odwracanie zapisów — ujemna ścieżka UI), "
        "SC-IAM-01 (RBAC i uwierzytelnianie JWT — API i UI), SC-REP-01 (uzgodnienie Hero Check i bilans próbny — API i UI), "
        "SC-INV-01 (kartoteki i wycena zapasów — API), SC-P2P-01 (walidacja zamówień zakupu — API i UI), SC-O2C-01 (walidacja zamówień sprzedaży — API) "
        "oraz SC-ERR-01 (kontrakt RFC 9457 — API). Dodatkowo w repozytorium rozszerzono projekt o 6 scenariuszy BDD (Zadanie 5).",
    )

    # --- SECTION 4: CZYNNIKI OPÓŹNIAJĄCE POSTĘP ---
    add_section_heading(doc, "4. Czynniki opóźniające postęp oraz sposoby radzenia sobie z nimi")
    add_body_p(
        doc,
        "Podczas przygotowania środowiska, integracji kodu dwóch członków zespołu oraz uruchamiania testów przeciwko "
        "rzeczywistemu serwerowi Java wystąpiły następujące przeszkody techniczne. Wszystkie zostały skutecznie rozwiązane:",
    )
    add_styled_table(
        doc,
        ["Czynnik opóźniający", "Wpływ na prace", "Zastosowany sposób rozwiązania"],
        [
            [
                "Problemy sieciowe przy pobieraniu obrazu Docker (postgres:16 EOF) oraz zatrzymywanie kontenera bazy",
                "Brak dostępnej bazy PostgreSQL dla Spring Boot (status 503 na /actuator/health).",
                "Wykorzystano dostępny lokalnie obraz postgres:16-alpine oraz ustawiono politykę --restart unless-stopped dla kontenera test-pg.",
            ],
            [
                "Różnice w konfiguracji środowiska Windows / PowerShell (brak OpenJDK 21, dzielenie argumentów z dwukropkiem w mvnw.cmd)",
                "Brak możliwości bezpośredniego uruchomienia backendu Java z wiersza poleceń.",
                "Zainstalowano Microsoft OpenJDK 21 oraz przekazano konfigurację Spring Boot (datasource, profile=seed) czysto przez zmienne środowiskowe.",
            ],
            [
                "Konflikty integracji dwóch równoległych stosów (Node.js vs Python) oraz blokady zapisu .git/index.lock w sesjach roboczych",
                "Opóźnienie w scaleniu gałęzi feat/moje-testy-UI z main i ryzyko niespójnej dokumentacji.",
                "Przeniesiono wszystkie testy UI do wspólnego Python/Playwright POM, wdrożono centralny rejestr docs/test_cases.json i skrypt walidujący tools/check-test-plan.py.",
            ],
            [
                "Rozbieżności między lokalnym symulatorem a rzeczywistym backendem Spring Boot (ItemType.RAW, TrialBalanceLine, RFC 9110 'Unprocessable Content', 400 vs 404 w PO, qty=50)",
                "Początkowe niepowodzenia części testów po przełączeniu z trybu reference na żywy serwer Java.",
                "Przeanalizowano kod źródłowy kontrolerów Javy, ujednolicono modele Pydantic, zaktualizowano local_erp_server.py i dodano flagę --backend-mode live wymuszającą prawdziwy SUT.",
            ],
            [
                "Niestabilności (flaki) w komponentach Mantine v9 (PasswordInput strict mode, ukryty <input type='hidden'> w Select, race condition skeletonów i paginacja >25 wierszy)",
                "Sporadyczne niepowodzenia TC-UI-AK-04 oraz TC-UI-LM-01 po wielokrotnym dopisaniu kontrahentów do bazy.",
                "Zastąpiono niejednoznaczne selektory rolami ARIA (get_by_role('textbox')), odfiltrowano ukryte inputy oraz przebudowano find_table_row_Across_pages tak, aby czekał na zniknięcie skeletonów i iterował po wszystkich stronach paginacji.",
            ],
        ],
        [4.6, 4.8, 8.4],
        font_size=8.6,
    )

    # --- SECTION 5: WARTOŚCI MIAR W PROJEKCIE ---
    add_section_heading(doc, "5. Wartości miar w projekcie")
    add_body_p(
        doc,
        "Poniższa tabela przedstawia rzeczywiste wartości metryk jakościowych zmierzone podczas pełnego przebiegu "
        "testów w dniu 07.12.2026 przeciwko żywemu serwerowi Java Spring Boot (http://localhost:8080) oraz porównanie "
        "z progami akceptacji określonymi w Planie Testów:",
    )
    add_styled_table(
        doc,
        ["Metryka", "Próg akceptacji", "Wartość zmierzona (Zadania 2 i 3)", "Komentarz / Status"],
        [
            ["Liczba zaplanowanych i zaimplementowanych testów", "24 (16 API + 8 UI)", "24 (16 API + 8 UI)", "100% — dodatkowo 6 scenariuszy (8 wykonań) BDD w repozytorium"],
            ["Wskaźnik wykonania testów (Test Execution Rate)", "100%", "100% (24 / 24)", "Wszystkie przypadki wykonane w trybie --backend-mode live"],
            ["Wskaźnik zdawalności (Pass Rate)", "100% dla P0/P1, ≥ 95% łącznie", "100% (24 / 24 PASSED)", "Łącznie z warstwą BDD: 32 / 32 PASSED (0 błędów, 0 ostrzeżeń)"],
            ["Pokrycie dostępnych metod REST API", "100% (GET, POST)", "100% (8× GET, 8× POST)", "Równomierny podział: po 4 GET i 4 POST na każdą osobę"],
            ["Równowaga ścieżek Happy Path / Negative Path", "Min. 1 Happy + 1 Negative / metodę", "12 Happy / 12 Negative (50% / 50%)", "API: 8 Happy + 8 Negative; UI: 4 Happy/Hybrid + 4 Negative"],
            ["Czas wykonania pełnej suity live (API + UI + BDD)", "< 60 s", "13.87 s (32 testy)", "API: ~0.8 s; UI (Playwright Edge): ~11 s; BDD: ~2.1 s"],
            ["Defekty krytyczne / wysokie (P0/P1) otwarte w SUT", "0", "0", "Wszystkie badane niezmienniki finansowe i RBAC w SUT są sprawne"],
            ["Defekty wykryte i naprawione w testach / POM", "100% zamkniętych przed raportem", "4 wykryte / 4 naprawione (100%)", "3 kontrakty w test_api_lukasz.py + 1 paginacja w master_data_page.py"],
            ["Spójność rejestru, kodu i dokumentów Word", "100% zgodności ID", "100% (30 / 30 ID — OK)", "Potwierdzone automatycznie przez python tools/check-test-plan.py"],
        ],
        [5.3, 3.6, 4.1, 4.8],
        font_size=8.6,
    )

    # --- SECTION 6: RYZYKA REZYDUALNE ---
    add_section_heading(doc, "6. Ryzyka rezydualne")
    add_body_p(
        doc,
        "Pomimo 100% zdawalności zaimplementowanych przypadków testowych, po zakończeniu bieżącej fazy testowania "
        "w systemie pozostają zidentyfikowane ryzyka rezydualne wynikające z ograniczeń zakresu Zadań 2 i 3:",
    )
    add_styled_table(
        doc,
        ["ID", "Obszar ryzyka", "Prawdop. / Wpływ", "Opis ryzyka rezydualnego", "Zalecana mitygacja"],
        [
            [
                "RR-01",
                "Współbieżność i wydajność (SC-INV-02)",
                "Średnie / Wysoki",
                "Nie testowano równoległych operacji magazynowych i księgowych pod obciążeniem wielu użytkowników (ryzyko zakleszczeń lub błędów średniej ważonej).",
                "Wdrożyć testy obciążeniowe (Locust/k6) i scenariusze współbieżnych przyjęć/wydań w kolejnym etapie.",
            ],
            [
                "RR-02",
                "Nieprzetestowane etapy pełnych cykli P2P / O2C / MFG / HR",
                "Średnie / Średni",
                "Testy skupiły się na walidacji i początkowych etapach procesów (utworzenie/potwierdzenie zamówień, księgowanie ręczne); nie przetestowano E2E fakturowania, rozliczania płatności, zamknięcia roku i płac.",
                "Rozbudować pakiet BDD i API o pełne scenariusze end-to-end zamykające konta GR-IR, Deferred-COGS i WIP.",
            ],
            [
                "RR-03",
                "Przyrost danych w bazie append-only",
                "Wysokie / Niski",
                "Wielokrotne uruchamianie testów zapisu bez czyszczenia bazy powoduje narastanie liczby rekordów (np. >40 kontrahentów) i wydłuża przechodzenie paginacji UI.",
                "Uruchamiać testy regresyjne w CI na efemerycznej bazie PostgreSQL lub okresowo wywoływać scripts/reset-demo.sh.",
            ],
            [
                "RR-04",
                "Kompatybilność wieloprzeglądarek i mobile",
                "Niskie / Średni",
                "Testy Playwright wykonano wyłącznie na silniku Chromium/Edge (1440×900, język EN); nie zweryfikowano Firefox, WebKit, widoku mobilnego ani języka zh-TW.",
                "Dodać macierz projektów Playwright (Firefox, WebKit, viewport mobilny 375×812) oraz audyt axe-core (WCAG AA).",
            ],
            [
                "RR-05",
                "Bezpieczeństwo sesji i odświeżania JWT",
                "Niskie / Wysoki",
                "Nie testowano wygasania tokenów access/refresh, rotacji ciasteczek HttpOnly ani odporności na ataki wstrzykiwania (OWASP API Top 10).",
                "Dodać dedykowane testy wygasania JWT oraz statyczną/dynamiczną analizę bezpieczeństwa (ZAP / CodeQL).",
            ],
        ],
        [1.3, 3.2, 2.2, 5.7, 5.4],
        font_size=8.4,
    )

    # --- SECTION 7: PRODUKTY PROCESU TESTOWEGO ---
    add_section_heading(doc, "7. Produkty procesu testowego")
    add_body_p(
        doc,
        "W ramach prac zespołowych wytworzono kompletny, wersjonowany w repozytorium Git zestaw artefaktów inżynierskich "
        "i dokumentacyjnych:",
    )
    add_styled_table(
        doc,
        ["Produkt / Artefakt", "Lokalizacja w repozytorium", "Opis i przeznaczenie"],
        [
            ["Kod testów REST API (Zadanie 2)", "tests/test_api_aleksander.py\ntests/test_api_lukasz.py", "16 automatycznych testów API (8 Aleksander + 8 Łukasz) opartych o Pytest, HTTPX i Pydantic v2."],
            ["Kod testów Frontend UI (Zadanie 3)", "tests/test_frontend_aleksander.py\ntests/test_frontend_lukasz.py", "8 automatycznych testów E2E Playwright (4 Aleksander + 4 Łukasz) korzystających ze wspólnego POM."],
            ["Biblioteka narzędziowa i Page Object Model", "tests/client.py, models.py, factories.py, assertions.py, config.py, conftest.py, tests/pages/*.py, tests/ui/spa_server.py", "Współdzielona infrastruktura DRY/SRP: klient JWT, modele DTO, fabryka danych, asercje RFC 9457, serwer SPA/Proxy oraz 8 klas POM."],
            ["Orkiestrator uruchomień CLI", "run_tests.py, pytest.ini, requirements-test.txt", "Ujednolicone uruchamianie suity dla wybranej osoby (--suite) i warstwy (--layer api|frontend|bdd|all) w trybie live lub reference."],
            ["Warstwa BDD / Cucumber (rozszerzenie — Zadanie 5)", "tests/bdd/features/*.feature, tests/bdd/steps/*.py, tests/bdd/test_bdd_*.py", "6 scenariuszy Gherkin (8 wykonań) z typowanym BddScenarioContext i współdzieloną biblioteką kroków."],
            ["Dokumentacja Planu Testów i Katalogu", "Plan_Testow_ERPSystem_Nowy.docx (.pdf), Przypadki_Testowe_API_ERPSystem.docx, PLAN_TESTOW_API_UI.md, PRZYPADKI_TESTOWE_API.md", "Zaktualizowany Plan Testów oraz kompletny 7-kolumnowy katalog wszystkich przypadków zespołu."],
            ["Rejestr i narzędzia spójności dokumentacji", "docs/test_cases.json, tools/build-test-plan.py, tools/check-test-plan.py", "Pojedyncze źródło prawdy generujące pliki Markdown/DOCX i automatycznie weryfikujące spójność ID i autorstwa."],
            ["Automatyczne raporty z uruchomienia", "reports/api_test_report.html\nreports/cucumber_report.json", "Samowystarczalny raport HTML (pytest-html) oraz raport Cucumber JSON z ostatniego uruchomienia live (32/32 PASSED)."],
            ["Raport z wykonania testów (niniejszy dokument)", "Raport_z_Testow_ERPSystem.docx\nRaport_z_Testow_ERPSystem.pdf", "Sumaryczny raport zespołowy zgodny z oficjalnym szablonem przedmiotu, podsumowujący Zadania 2 i 3."],
        ],
        [4.5, 5.5, 7.8],
        font_size=8.5,
    )

    # --- SECTION 8: RAPORT Z AKTUALNEGO STANU TESTÓW ---
    doc.add_page_break()
    add_section_heading(doc, "8. Raport z aktualnego stanu testów")
    add_body_p(
        doc,
        "Poniższa sekcja prezentuje szczegółowe podsumowanie aktywności testowych i osiągniętych rezultatów "
        "zgodnie ze strukturą wymaganą w szablonie przedmiotu dla testów zrealizowanych w ramach Zadań 2 (REST API) oraz 3 (Frontend UI).",
    )

    add_sub_heading(doc, "8.1. Identyfikator raportu")
    add_body_p(doc, "RAP-ERP-2026-12-08-01", bold_prefix="Identyfikator: ")

    add_sub_heading(doc, "8.2. Data wykonania")
    add_body_p(
        doc,
        "07.12.2026 r. (pełny przebieg w trybie --backend-mode live przeciwko http://localhost:8080; "
        "czas całkowity: 13.87 s; data wygenerowania raportu: 08.12.2026 r.).",
        bold_prefix="Data i środowisko wykonania: ",
    )

    add_sub_heading(doc, "8.3. Tabela testów (podsumowanie Zadań 2 oraz 3 — 16 API + 8 Frontend UI)")
    add_styled_table(
        doc,
        ["Scenariusz", "Przypadki testowe", "Oczekiwane wyniki", "Aktualny wynik", "Status", "Komentarz"],
        TEST_EXECUTION_ROWS,
        [2.6, 3.3, 4.0, 3.8, 1.5, 2.6],
        font_size=7.6,
        status_col_index=4,
    )

    add_sub_heading(doc, "8.4. Adnotacja o dodatkowej warstwie BDD (Zadanie 5)")
    add_body_p(
        doc,
        "W ramach tego samego wspólnego uruchomienia na żywym serwerze Java wykonano również 6 scenariuszy BDD "
        "(8 wykonań z uwzględnieniem tabeli Examples w Scenario Outline: TC-BDD-AK-01..03 oraz TC-BDD-LM-01..03). "
        "Wszystkie 8 wykonań BDD zakończyło się statusem PASSED, co daje łącznie 32 / 32 PASSED w całym repozytorium "
        "(dowód: reports/api_test_report.html oraz reports/cucumber_report.json).",
    )

    # --- SECTION 9: WNIOSKI ---
    add_section_heading(doc, "9. Wnioski")
    add_body_p(
        doc,
        "Przeprowadzony proces testowania potwierdził wysoką jakość i spójność architektoniczną testowanego systemu "
        "Manufacturing ERP w badanym zakresie funkcjonalnym zarówno na poziomie interfejsu REST API, jak i aplikacji "
        "webowej React 19:",
    )
    add_bullet(
        doc,
        "Pozytywna ocena kluczowych niezmienników domenowych: ",
        "system rygorystycznie egzekwuje zasadę podwójnego zapisu (atomowe odrzucanie asymetrycznych dekretów kodem 422 "
        "w API oraz blokada 'Unbalanced' w UI), utrzymuje pełne uzgodnienie podksiąg z Księgą Główną (Hero Check) "
        "oraz spójnie stosuje kontrolę dostępu RBAC (401/403 w Spring Security oraz ukrywanie zasobów i ekran 403 w React SPA).",
    )
    add_bullet(
        doc,
        "Wartość weryfikacji na żywym środowisku (live vs reference): ",
        "uruchomienie pełnej suity przeciwko prawdziwemu Spring Boot + PostgreSQL 16 ujawniło 3 istotne rozbieżności "
        "kontraktowe w starszych testach pisanych pod symulator oraz 1 defekt paginacji w Page Object Model. "
        "Ich naprawa znacząco podniosła wiarygodność całej suity regresyjnej.",
    )
    add_bullet(
        doc,
        "Dojrzałość inżynieryjna wspólnego projektu testowego: ",
        "ujednolicenie technologii (Python + Pytest + Playwright), rozdzielenie odpowiedzialności (SRP/DRY/POM), "
        "automatyczna walidacja dokumentacji (tools/check-test-plan.py) i szybki czas wykonania (13.87 s dla 32 testów) "
        "pozwalają bezpośrednio włączyć przygotowaną suitę do potoku CI/CD.",
    )
    add_bullet(
        doc,
        "Rekomendacja końcowa: ",
        "system Manufacturing ERP spełnia kryteria akceptacji dla testowanego zakresu Zadań 2 i 3 (24/24 PASSED, 0 otwartych defektów P0/P1). "
        "Przed wdrożeniem produkcyjnym rekomenduje się zaadresowanie ryzyk rezydualnych RR-01..RR-05, w szczególności testów "
        "współbieżności gospodarki magazynowej, pełnych cykli fakturowania/płatności oraz automatycznego resetu bazy testowej w CI.",
    )

    doc.core_properties.title = "Raport z wykonania testów — Manufacturing ERP"
    doc.core_properties.author = "Aleksander Kaźmierczak (251544), Łukasz Murza (251592)"
    doc.core_properties.subject = "Raport z testów REST API (Zadanie 2) i Frontend UI (Zadanie 3)"
    doc.save(OUT_DOCX)
    print(f"Generated DOCX: {OUT_DOCX} ({OUT_DOCX.stat().st_size} bytes)")


# ==============================================================================
# Export DOCX -> Aesthetic PDF via Playwright (Edge)
# ==============================================================================


def iter_block_items(parent):
    for child in parent.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


def render_runs(paragraph: Paragraph) -> str:
    parts: list[str] = []
    for run in paragraph.runs:
        text = html.escape(run.text or "").replace("\n", "<br>")
        if not text:
            continue
        if run.bold and run.italic:
            parts.append(f"<strong><em>{text}</em></strong>")
        elif run.bold:
            parts.append(f"<strong>{text}</strong>")
        elif run.italic:
            parts.append(f"<em>{text}</em>")
        else:
            parts.append(text)
    if not parts:
        return html.escape(paragraph.text or "").replace("\n", "<br>")
    return "".join(parts)


def render_table_html(table: Table) -> str:
    rows = table.rows
    if not rows:
        return ""
    # Detect callout box (1x1 table)
    if len(rows) == 1 and len(rows[0].cells) == 1:
        body = "<br>".join(render_runs(p) for p in rows[0].cells[0].paragraphs if (p.text or "").strip())
        return f'<div class="callout">{body}</div>'

    col_count = len(rows[0].cells)
    css_class = "tests-table" if col_count == 6 else ("meta-table" if col_count == 2 else "std-table")
    out = [f'<table class="{css_class}">']
    for r_idx, row in enumerate(rows):
        tag = "th" if r_idx == 0 else "td"
        if r_idx == 0:
            out.append("<thead><tr>")
        elif r_idx == 1:
            out.append("<tbody><tr>")
        else:
            out.append("<tr>")
        for c_idx, cell in enumerate(row.cells):
            raw_txt = (cell.text or "").strip()
            cell_html = "<br>".join(render_runs(p) for p in cell.paragraphs if (p.text or "").strip())
            td_cls = ""
            if r_idx > 0 and raw_txt.upper() == "PASSED":
                td_cls = ' class="status-pass"'
            elif r_idx > 0 and c_idx == 0:
                td_cls = ' class="col-key"'
            out.append(f"<{tag}{td_cls}>{cell_html}</{tag}>")
        if r_idx == 0:
            out.append("</tr></thead>")
        else:
            out.append("</tr>")
    if len(rows) > 1:
        out.append("</tbody>")
    out.append("</table>")
    return "".join(out)


def export_pdf() -> None:
    from playwright.sync_api import sync_playwright

    doc = Document(str(OUT_DOCX))
    blocks: list[str] = []
    in_list = False
    is_first_p = True

    for item in iter_block_items(doc):
        if isinstance(item, Paragraph):
            text = (item.text or "").strip()
            # Preserve explicit page break before Section 8
            if "<w:br w:type=\"page\"" in item._p.xml:
                if in_list:
                    blocks.append("</ul>")
                    in_list = False
                blocks.append('<div class="page-break"></div>')
            if not text:
                continue
            style_name = (item.style.name if item.style else "").lower()
            rendered = render_runs(item)

            if "list" in style_name:
                if not in_list:
                    blocks.append("<ul>")
                    in_list = True
                blocks.append(f"<li>{rendered}</li>")
                continue

            if in_list:
                blocks.append("</ul>")
                in_list = False

            if is_first_p:
                blocks.append(f'<h1 class="doc-title">{rendered}</h1>')
                is_first_p = False
            elif text.startswith("System Manufacturing ERP — Podsumowanie"):
                blocks.append(f'<p class="doc-subtitle">{rendered}</p>')
            elif style_name.startswith("heading 1"):
                blocks.append(f"<h1>{rendered}</h1>")
            elif style_name.startswith("heading 2"):
                blocks.append(f"<h2>{rendered}</h2>")
            else:
                blocks.append(f"<p>{rendered}</p>")
        else:
            if in_list:
                blocks.append("</ul>")
                in_list = False
            blocks.append(render_table_html(item))

    if in_list:
        blocks.append("</ul>")

    html_doc = f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<title>Raport z wykonania testów — Manufacturing ERP</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 13mm 16mm 13mm;
  }}
  body {{
    font-family: "Calibri", "Segoe UI", Arial, sans-serif;
    color: #1e293b;
    font-size: 9.8pt;
    line-height: 1.42;
  }}
  .page-break {{
    page-break-before: always;
  }}
  h1.doc-title {{
    color: #123F3C;
    font-size: 20pt;
    text-align: center;
    margin: 0 0 4px 0;
    border: none;
    letter-spacing: 0.4px;
  }}
  p.doc-subtitle {{
    color: #164E4A;
    font-size: 10.5pt;
    font-style: italic;
    text-align: center;
    margin: 0 0 14px 0;
    padding-bottom: 8px;
    border-bottom: 2px solid #123F3C;
  }}
  h1 {{
    color: #123F3C;
    font-size: 13pt;
    border-bottom: 1.2px solid #cbd5e1;
    padding-bottom: 3px;
    margin: 16px 0 7px 0;
    page-break-after: avoid;
  }}
  h2 {{
    color: #164E4A;
    font-size: 10.8pt;
    margin: 11px 0 4px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 4px 0 6px 0;
    text-align: justify;
  }}
  ul {{
    margin: 4px 0 8px 18px;
    padding: 0;
  }}
  li {{
    margin: 3px 0;
    text-align: justify;
  }}
  .callout {{
    background-color: #EDF5F4;
    border: 1px solid #B7D4D1;
    border-left: 4px solid #123F3C;
    border-radius: 3px;
    padding: 9px 12px;
    margin: 10px 0 12px 0;
    font-size: 9.3pt;
    line-height: 1.4;
    page-break-inside: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 7px 0 12px 0;
    table-layout: fixed;
    word-wrap: break-word;
    overflow-wrap: anywhere;
  }}
  thead {{
    display: table-header-group;
  }}
  tr {{
    page-break-inside: avoid;
  }}
  th {{
    background-color: #123F3C;
    color: #ffffff;
    font-weight: 600;
    text-align: left;
    padding: 5.5px 6.5px;
    border-top: 1.2px solid #123F3C;
    border-bottom: 1.2px solid #123F3C;
    border-left: 0.5px solid #2b5a57;
    border-right: 0.5px solid #2b5a57;
    vertical-align: middle;
  }}
  td {{
    padding: 5px 6.5px;
    border-bottom: 0.7px solid #cbd5e1;
    border-left: 0.5px solid #e2e8f0;
    border-right: 0.5px solid #e2e8f0;
    vertical-align: top;
  }}
  tbody tr:nth-child(even) td {{
    background-color: #F4F7F7;
  }}
  td.col-key {{
    font-weight: 600;
    color: #123F3C;
  }}
  td.status-pass {{
    background-color: #DCFCE7 !important;
    color: #166534;
    font-weight: 700;
    text-align: center;
    vertical-align: middle;
  }}
  table.meta-table {{
    font-size: 9pt;
  }}
  table.meta-table th:nth-child(1), table.meta-table td:nth-child(1) {{ width: 32%; }}
  table.meta-table th:nth-child(2), table.meta-table td:nth-child(2) {{ width: 68%; }}

  table.std-table {{
    font-size: 8.3pt;
    line-height: 1.32;
  }}

  table.tests-table {{
    font-size: 7.4pt;
    line-height: 1.28;
  }}
  table.tests-table th:nth-child(1), table.tests-table td:nth-child(1) {{ width: 15%; }}
  table.tests-table th:nth-child(2), table.tests-table td:nth-child(2) {{ width: 18%; }}
  table.tests-table th:nth-child(3), table.tests-table td:nth-child(3) {{ width: 23%; }}
  table.tests-table th:nth-child(4), table.tests-table td:nth-child(4) {{ width: 21%; }}
  table.tests-table th:nth-child(5), table.tests-table td:nth-child(5) {{ width: 8%; text-align: center; }}
  table.tests-table th:nth-child(6), table.tests-table td:nth-child(6) {{ width: 15%; }}
</style>
</head>
<body>
{chr(10).join(blocks)}
</body>
</html>"""

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page()
        page.set_content(html_doc, wait_until="load")
        pdf_bytes = page.pdf(
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template=(
                '<div style="font-size:8px; color:#64748b; width:100%; text-align:right; padding-right:13mm;">'
                "Raport z wykonania testów — Manufacturing ERP (Zadania 2 i 3) | RAP-ERP-2026-12-08-01"
                "</div>"
            ),
            footer_template=(
                '<div style="font-size:8px; color:#64748b; width:100%; text-align:center;">'
                'Jakość w procesie wytwarzania oprogramowania &nbsp;•&nbsp; Strona <span class="pageNumber"></span> z <span class="totalPages"></span>'
                "</div>"
            ),
            margin={"top": "16mm", "bottom": "16mm", "left": "13mm", "right": "13mm"},
        )
        OUT_PDF.write_bytes(pdf_bytes)
        browser.close()
    print(f"Generated PDF: {OUT_PDF} ({len(pdf_bytes)} bytes)")


def main() -> None:
    build_docx()
    export_pdf()


if __name__ == "__main__":
    main()
