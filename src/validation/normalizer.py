
import re


def normalize_financial_value(value: str) -> float:
    """
    Convert a financial value from PDF text into a float.
    Supports thousands separators, decimals and parentheses.
    """

    if not isinstance(value, str):
        raise TypeError("Financial value must be a string.")

    value = value.strip()

    if not value:
        raise ValueError("Financial value cannot be empty.")

    is_negative = value.startswith("(") and value.endswith(")")

    if is_negative:
        value = value[1:-1].strip()

    value = value.replace("$", "").strip()

    # Accept either:
    # 123456
    # 123,456
    # 123,456.78
    # 123.45
    valid_number = re.fullmatch(
        r"(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?",
        value,
    )

    if not valid_number:
        raise ValueError(f"Invalid financial value: {value}")

    number = float(value.replace(",", ""))

    return -number if is_negative else number
