
import pytest

from src.validation.normalizer import normalize_financial_value


@pytest.mark.parametrize(
    "raw_value, expected",
    [
        ("10,697", 10697.0),
        ("(4,901)", -4901.0),
        ("(1,646)", -1646.0),
        ("$758,376", 758376.0),
        ("18.95", 18.95),
        ("  500  ", 500.0),
    ],
)
def test_normalize_valid_financial_values(raw_value, expected):
    result = normalize_financial_value(raw_value)

    assert result == expected


@pytest.mark.parametrize(
    "raw_value",
    [
        "",
        "unknown",
        "12,34,56",
        "100 USD",
        "(4901",
        "4901)",
        "--",
    ],
)
def test_reject_invalid_financial_values(raw_value):
    with pytest.raises(ValueError):
        normalize_financial_value(raw_value)


def test_reject_non_string_values():
    with pytest.raises(TypeError):
        normalize_financial_value(4901)


def test_reject_empty_value():
    with pytest.raises(ValueError):
        normalize_financial_value("   ")
