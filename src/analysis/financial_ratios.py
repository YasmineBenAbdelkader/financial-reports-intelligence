
from src.schemas.financial_schema import FinancialRecord


class FinancialRatioCalculator:
    """
    Calculates financial ratios from validated financial records.

    Supported categories:
    - Profitability
    - Liquidity
    - Leverage
    - Return

    The calculator uses original financial values.
    It does not modify or generate financial records.
    """

    def __init__(self, financial_records: list[FinancialRecord]):
        self.financial_records = financial_records

        # Build a lookup using normalized financial labels.
        self.records_by_label = {}

        for record in financial_records:
            normalized_label = self._normalize_label(record.label)
            self.records_by_label[normalized_label] = record

    @staticmethod
    def _normalize_label(label: str) -> str:
        """Normalize labels for consistent indicator matching."""
        return " ".join(label.lower().strip().split())

    def _get_record(self, *labels: str) -> FinancialRecord | None:
        """Find a financial record using possible label variations."""

        for label in labels:
            normalized_label = self._normalize_label(label)
            record = self.records_by_label.get(normalized_label)

            if record is not None:
                return record

        return None

    def _calculate_ratio(
        self,
        name: str,
        category: str,
        numerator: FinancialRecord | None,
        denominator: FinancialRecord | None,
        percentage: bool = False,
    ) -> dict | None:
        """
        Calculate a ratio using two financial indicators.

        Only years available in both records are considered.
        Zero denominators are ignored.
        """

        if numerator is None or denominator is None:
            return None

        common_years = (
            set(numerator.values)
            & set(denominator.values)
        )

        values = {}

        for year in sorted(common_years):
            denominator_value = denominator.values[year]

            if denominator_value == 0:
                continue

            ratio = numerator.values[year] / denominator_value

            if percentage:
                ratio *= 100

            values[year] = round(ratio, 4)

        if not values:
            return None

        return {
            "name": name,
            "category": category,
            "values": values,
            "unit": "percentage" if percentage else "times",
        }

    def calculate_profitability_ratios(self) -> list[dict]:
        """Calculate profitability ratios."""

        ratios = []

        revenue = self._get_record("Total revenue", "Revenue")
        gross_profit = self._get_record("Gross profit")

        operating_income = self._get_record(
            "Operating income",
            "Operating profit",
        )

        net_income = self._get_record("Net income")

        calculations = [
            ("Gross Profit Margin", gross_profit),
            ("Operating Profit Margin", operating_income),
            ("Net Profit Margin", net_income),
        ]

        for name, numerator in calculations:
            result = self._calculate_ratio(
                name=name,
                category="profitability",
                numerator=numerator,
                denominator=revenue,
                percentage=True,
            )

            if result is not None:
                ratios.append(result)

        return ratios

    def calculate_return_ratios(self) -> list[dict]:
        """Calculate return on assets and return on equity."""

        ratios = []

        net_income = self._get_record("Net income")
        total_assets = self._get_record("Total assets")

        total_equity = self._get_record(
            "Total equity",
            "Total stockholders' equity",
            "Total shareholders' equity",
        )

        calculations = [
            ("Return on Assets", total_assets),
            ("Return on Equity", total_equity),
        ]

        for name, denominator in calculations:
            result = self._calculate_ratio(
                name=name,
                category="profitability",
                numerator=net_income,
                denominator=denominator,
                percentage=True,
            )

            if result is not None:
                ratios.append(result)

        return ratios

    def calculate_liquidity_ratios(self) -> list[dict]:
        """Calculate short-term liquidity ratios."""

        ratios = []

        current_assets = self._get_record("Current assets")

        current_liabilities = self._get_record(
            "Current liabilities"
        )

        inventory = self._get_record("Inventory")

        # Current Ratio = Current Assets / Current Liabilities
        current_ratio = self._calculate_ratio(
            name="Current Ratio",
            category="liquidity",
            numerator=current_assets,
            denominator=current_liabilities,
        )

        if current_ratio is not None:
            ratios.append(current_ratio)

        # Quick Ratio = (Current Assets - Inventory) / Current Liabilities
        if (
            current_assets is not None
            and inventory is not None
            and current_liabilities is not None
        ):
            common_years = (
                set(current_assets.values)
                & set(inventory.values)
                & set(current_liabilities.values)
            )

            quick_values = {}

            for year in sorted(common_years):
                denominator = current_liabilities.values[year]

                if denominator == 0:
                    continue

                quick_assets = (
                    current_assets.values[year]
                    - inventory.values[year]
                )

                quick_values[year] = round(
                    quick_assets / denominator,
                    4,
                )

            if quick_values:
                ratios.append({
                    "name": "Quick Ratio",
                    "category": "liquidity",
                    "values": quick_values,
                    "unit": "times",
                })

        return ratios

    def calculate_leverage_ratios(self) -> list[dict]:
        """Calculate debt and leverage ratios."""

        ratios = []

        total_liabilities = self._get_record("Total liabilities")

        total_equity = self._get_record(
            "Total equity",
            "Total stockholders' equity",
            "Total shareholders' equity",
        )

        total_assets = self._get_record("Total assets")

        # Debt-to-Equity = Total Liabilities / Total Equity
        debt_to_equity = self._calculate_ratio(
            name="Debt-to-Equity",
            category="leverage",
            numerator=total_liabilities,
            denominator=total_equity,
        )

        if debt_to_equity is not None:
            ratios.append(debt_to_equity)

        # Debt Ratio = Total Liabilities / Total Assets * 100
        debt_ratio = self._calculate_ratio(
            name="Debt Ratio",
            category="leverage",
            numerator=total_liabilities,
            denominator=total_assets,
            percentage=True,
        )

        if debt_ratio is not None:
            ratios.append(debt_ratio)

        return ratios

    def calculate_all(self) -> list[dict]:
        """
        Calculate all supported financial ratios.

        Ratios requiring unavailable indicators are omitted.
        """

        return (
            self.calculate_profitability_ratios()
            + self.calculate_return_ratios()
            + self.calculate_liquidity_ratios()
            + self.calculate_leverage_ratios()
        )
