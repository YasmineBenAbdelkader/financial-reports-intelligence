
from src.ingestion.table_extractor import extract_financial_rows
from src.validation.validator import validate_financial_row


PDF_PATH = "sample_data/2026_AnnualReport.pdf"


def test_complete_financial_extraction_pipeline():

    extraction = extract_financial_rows(
        PDF_PATH,
        page_numbers=[40, 42],
    )

    validated_records = [
        validate_financial_row(row)
        for row in extraction["rows"]
    ]

    assert extraction["total_rows"] == 52
    assert len(validated_records) == 52

    assert all(
        record.page_number in [40, 42]
        for record in validated_records
    )

    revenue = next(
        record
        for record in validated_records
        if record.label == "Total revenue"
    )

    assert revenue.values[2026] == 331839.0

    net_income = next(
        record
        for record in validated_records
        if record.label == "Net income"
    )

    assert net_income.values[2026] == 133749.0
