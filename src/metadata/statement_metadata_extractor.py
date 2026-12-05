
import re

from src.metadata.document_metadata import MetadataEvidence
from src.metadata.statement_metadata import (
    StatementMetadata,
    UnitException,
)


STATEMENT_TITLES = {
    "INCOME STATEMENTS": "income_statement",
    "COMPREHENSIVE INCOME STATEMENTS": (
        "comprehensive_income_statement"
    ),
    "BALANCE SHEETS": "balance_sheet",
    "CASH FLOWS STATEMENTS": "cash_flow_statement",
    "STATEMENTS OF CASH FLOWS": "cash_flow_statement",
    "STOCKHOLDERS' EQUITY STATEMENTS": (
        "stockholders_equity_statement"
    ),
}

YEAR_PATTERN = re.compile(r"\b(20\d{2})\b")

SCALE_PATTERN = re.compile(
    r"\(\s*In\s+"
    r"(units|thousands|millions|billions)"
    r"([^)]*)\)",
    re.IGNORECASE,
)


def normalize_title(line: str) -> str:
    """Normalize a statement title for exact matching."""

    line = line.replace("’", "'").replace("‘", "'")
    line = re.sub(r"\s+", " ", line)

    return line.strip().upper()


def extract_statement_metadata(
    pages: list[dict],
    document_currency: str | None = None,
) -> list[StatementMetadata]:
    """
    Detect financial statements and extract their metadata.

    Each page must contain:
        - page_number: physical PDF page number
        - text: extracted page text
    """

    if not pages:
        raise ValueError(
            "No PDF pages provided for statement metadata extraction."
        )

    statements = []
    detected_pages = set()

    for page in pages:
        page_number = page["page_number"]
        page_text = page.get("text", "") or ""

        # Remove empty lines before analyzing the page.
        lines = [
            line.strip()
            for line in page_text.splitlines()
            if line.strip()
        ]

        # 1. Detect the exact statement title.
        statement_type = None
        statement_title = None

        for line in lines:
            normalized_line = normalize_title(line)

            if normalized_line in STATEMENT_TITLES:
                statement_type = STATEMENT_TITLES[normalized_line]
                statement_title = line
                break

        if statement_type is None:
            continue

        if page_number in detected_pages:
            continue

        detected_pages.add(page_number)

        evidence = [
            MetadataEvidence(
                page_number=page_number,
                text=statement_title,
            )
        ]

        # 2. Extract years from the first non-empty header lines.
        header_lines = lines[:12]
        header_text = "\n".join(header_lines)

        reporting_years = sorted(
            {
                int(year)
                for year in YEAR_PATTERN.findall(header_text)
            }
        )

        if not reporting_years:
            continue

        evidence.append(
            MetadataEvidence(
                page_number=page_number,
                text=" ".join(
                    str(year) for year in reporting_years
                ),
            )
        )

        # 3. Detect reporting scale and unit exceptions.
        reporting_scale = "unknown"
        unit_exceptions = []

        scale_match = SCALE_PATTERN.search(header_text)

        if scale_match:
            reporting_scale = scale_match.group(1).lower()

            evidence.append(
                MetadataEvidence(
                    page_number=page_number,
                    text=scale_match.group(0),
                )
            )

            exception_description = scale_match.group(2).strip()
            exception_description = exception_description.lstrip(
                " ,;"
            )

            if exception_description:
                unit_exceptions.append(
                    UnitException(
                        description=exception_description,
                        evidence=MetadataEvidence(
                            page_number=page_number,
                            text=scale_match.group(0),
                        ),
                    )
                )

        # 4. Build the statement metadata.
        statements.append(
            StatementMetadata(
                statement_type=statement_type,
                page_number=page_number,
                reporting_years=reporting_years,
                reporting_scale=reporting_scale,
                currency=document_currency,
                unit_exceptions=unit_exceptions,
                evidence=evidence,
            )
        )

    return statements
