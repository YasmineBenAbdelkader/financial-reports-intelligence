
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ReportingScale = Literal[
    "units",
    "thousands",
    "millions",
    "billions",
    "unknown",
]


class MetadataEvidence(BaseModel):
    """Source text supporting a detected metadata value."""

    model_config = ConfigDict(extra="forbid")

    page_number: int = Field(
        gt=0,
        description="Physical PDF page containing the evidence",
    )
    text: str = Field(
        min_length=1,
        description="Exact text extracted from the PDF",
    )


class DocumentMetadata(BaseModel):
    """General metadata describing a financial report."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    company_name: str | None = Field(
        default=None,
        description="Name of the reporting company",
    )

    currency: str | None = Field(
        default=None,
        description="ISO currency code, such as USD or EUR",
    )

    reporting_scale: ReportingScale = Field(
        default="unknown",
        description="General scale used for financial amounts",
    )

    fiscal_year: int | None = Field(
        default=None,
        gt=1900,
        description="Fiscal year covered by the report",
    )

    reporting_period_end: str | None = Field(
        default=None,
        description="End date or description of the reporting period",
    )

    document_type: str | None = Field(
        default=None,
        description="Type of financial document",
    )

    evidence: list[MetadataEvidence] = Field(
        default_factory=list,
        description="PDF evidence supporting detected metadata",
    )
