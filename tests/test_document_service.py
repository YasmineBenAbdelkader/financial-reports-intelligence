
import src.services.document_service as document_service_module

from src.services.document_service import DocumentService

from src.metadata.document_metadata import DocumentMetadata
from src.metadata.statement_metadata import StatementMetadata

from src.schemas.financial_schema import FinancialExtractionResult


# ============================================================
# Helpers
# ============================================================

def make_statement(statement_type, page_number):
    """Create minimal statement metadata for testing."""

    return StatementMetadata(
        statement_type=statement_type,
        page_number=page_number,
        reporting_years=[2026, 2025],
    )


class FakeFinancialExtractor:
    """Fake extractor to avoid calling the LLM during tests."""

    def extract_financial_data(self, financial_rows):
        return FinancialExtractionResult(records=[])


# ============================================================
# Test 1: Statement page association
# ============================================================

def test_build_page_statement_metadata_separates_statements():
    """
    Verify that pages are associated with the correct
    financial statement and continuation pages inherit
    the appropriate metadata.
    """

    statements = [
        make_statement("income_statement", 1),
        make_statement("balance_sheet", 3),
        make_statement("cash_flow_statement", 5),
    ]

    pages = [
        {"page_number": 1, "text": "Income Statement"},
        {"page_number": 2, "text": "Continuation"},
        {"page_number": 3, "text": "Balance Sheet"},
        {"page_number": 4, "text": "Continuation"},
        {"page_number": 5, "text": "Cash Flow Statement"},
        {"page_number": 6, "text": "Continuation"},
        {
            "page_number": 7,
            "text": "NOTES TO THE FINANCIAL STATEMENTS",
        },
    ]

    page_metadata = (
        DocumentService._build_page_statement_metadata(
            statements=statements,
            pages=pages,
        )
    )

    assert list(page_metadata.keys()) == [1, 2, 3, 4, 5, 6]

    assert page_metadata[1].statement_type == "income_statement"
    assert page_metadata[2].statement_type == "income_statement"

    assert page_metadata[3].statement_type == "balance_sheet"
    assert page_metadata[4].statement_type == "balance_sheet"

    assert page_metadata[5].statement_type == "cash_flow_statement"
    assert page_metadata[6].statement_type == "cash_flow_statement"


# ============================================================
# Test 2: Independent extraction for each statement
# ============================================================

def test_process_document_extracts_each_statement_independently(
    monkeypatch,
):
    """
    Verify that DocumentService calls the table extractor
    separately for each financial statement.

    Continuation pages belonging to the same statement
    must remain in the same extraction group.
    """

    statements = [
        make_statement("income_statement", 1),
        make_statement("balance_sheet", 3),
    ]

    pages = [
        {"page_number": 1, "text": "Income Statement"},
        {"page_number": 2, "text": "Continuation"},
        {"page_number": 3, "text": "Balance Sheet"},
        {"page_number": 4, "text": "Continuation"},
        {
            "page_number": 5,
            "text": "NOTES TO THE FINANCIAL STATEMENTS",
        },
    ]

    document_metadata = DocumentMetadata(
        company_name="Test Company",
        currency="USD",
        fiscal_year=2026,
    )

    # Simulate PDF loading.
    monkeypatch.setattr(
        document_service_module,
        "load_pdf",
        lambda file_path: {
            "pages": pages,
            "total_pages": 5,
        },
    )

    # Simulate document metadata extraction.
    monkeypatch.setattr(
        document_service_module,
        "extract_document_metadata",
        lambda pages: document_metadata,
    )

    # Simulate statement detection.
    monkeypatch.setattr(
        document_service_module,
        "extract_statement_metadata",
        lambda pages, document_currency=None: statements,
    )

    # Record every call to the table extractor.
    extraction_calls = []

    def fake_extract_financial_rows(
        file_path,
        page_numbers=None,
    ):
        extraction_calls.append(page_numbers)

        return {
            "filename": "test_report.pdf",
            "total_rows": len(page_numbers),
            "rows": [
                {
                    "page_number": page_number,
                    "section": None,
                    "label": f"Financial row {page_number}",
                    "values": {
                        "2026": "100",
                        "2025": "90",
                    },
                }
                for page_number in page_numbers
            ],
        }

    monkeypatch.setattr(
        document_service_module,
        "extract_financial_rows",
        fake_extract_financial_rows,
    )

    # Bypass metadata enrichment to isolate the grouping logic.
    monkeypatch.setattr(
        document_service_module,
        "enrich_financial_rows",
        lambda financial_rows, statements: financial_rows,
    )

    service = DocumentService(
        financial_extractor=FakeFinancialExtractor()
    )

    result = service.process_document(
        file_path="test_report.pdf"
    )

    # Verify that extraction happened in two independent calls.
    assert extraction_calls == [
        [1, 2],
        [3, 4],
    ]

    # Verify the final result structure.
    assert len(result.statement_metadata) == 2

    assert isinstance(
        result.financial_extraction,
        FinancialExtractionResult,
    )
