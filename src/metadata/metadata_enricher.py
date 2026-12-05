
from src.metadata.statement_metadata import StatementMetadata
from src.metadata.unit_classifier import classify_financial_unit


def enrich_financial_rows(
    financial_rows: list[dict],
    statements: list[StatementMetadata],
) -> list[dict]:
    """
    Associate financial rows with statement metadata
    and classify their value types and units.
    """

    if not financial_rows:
        raise ValueError("No financial rows provided.")

    if not statements:
        raise ValueError("No statement metadata provided.")

    statements_by_page = {}

    for statement in statements:
        page_number = statement.page_number

        if page_number in statements_by_page:
            raise ValueError(
                f"Multiple statements detected on page {page_number}."
            )

        statements_by_page[page_number] = statement

    enriched_rows = []

    for row in financial_rows:
        page_number = row["page_number"]

        statement = statements_by_page.get(page_number)

        if statement is None:
            raise ValueError(
                f"No statement metadata found for page {page_number}."
            )

        enriched_row = row.copy()

        enriched_row["statement_type"] = statement.statement_type
        enriched_row["reporting_years"] = statement.reporting_years.copy()
        enriched_row["currency"] = statement.currency
        enriched_row["reporting_scale"] = statement.reporting_scale

        enriched_row["unit_exceptions"] = [
            exception.description
            for exception in statement.unit_exceptions
        ]

        unit_info = classify_financial_unit(row, statement)

        enriched_row["value_type"] = unit_info["value_type"]
        enriched_row["unit"] = unit_info["unit"]

        enriched_rows.append(enriched_row)

    return enriched_rows
