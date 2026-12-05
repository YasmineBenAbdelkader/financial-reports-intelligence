
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from src.metadata.document_metadata import (
    MetadataEvidence,
    ReportingScale,
)


StatementType = Literal[
    "income_statement",
    "comprehensive_income_statement",
    "balance_sheet",
    "cash_flow_statement",
    "stockholders_equity_statement",
    "other",
]


class UnitException(BaseModel):
    """A unit exception explicitly mentioned in a financial statement."""

    model_config = ConfigDict(extra="forbid")

    description: str = Field(
        min_length=1,
        description="Original description of the unit exception",
    )

    evidence: MetadataEvidence = Field(
        description="PDF evidence supporting this exception",
    )


class StatementMetadata(BaseModel):
    """Metadata describing an individual financial statement."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    statement_type: StatementType = Field(
        description="Type of financial statement",
    )

    page_number: int = Field(
        gt=0,
        description="Physical PDF page containing the statement",
    )

    reporting_years: list[int] = Field(
        min_length=1,
        description="Reporting years found in the statement",
    )

    reporting_scale: ReportingScale = Field(
        default="unknown",
        description="Scale explicitly declared for this statement",
    )

    currency: str | None = Field(
        default=None,
        description="Currency explicitly identified for this statement",
    )

    unit_exceptions: list[UnitException] = Field(
        default_factory=list,
        description="Explicitly declared exceptions to the general scale",
    )

    evidence: list[MetadataEvidence] = Field(
        default_factory=list,
        description="Source evidence supporting statement metadata",
    )
