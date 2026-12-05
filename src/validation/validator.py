
from src.schemas.financial_schema import FinancialRecord
from src.validation.normalizer import normalize_financial_value


def validate_financial_row(row: dict) -> FinancialRecord:
    """
    Normalize and validate one enriched financial row.

    Original labels, sections, categories and page numbers
    are preserved.
    """

    # 1. Normalize financial values
    normalized_values = {
        int(year): normalize_financial_value(value)
        for year, value in row["values"].items()
        if value is not None
    }

    # 2. Ensure at least one valid financial value exists
    if not normalized_values:
        raise ValueError(
            "Financial row contains no valid values."
        )

    # 3. Ensure unit information is available
    value_type = row.get("value_type", "unknown")
    unit = row.get("unit", "unknown")

    # 4. Create the validated financial record
    record = FinancialRecord(
        label=row["label"],
        section=row.get("section"),
        category=row.get("category", "other"),
        values=normalized_values,
        page_number=row["page_number"],
        value_type=value_type,
        unit=unit,
    )

    return record
