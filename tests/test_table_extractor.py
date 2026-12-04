
from pathlib import Path

from src.ingestion.table_extractor import extract_tables


def test_extract_tables_from_financial_report():

    pdf_path = Path("sample_data/2026_AnnualReport.pdf")

    result = extract_tables(pdf_path)

    assert result["filename"] == "2026_AnnualReport.pdf"
    assert result["total_tables"] >= 0
    assert isinstance(result["tables"], list)

    for table in result["tables"]:
        assert table["page_number"] > 0
        assert isinstance(table["data"], list)
