
from src.schemas.financial_schema import FinancialRecord


class FinancialTrendAnalyzer:
    """
    Analyzes the evolution of financial indicators over time.

    Supported analyses:
    - Year-over-Year (YoY) growth
    - Positive or negative evolution
    - Financial trend identification

    The analyzer uses validated financial records.
    It does not modify the original financial data.
    """

    def __init__(self, financial_records: list[FinancialRecord]):
        self.financial_records = financial_records

    def calculate_growth_rates(
        self,
        record: FinancialRecord,
    ) -> dict:
        """
        Calculate Year-over-Year growth rates.

        Formula:
            Growth Rate = ((Current Year - Previous Year)
                           / Previous Year) * 100

        Years with a zero previous value are skipped.
        """

        years = sorted(record.values.keys())

        growth_rates = {}

        for index in range(1, len(years)):
            previous_year = years[index - 1]
            current_year = years[index]

            previous_value = record.values[previous_year]
            current_value = record.values[current_year]

            if previous_value == 0:
                continue

            growth = (
                (current_value - previous_value)
                / previous_value
            ) * 100

            growth_rates[current_year] = {
                "from_year": previous_year,
                "to_year": current_year,
                "growth_rate": round(growth, 4),
            }

        return {
            "label": record.label,
            "category": record.category,
            "growth_rates": growth_rates,
        }

    def identify_trend(
        self,
        growth_rates: dict,
    ) -> str:
        """
        Identify the overall direction of an indicator.

        Positive growth: increasing
        Negative growth: decreasing
        Zero growth: stable
        """

        if not growth_rates:
            return "insufficient_data"

        values = [
            item["growth_rate"]
            for item in growth_rates.values()
        ]

        average_growth = sum(values) / len(values)

        if average_growth > 0:
            return "increasing"

        if average_growth < 0:
            return "decreasing"

        return "stable"

    def analyze_record(self, record: FinancialRecord) -> dict:
        """Perform a complete trend analysis for one record."""

        result = self.calculate_growth_rates(record)

        trend = self.identify_trend(
            result["growth_rates"]
        )

        result["trend"] = trend

        return result

    def analyze_all(self) -> list[dict]:
        """Analyze the evolution of all financial records."""

        return [
            self.analyze_record(record)
            for record in self.financial_records
        ]
