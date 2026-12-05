
from src.schemas.financial_schema import FinancialRecord
from src.validation.normalizer import normalize_financial_value


def validate_financial_row(row: dict) -> FinancialRecord:
    """
    Normalize and validate one extracted financial row.
    """

    normalized_values = {
        int(year): normalize_financial_value(value)
        for year, value in row["values"].items()
    }

    record = FinancialRecord(
        label=row["label"],
        values=normalized_values,
        page_number=row["page_number"],
    )

    return record
