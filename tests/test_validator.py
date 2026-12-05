
import pytest
from pydantic import ValidationError

from src.validation.validator import validate_financial_row


def test_validate_financial_row():
    raw_row = {
        "page_number": 40,
        "label": "Other income (expense), net",
        "values": {
            "2026": "10,697",
            "2025": "(4,901)",
            "2024": "(1,646)",
        },
    }

    record = validate_financial_row(raw_row)

    assert record.label == "Other income (expense), net"
    assert record.values == {
        2026: 10697.0,
        2025: -4901.0,
        2024: -1646.0,
    }
    assert record.page_number == 40


def test_validate_positive_values():
    raw_row = {
        "page_number": 42,
        "label": "Total assets",
        "values": {
            "2026": "758,376",
            "2025": "619,003",
        },
    }

    record = validate_financial_row(raw_row)

    assert record.values[2026] == 758376.0
    assert record.values[2025] == 619003.0


def test_invalid_financial_value():
    raw_row = {
        "page_number": 40,
        "label": "Revenue",
        "values": {
            "2026": "12,34,56",
        },
    }

    with pytest.raises(ValueError):
        validate_financial_row(raw_row)


def test_invalid_page_number():
    raw_row = {
        "page_number": 0,
        "label": "Revenue",
        "values": {
            "2026": "100,000",
        },
    }

    with pytest.raises(ValidationError):
        validate_financial_row(raw_row)
