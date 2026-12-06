
from src.schemas.financial_schema import FinancialRecord


class FinancialAnomalyDetector:
    """
    Detects unusual year-over-year variations in financial records.

    Detection method:
    - Calculate annual percentage variations.
    - Compare absolute variations against a configurable threshold.
    - Flag variations exceeding the threshold.

    This is a rule-based statistical approach.
    It does not modify original financial records.
    """

    def __init__(
        self,
        financial_records: list[FinancialRecord],
        threshold: float = 30.0,
    ):
        if threshold < 0:
            raise ValueError("Threshold must be non-negative.")

        self.financial_records = financial_records
        self.threshold = threshold

    def detect_record_anomalies(
        self,
        record: FinancialRecord,
    ) -> list[dict]:
        """Detect unusual annual variations for one record."""

        years = sorted(record.values.keys())
        anomalies = []

        for index in range(1, len(years)):
            previous_year = years[index - 1]
            current_year = years[index]

            previous_value = record.values[previous_year]
            current_value = record.values[current_year]

            if previous_value == 0:
                continue

            percentage_change = (
                (current_value - previous_value)
                / abs(previous_value)
            ) * 100

            if abs(percentage_change) > self.threshold:
                anomalies.append({
                    "label": record.label,
                    "category": record.category,
                    "previous_year": previous_year,
                    "current_year": current_year,
                    "previous_value": previous_value,
                    "current_value": current_value,
                    "percentage_change": round(
                        percentage_change, 4
                    ),
                    "direction": (
                        "increase"
                        if percentage_change > 0
                        else "decrease"
                    ),
                    "threshold": self.threshold,
                })

        return anomalies

    def detect_all(self) -> list[dict]:
        """Detect anomalies across all financial records."""

        anomalies = []

        for record in self.financial_records:
            anomalies.extend(
                self.detect_record_anomalies(record)
            )

        return anomalies
