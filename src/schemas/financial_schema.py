
from pydantic import BaseModel, Field, ConfigDict


class FinancialRecord(BaseModel):
    """
    Represents one validated financial indicator
    extracted from a financial report.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    label: str = Field(
        min_length=1,
        description="Name of the financial indicator",
    )

    values: dict[int, float] = Field(
        min_length=1,
        description="Financial values mapped to reporting years",
    )

    page_number: int = Field(
        gt=0,
        description="Physical PDF page number",
    )

    unit: str = Field(
        default="USD millions",
        min_length=1,
    )
