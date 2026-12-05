
import pytest

from src.extraction.financial_extractor import FinancialExtractor
from src.schemas.financial_schema import (
    FinancialClassification,
    FinancialClassificationResult,
)


class MockLLMProvider:
    """
    Simulates an LLM provider without making API calls.
    """

    def __init__(self, response):
        self.response = response
        self.received_model = None

    def generate_structured(
        self,
        system_prompt,
        user_prompt,
        response_model,
    ):
        self.received_model = response_model
        return self.response


def sample_financial_rows():
    return [
        {
            "page_number": 40,
            "label": "Total revenue",
            "values": {
                "2026": "331,839",
                "2025": "281,724",
            },
        },
        {
            "page_number": 42,
            "label": "Total assets",
            "values": {
                "2026": "758,376",
                "2025": "619,003",
            },
        },
    ]


def test_successful_financial_extraction():

    mock_response = FinancialClassificationResult(
        classifications=[
            FinancialClassification(
                row_id=0,
                category="income_statement",
            ),
            FinancialClassification(
                row_id=1,
                category="balance_sheet",
            ),
        ]
    )

    mock_provider = MockLLMProvider(mock_response)

    extractor = FinancialExtractor(
        llm_provider=mock_provider
    )

    result = extractor.extract_financial_data(
        sample_financial_rows()
    )

    assert len(result.records) == 2

    assert result.records[0].label == "Total revenue"
    assert result.records[0].category == "income_statement"
    assert result.records[0].values[2026] == 331839.0

    assert result.records[1].label == "Total assets"
    assert result.records[1].category == "balance_sheet"
    assert result.records[1].values[2026] == 758376.0

    assert mock_provider.received_model == FinancialClassificationResult


def test_missing_classification():

    mock_response = FinancialClassificationResult(
        classifications=[
            FinancialClassification(
                row_id=0,
                category="income_statement",
            ),
        ]
    )

    extractor = FinancialExtractor(
        llm_provider=MockLLMProvider(mock_response)
    )

    with pytest.raises(ValueError, match="Incomplete classification"):
        extractor.extract_financial_data(
            sample_financial_rows()
        )


def test_duplicate_classification():

    mock_response = FinancialClassificationResult(
        classifications=[
            FinancialClassification(
                row_id=0,
                category="income_statement",
            ),
            FinancialClassification(
                row_id=0,
                category="balance_sheet",
            ),
        ]
    )

    extractor = FinancialExtractor(
        llm_provider=MockLLMProvider(mock_response)
    )

    with pytest.raises(ValueError, match="Duplicate row_id"):
        extractor.extract_financial_data(
            sample_financial_rows()
        )


def test_invalid_row_id():

    mock_response = FinancialClassificationResult(
        classifications=[
            FinancialClassification(
                row_id=0,
                category="income_statement",
            ),
            FinancialClassification(
                row_id=5,
                category="balance_sheet",
            ),
        ]
    )

    extractor = FinancialExtractor(
        llm_provider=MockLLMProvider(mock_response)
    )

    with pytest.raises(ValueError, match="Invalid row_id"):
        extractor.extract_financial_data(
            sample_financial_rows()
        )


def test_empty_financial_rows():

    extractor = FinancialExtractor(
        llm_provider=MockLLMProvider(None)
    )

    with pytest.raises(ValueError, match="No financial rows"):
        extractor.extract_financial_data([])
