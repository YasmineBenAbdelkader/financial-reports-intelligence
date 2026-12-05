
from src.metadata.statement_metadata import StatementMetadata


# ============================================================
# Unit classification rules
# ============================================================

PER_SHARE_KEYWORDS = (
    "earnings per share",
    "dividends declared per share",
    "basic eps",
    "diluted eps",
)

SHARE_COUNT_KEYWORDS = (
    "weighted average shares outstanding",
    "shares outstanding",
    "number of shares",
)


# ============================================================
# Unit classifier
# ============================================================

def classify_financial_unit(
    row: dict,
    statement: StatementMetadata,
) -> dict:
    """
    Determine the value type and unit of a financial row.

    Classification is based on the row label, section,
    and statement-level metadata.

    Original row data is preserved.
    """

    label = (row.get("label") or "").strip().lower()
    section = (row.get("section") or "").strip().lower()

    context = f"{section} {label}"

    # 1. Per-share values
    if any(keyword in context for keyword in PER_SHARE_KEYWORDS):
        return {
            "value_type": "per_share",
            "unit": (
                f"{statement.currency}/share"
                if statement.currency
                else "unknown"
            ),
        }

    # 2. Share counts
    if any(keyword in context for keyword in SHARE_COUNT_KEYWORDS):
        if statement.reporting_scale == "millions":
            unit = "million shares"
        elif statement.reporting_scale == "thousands":
            unit = "thousand shares"
        elif statement.reporting_scale == "units":
            unit = "shares"
        else:
            unit = "unknown"

        return {
            "value_type": "share_count",
            "unit": unit,
        }

    # 3. Monetary values
    if statement.currency and statement.reporting_scale != "unknown":
        scale_label = statement.reporting_scale

        return {
            "value_type": "monetary",
            "unit": f"{statement.currency} {scale_label}",
        }

    # 4. Unknown unit
    return {
        "value_type": "unknown",
        "unit": "unknown",
    }
