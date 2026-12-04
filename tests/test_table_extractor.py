
from pathlib import Path

import pytest

from src.ingestion.table_extractor import (
    extract_tables,
    extract_financial_rows,
)


PDF_PATH = Path("sample_data/2026_AnnualReport.pdf")


@pytest.fixture
def financial_extraction():
    """Extract financial data from the two statement pages."""
    return extract_financial_rows(
        PDF_PATH,
        page_numbers=[40, 42],
    )


def find_row(rows, label):
    """Find an extracted financial row by its exact label."""
    return next(
        row for row in rows
        if row["label"] == label
    )


def test_extract_tables_from_financial_report():
    result = extract_tables(PDF_PATH)

    assert result["filename"] == PDF_PATH.name
    assert result["total_tables"] >= 0
    assert isinstance(result["tables"], list)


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
