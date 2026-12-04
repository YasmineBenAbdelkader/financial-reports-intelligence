
from pathlib import Path

from src.ingestion.pdf_loader import load_pdf


def test_load_financial_report():

    pdf_path = Path("sample_data/2026_AnnualReport.pdf")

    result = load_pdf(pdf_path)

    assert result["filename"] == "2026_AnnualReport.pdf"
    assert result["total_pages"] > 0
    assert len(result["pages"]) == result["total_pages"]

    # At least one page should contain extracted text
    assert any(
        page["has_text"]
        for page in result["pages"]
    )
