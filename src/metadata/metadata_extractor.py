
import re

from src.metadata.document_metadata import (
    DocumentMetadata,
    MetadataEvidence,
)


YEAR_PATTERN = re.compile(r"\b(20\d{2})\b")

MONTH_PATTERN = (
    r"January|February|March|April|May|June|"
    r"July|August|September|October|November|December"
)


def extract_document_metadata(
    pages: list[dict],
) -> DocumentMetadata:
    """
    Extract general metadata from PDF page contents.

    Each page must contain:
        - page_number: physical PDF page number
        - text: extracted page text
    """

    if not pages:
        raise ValueError(
            "No PDF pages provided for metadata extraction."
        )

    evidence = []

    currency = None
    reporting_scale = "unknown"
    fiscal_year = None
    reporting_period_end = None

    # --------------------------------------------------
    # 1. Detect currency
    # --------------------------------------------------

    for page in pages:
        page_text = page.get("text", "") or ""

        if "$" in page_text:
            currency = "USD"

            evidence.append(
                MetadataEvidence(
                    page_number=page["page_number"],
                    text="$",
                )
            )
            break

    # --------------------------------------------------
    # 2. Detect reporting scale
    # --------------------------------------------------

    scale_pattern = re.compile(
        r"\(\s*In\s+(units|thousands|millions|billions)\s*\)",
        flags=re.IGNORECASE,
    )

    for page in pages:
        page_text = page.get("text", "") or ""

        scale_match = scale_pattern.search(page_text)

        if scale_match:
            scale_value = scale_match.group(1).lower()

            reporting_scale = scale_value

            evidence.append(
                MetadataEvidence(
                    page_number=page["page_number"],
                    text=scale_match.group(0),
                )
            )
            break

    # --------------------------------------------------
    # 3. Detect fiscal year
    # --------------------------------------------------

    for page in pages:
        page_text = page.get("text", "") or ""

        year_context = re.search(
            r"\bYear\s+Ended\b",
            page_text,
            flags=re.IGNORECASE,
        )

        if year_context:
            years = [
                int(year)
                for year in YEAR_PATTERN.findall(page_text)
            ]

            if years:
                fiscal_year = max(years)

                evidence.append(
                    MetadataEvidence(
                        page_number=page["page_number"],
                        text=year_context.group(0),
                    )
                )

            break

    # --------------------------------------------------
    # 4. Detect reporting period end
    # --------------------------------------------------

    period_pattern = re.compile(
        rf"\bYear\s+Ended\s+"
        rf"({MONTH_PATTERN})\s+(\d{{1,2}})\b",
        flags=re.IGNORECASE,
    )

    for page in pages:
        page_text = page.get("text", "") or ""

        period_match = period_pattern.search(page_text)

        if period_match:
            month = period_match.group(1)
            day = period_match.group(2)

            reporting_period_end = f"{month} {day}"

            evidence.append(
                MetadataEvidence(
                    page_number=page["page_number"],
                    text=period_match.group(0),
                )
            )
            break

    # --------------------------------------------------
    # 5. Build metadata result
    # --------------------------------------------------

    return DocumentMetadata(
        currency=currency,
        reporting_scale=reporting_scale,
        fiscal_year=fiscal_year,
        reporting_period_end=reporting_period_end,
        evidence=evidence,
    )
