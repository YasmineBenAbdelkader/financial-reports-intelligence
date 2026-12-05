
from src.llm.provider import get_llm_provider

from src.schemas.financial_schema import (
    FinancialClassificationResult,
    FinancialExtractionResult,
)

from src.extraction.prompts import (
    FINANCIAL_CLASSIFICATION_SYSTEM_PROMPT,
    build_financial_classification_prompt,
)

from src.validation.validator import validate_financial_row


class FinancialExtractor:
    """
    Extracts and classifies financial indicators
    using an LLM provider.

    The LLM classifies financial rows but does not
    generate or modify financial values.
    """

    def __init__(self, llm_provider=None):
        """
        Initialize the financial extractor.

        If no provider is supplied, the configured
        default LLM provider is used.
        """
        self.llm_provider = llm_provider or get_llm_provider()

    def extract_financial_data(
        self,
        financial_rows: list[dict],
    ) -> FinancialExtractionResult:
        """
        Classify financial rows and validate their
        original financial values.
        """

        # 1. Check input
        if not financial_rows:
            raise ValueError(
                "No financial rows provided for extraction."
            )

        # 2. Build the classification prompt
        user_prompt = build_financial_classification_prompt(
            financial_rows
        )

        # 3. Ask the LLM to classify the rows
        classification_result = self.llm_provider.generate_structured(
            system_prompt=FINANCIAL_CLASSIFICATION_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=FinancialClassificationResult,
        )

        # 4. Build a mapping: row_id -> category
        classifications = {}

        for item in classification_result.classifications:

            if item.row_id >= len(financial_rows):
                raise ValueError(
                    f"Invalid row_id returned by LLM: {item.row_id}"
                )

            if item.row_id in classifications:
                raise ValueError(
                    f"Duplicate row_id returned by LLM: {item.row_id}"
                )

            classifications[item.row_id] = item.category

        # 5. Verify that every row was classified
        expected_ids = set(range(len(financial_rows)))
        returned_ids = set(classifications)

        if returned_ids != expected_ids:
            missing_ids = sorted(expected_ids - returned_ids)

            raise ValueError(
                "Incomplete classification returned by LLM. "
                f"Missing IDs: {missing_ids}"
            )

        # 6. Validate original financial rows
        validated_records = []

        for row_id, original_row in enumerate(financial_rows):

            # Preserve the original extracted data
            row = original_row.copy()

            # Add only the category returned by the LLM
            row["category"] = classifications[row_id]

            # Normalize and validate financial values
            record = validate_financial_row(row)

            validated_records.append(record)

        # 7. Return structured extraction result
        return FinancialExtractionResult(
            records=validated_records
        )
