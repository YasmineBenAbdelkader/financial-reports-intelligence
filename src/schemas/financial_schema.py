
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict

from src.metadata.document_metadata import DocumentMetadata
from src.metadata.statement_metadata import StatementMetadata


# ============================================================
# Financial categories
# ============================================================

FinancialCategory = Literal[
    "income_statement",
    "balance_sheet",
    "cash_flow_statement",
    "other",
]


# ============================================================
# Financial value types
# ============================================================

FinancialValueType = Literal[
    "monetary",
    "per_share",
    "share_count",
    "percentage",
    "ratio",
    "unknown",
]


# ============================================================
# Financial record
# ============================================================

class FinancialRecord(BaseModel):
    """
    Represents one validated financial indicator.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    label: str = Field(
        min_length=1,
        description="Original name of the financial indicator",
    )

    section: str | None = Field(
        default=None,
        description="Original section or contextual heading of the financial indicator",
    )

    category: FinancialCategory = Field(
        default="other",
        description="Financial statement category",
    )

    values: dict[int, float] = Field(
        min_length=1,
        description="Financial values mapped to reporting years",
    )

    page_number: int = Field(
        gt=0,
        description="Physical PDF page number",
    )

    value_type: FinancialValueType = Field(
        default="unknown",
        description="Nature of the financial values",
    )

    unit: str = Field(
        default="unknown",
        description="Unit used for the financial values",
    )


# ============================================================
# Financial classification
# ============================================================

class FinancialClassification(BaseModel):
    """
    Classification of one extracted financial row.
    """

    model_config = ConfigDict(extra="ignore")

    row_id: int = Field(
        ge=0,
        description="Original index of the financial row",
    )

    category: FinancialCategory = Field(
        description="Category assigned to the financial indicator",
    )


# ============================================================
# Financial classification result
# ============================================================

class FinancialClassificationResult(BaseModel):
    """
    Complete classification returned by the LLM.
    """

    model_config = ConfigDict(extra="ignore")

    classifications: list[FinancialClassification] = Field(
        description="Classification of the provided financial rows",
    )


# ============================================================
# Financial extraction result
# ============================================================

class FinancialExtractionResult(BaseModel):
    """
    Complete validated financial extraction.
    """

    model_config = ConfigDict(extra="forbid")

    records: list[FinancialRecord] = Field(
        description="Financial indicators extracted from the report",
    )


# ============================================================
# Document processing result
# ============================================================

class DocumentProcessingResult(BaseModel):
    """
    Complete result of processing one financial document.

    Contains general document metadata, statement-level
    metadata, and validated financial records.
    """

    model_config = ConfigDict(extra="forbid")

    document_metadata: DocumentMetadata = Field(
        description="General metadata describing the financial report",
    )

    statement_metadata: list[StatementMetadata] = Field(
        description="Metadata describing the financial statements found in the report",
    )

    financial_extraction: FinancialExtractionResult = Field(
        description="Validated financial indicators extracted from the report",
    )
