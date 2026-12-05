
import pytest
from pydantic import ValidationError

from src.schemas.financial_schema import FinancialRecord


def test_valid_financial_record():
    record = FinancialRecord(
        label="Total assets",
        values={
            2026: 758376.0,
            2025: 619003.0,
        },
        page_number=42,
    )

    assert record.label == "Total assets"
    assert record.values[2026] == 758376.0
    assert record.page_number == 42
    assert record.unit == "USD millions"


@pytest.mark.parametrize(
    "invalid_data",
    [
        {
            "label": "",
            "values": {2026: 100.0},
            "page_number": 42,
        },
        {
            "label": "Total assets",
            "values": {},
            "page_number": 42,
        },
        {
            "label": "Total assets",
            "values": {2026: 100.0},
            "page_number": 0,
        },
        {
            "label": "Total assets",
            "values": {2026: 100.0},
            "page_number": -1,
        },
        {
            "label": "Total assets",
            "values": {2026: 100.0},
            "page_number": 42,
            "unexpected_field": "invalid",
        },
    ],
)
def test_invalid_financial_records(invalid_data):
    with pytest.raises(ValidationError):
        FinancialRecord(**invalid_data)


def test_multiple_reporting_years():
    record = FinancialRecord(
        label="Revenue",
        values={
            2024: 245122.0,
            2025: 281724.0,
            2026: 331839.0,
        },
        page_number=40,
    )

    assert len(record.values) == 3
