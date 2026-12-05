
from pathlib import Path

import pytest
from reportlab.pdfgen import canvas

from src.ingestion.table_extractor import (
    extract_tables,
    extract_financial_rows,
)


PDF_PATH = Path("sample_data/2026_AnnualReport.pdf")


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def financial_extraction():
    """Extract financial data from the two statement pages."""
    return extract_financial_rows(
        PDF_PATH,
        page_numbers=[40, 42],
    )


@pytest.fixture
def multi_page_financial_pdf(tmp_path):
    """
    Create a synthetic two-page financial statement PDF.

    Page 1 contains year headers.
    Page 2 continues the table without repeating year headers.
    """

    pdf_path = tmp_path / "multi_page_statement.pdf"

    pdf = canvas.Canvas(str(pdf_path))

    # --------------------------------------------------------
    # Page 1: Financial table with year headers
    # --------------------------------------------------------

    pdf.drawString(50, 750, "Revenue")
    pdf.drawString(350, 750, "2026")
    pdf.drawString(420, 750, "2025")
    pdf.drawString(490, 750, "2024")

    pdf.drawString(50, 710, "Product")
    pdf.drawString(350, 710, "100")
    pdf.drawString(420, 710, "90")
    pdf.drawString(490, 710, "80")

    pdf.drawString(50, 680, "Services")
    pdf.drawString(350, 680, "200")
    pdf.drawString(420, 680, "180")
    pdf.drawString(490, 680, "160")

    pdf.showPage()

    # --------------------------------------------------------
    # Page 2: Continuation without year headers
    # --------------------------------------------------------

    pdf.drawString(50, 750, "Total revenue")
    pdf.drawString(350, 750, "300")
    pdf.drawString(420, 750, "270")
    pdf.drawString(490, 750, "240")

    pdf.showPage()
    pdf.save()

    return pdf_path


# ============================================================
# Helper functions
# ============================================================

def find_row(rows, label):
    """Find an extracted financial row by its exact label."""
    return next(
        row for row in rows
        if row["label"] == label
    )


# ============================================================
# Basic table extraction tests
# ============================================================

def test_extract_tables_from_financial_report():
    result = extract_tables(PDF_PATH)

    assert result["filename"] == PDF_PATH.name
    assert result["total_tables"] >= 0
    assert isinstance(result["tables"], list)


# ============================================================
# Financial row extraction tests
# ============================================================

def test_extract_financial_rows_count(financial_extraction):
    assert financial_extraction["total_rows"] == 52


def test_income_statement_extraction(financial_extraction):
    rows = financial_extraction["rows"]

    revenue = find_row(rows, "Total revenue")
    net_income = find_row(rows, "Net income")

    assert revenue["page_number"] == 40

    assert revenue["values"] == {
        "2026": "331,839",
        "2025": "281,724",
        "2024": "245,122",
    }

    assert net_income["values"] == {
        "2026": "133,749",
        "2025": "101,832",
        "2024": "88,136",
    }


def test_balance_sheet_extraction(financial_extraction):
    rows = financial_extraction["rows"]

    total_assets = find_row(rows, "Total assets")
    total_liabilities = find_row(rows, "Total liabilities")

    assert total_assets["page_number"] == 42

    assert total_assets["values"] == {
        "2026": "758,376",
        "2025": "619,003",
    }

    assert total_liabilities["values"] == {
        "2026": "315,989",
        "2025": "275,524",
    }


def test_explanatory_numbers_are_preserved(financial_extraction):
    rows = financial_extraction["rows"]

    receivables = find_row(
        rows,
        "Accounts receivable, net of allowance for doubtful accounts of $1,040 and $944",
    )

    assert receivables["values"]["2026"] == "80,876"
    assert receivables["values"]["2025"] == "69,905"


def test_multiline_label_is_reconstructed(financial_extraction):
    rows = financial_extraction["rows"]

    common_stock = find_row(
        rows,
        "Common stock and paid-in capital – shares authorized 24,000; outstanding 7,427 and 7,434",
    )

    assert common_stock["values"] == {
        "2026": "117,406",
        "2025": "109,095",
    }


def test_negative_values_are_preserved(financial_extraction):
    rows = financial_extraction["rows"]

    other_income = find_row(
        rows,
        "Other income (expense), net",
    )

    assert other_income["values"]["2025"] == "(4,901)"
    assert other_income["values"]["2024"] == "(1,646)"


# ============================================================
# Multi-page financial table continuation tests
# ============================================================

def test_financial_table_continuation_without_year_headers(
    multi_page_financial_pdf,
):
    """
    Verify that financial rows are extracted from a continuation
    page even when year headers are not repeated.
    """

    result = extract_financial_rows(
        multi_page_financial_pdf,
        page_numbers=[1, 2],
    )

    rows = result["rows"]

    assert len(rows) == 3

    total_revenue = find_row(rows, "Total revenue")

    assert total_revenue["page_number"] == 2

    assert total_revenue["values"] == {
        "2026": "300",
        "2025": "270",
        "2024": "240",
    }
