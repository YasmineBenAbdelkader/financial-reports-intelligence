
import pytest

from src.schemas.financial_schema import FinancialRecord
from src.analysis.trend_analysis import FinancialTrendAnalyzer


@pytest.fixture
def revenue_record():
    return FinancialRecord(
        label="Total revenue",
        category="income_statement",
        values={
            2023: 100000,
            2024: 120000,
            2025: 150000,
        },
        page_number=1,
    )


def test_calculate_growth_rates(revenue_record):

    analyzer = FinancialTrendAnalyzer([revenue_record])

    result = analyzer.calculate_growth_rates(revenue_record)

    growth_rates = result["growth_rates"]

    assert growth_rates[2024]["growth_rate"] == 20.0
    assert growth_rates[2025]["growth_rate"] == 25.0


def test_identify_increasing_trend(revenue_record):

    analyzer = FinancialTrendAnalyzer([revenue_record])

    result = analyzer.analyze_record(revenue_record)

    assert result["trend"] == "increasing"


def test_identify_decreasing_trend():

    analyzer = FinancialTrendAnalyzer([])

    growth_rates = {
        2024: {"growth_rate": -10.0},
        2025: {"growth_rate": -5.0},
    }

    assert analyzer.identify_trend(growth_rates) == "decreasing"


def test_identify_stable_trend():

    analyzer = FinancialTrendAnalyzer([])

    growth_rates = {
        2024: {"growth_rate": 0.0},
        2025: {"growth_rate": 0.0},
    }

    assert analyzer.identify_trend(growth_rates) == "stable"


def test_zero_previous_value():

    record = FinancialRecord(
        label="Net income",
        values={
            2024: 0,
            2025: 50000,
        },
        page_number=1,
    )

    analyzer = FinancialTrendAnalyzer([record])

    result = analyzer.calculate_growth_rates(record)

    assert result["growth_rates"] == {}


def test_insufficient_data():

    analyzer = FinancialTrendAnalyzer([])

    assert analyzer.identify_trend({}) == "insufficient_data"


def test_analyze_all(revenue_record):

    analyzer = FinancialTrendAnalyzer([revenue_record])

    results = analyzer.analyze_all()

    assert len(results) == 1
    assert results[0]["label"] == "Total revenue"
    assert results[0]["trend"] == "increasing"

