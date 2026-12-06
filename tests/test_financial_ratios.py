
import pytest

from src.schemas.financial_schema import FinancialRecord
from src.analysis.financial_ratios import FinancialRatioCalculator


@pytest.fixture
def financial_records():
    """Create sample financial records for ratio calculations."""

    return [
        FinancialRecord(
            label="Total revenue",
            values={2025: 500000, 2024: 450000},
            page_number=1,
        ),
        FinancialRecord(
            label="Gross profit",
            values={2025: 200000, 2024: 180000},
            page_number=1,
        ),
        FinancialRecord(
            label="Operating income",
            values={2025: 100000, 2024: 90000},
            page_number=1,
        ),
        FinancialRecord(
            label="Net income",
            values={2025: 60000, 2024: 50000},
            page_number=1,
        ),
        FinancialRecord(
            label="Total assets",
            values={2025: 400000, 2024: 350000},
            page_number=2,
        ),
        FinancialRecord(
            label="Total equity",
            values={2025: 200000, 2024: 175000},
            page_number=2,
        ),
        FinancialRecord(
            label="Current assets",
            values={2025: 150000, 2024: 130000},
            page_number=2,
        ),
        FinancialRecord(
            label="Current liabilities",
            values={2025: 75000, 2024: 65000},
            page_number=2,
        ),
        FinancialRecord(
            label="Inventory",
            values={2025: 30000, 2024: 25000},
            page_number=2,
        ),
        FinancialRecord(
            label="Total liabilities",
            values={2025: 200000, 2024: 175000},
            page_number=2,
        ),
    ]


def test_profitability_ratios(financial_records):

    calculator = FinancialRatioCalculator(financial_records)
    ratios = calculator.calculate_profitability_ratios()

    results = {ratio["name"]: ratio for ratio in ratios}

    assert results["Gross Profit Margin"]["values"][2025] == 40.0
    assert results["Operating Profit Margin"]["values"][2025] == 20.0
    assert results["Net Profit Margin"]["values"][2025] == 12.0


def test_return_ratios(financial_records):

    calculator = FinancialRatioCalculator(financial_records)
    ratios = calculator.calculate_return_ratios()

    results = {ratio["name"]: ratio for ratio in ratios}

    assert results["Return on Assets"]["values"][2025] == 15.0
    assert results["Return on Equity"]["values"][2025] == 30.0


def test_liquidity_ratios(financial_records):

    calculator = FinancialRatioCalculator(financial_records)
    ratios = calculator.calculate_liquidity_ratios()

    results = {ratio["name"]: ratio for ratio in ratios}

    assert results["Current Ratio"]["values"][2025] == 2.0
    assert results["Quick Ratio"]["values"][2025] == 1.6


def test_leverage_ratios(financial_records):

    calculator = FinancialRatioCalculator(financial_records)
    ratios = calculator.calculate_leverage_ratios()

    results = {ratio["name"]: ratio for ratio in ratios}

    assert results["Debt-to-Equity"]["values"][2025] == 1.0
    assert results["Debt Ratio"]["values"][2025] == 50.0


def test_missing_indicators():

    calculator = FinancialRatioCalculator([])

    ratios = calculator.calculate_all()

    assert ratios == []


def test_zero_denominator():

    records = [
        FinancialRecord(
            label="Net income",
            values={2025: 60000},
            page_number=1,
        ),
        FinancialRecord(
            label="Total assets",
            values={2025: 0},
            page_number=2,
        ),
    ]

    calculator = FinancialRatioCalculator(records)

    ratios = calculator.calculate_return_ratios()

    assert ratios == []
