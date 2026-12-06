
from pathlib import Path
import re

from src.ingestion.pdf_loader import load_pdf
from src.ingestion.table_extractor import extract_financial_rows

from src.metadata.metadata_extractor import extract_document_metadata
from src.metadata.statement_metadata_extractor import (
    extract_statement_metadata,
)
from src.metadata.metadata_enricher import enrich_financial_rows
from src.metadata.statement_metadata import StatementMetadata

from src.extraction.financial_extractor import FinancialExtractor

from src.schemas.financial_schema import DocumentProcessingResult


class DocumentService:
    """
    Orchestrates the complete financial document processing pipeline.

    Responsibilities:
    - Load the PDF.
    - Extract document-level metadata.
    - Detect financial statements.
    - Associate continuation pages with their statements.
    - Extract financial rows independently for each statement.
    - Enrich financial rows with metadata.
    - Classify and validate financial records.
    """

    def __init__(
        self,
        financial_extractor: FinancialExtractor | None = None,
    ):
        """
        Initialize the document service.

        An extractor can be injected for testing.
        Otherwise, the default FinancialExtractor is used.
        """

        self.financial_extractor = (
            financial_extractor or FinancialExtractor()
        )

    def process_document(
        self,
        file_path: str | Path,
        page_numbers: list[int] | None = None,
    ) -> DocumentProcessingResult:
        """
        Process a financial PDF document.

        Args:
            file_path: Path to the financial PDF.
            page_numbers: Optional physical PDF pages to process.

        Returns:
            A structured DocumentProcessingResult.
        """

        # 1. Load PDF
        pdf_data = load_pdf(file_path)
        pages = pdf_data["pages"]

        if not pages:
            raise ValueError(
                "The PDF contains no readable pages."
            )

        total_pages = pdf_data["total_pages"]

        # 2. Validate requested pages
        if page_numbers is None:

            requested_pages = list(
                range(1, total_pages + 1)
            )

        else:

            if not page_numbers:
                raise ValueError(
                    "The page_numbers list cannot be empty."
                )

            if len(page_numbers) != len(set(page_numbers)):
                raise ValueError(
                    "Duplicate page numbers are not allowed."
                )

            for page_number in page_numbers:

                if (
                    not isinstance(page_number, int)
                    or isinstance(page_number, bool)
                    or page_number < 1
                    or page_number > total_pages
                ):
                    raise ValueError(
                        f"Invalid PDF page number: {page_number}"
                    )

            requested_pages = sorted(page_numbers)

        # 3. Extract document-level metadata
        document_metadata = extract_document_metadata(pages)

        # 4. Detect financial statements
        statements = extract_statement_metadata(
            pages,
            document_currency=document_metadata.currency,
        )

        if not statements:
            raise ValueError(
                "No financial statements were detected in the PDF."
            )

        # 5. Associate statement pages and continuation pages
        page_statement_metadata = (
            self._build_page_statement_metadata(
                statements=statements,
                pages=pages,
            )
        )

        # 6. Select only pages belonging to financial statements
        selected_pages = [
            page_number
            for page_number in requested_pages
            if page_number in page_statement_metadata
        ]

        if not selected_pages:
            raise ValueError(
                "No selected pages belong to a detected financial statement."
            )

        # 7. Group pages by financial statement type
        statement_groups = {}

        for page_number in selected_pages:

            statement_metadata = (
                page_statement_metadata[page_number]
            )

            statement_type = statement_metadata.statement_type

            statement_groups.setdefault(
                statement_type,
                [],
            ).append(page_number)

        # 8. Extract financial rows independently for each statement
        financial_rows = []

        for statement_type, statement_pages in statement_groups.items():

            extraction_result = extract_financial_rows(
                file_path=file_path,
                page_numbers=statement_pages,
            )

            financial_rows.extend(
                extraction_result["rows"]
            )

        if not financial_rows:
            raise ValueError(
                "No financial rows were extracted from the selected pages."
            )

        # 9. Prepare statement metadata for pages containing rows
        selected_statements = [
            page_statement_metadata[page_number]
            for page_number in selected_pages
            if any(
                row["page_number"] == page_number
                for row in financial_rows
            )
        ]

        # 10. Enrich financial rows with metadata and units
        enriched_rows = enrich_financial_rows(
            financial_rows=financial_rows,
            statements=selected_statements,
        )

        # 11. Classify and validate financial records
        financial_extraction = (
            self.financial_extractor.extract_financial_data(
                enriched_rows
            )
        )

        # 12. Build the final structured result
        return DocumentProcessingResult(
            document_metadata=document_metadata,
            statement_metadata=statements,
            financial_extraction=financial_extraction,
        )

    @staticmethod
    def _build_page_statement_metadata(
        statements: list[StatementMetadata],
        pages: list[dict],
    ) -> dict[int, StatementMetadata]:
        """
        Associate statement metadata with statement pages
        and their continuation pages.

        The association stops when:
        - Another financial statement is detected.
        - The notes section begins.

        Continuation pages inherit the metadata of the
        statement that started before them.
        """

        if not statements:
            return {}

        total_pages = len(pages)

        ordered_statements = sorted(
            statements,
            key=lambda statement: statement.page_number,
        )

        # 1. Detect the beginning of the notes section
        notes_start_page = None

        notes_title_pattern = re.compile(
            r"^NOTES TO (?:THE )?(?:CONSOLIDATED )?"
            r"FINANCIAL STATEMENTS$",
            re.IGNORECASE,
        )

        for page in pages:

            page_number = page["page_number"]
            page_text = page.get("text", "") or ""

            lines = [
                line.strip()
                for line in page_text.splitlines()
                if line.strip()
            ]

            if any(
                notes_title_pattern.match(line)
                for line in lines
            ):
                notes_start_page = page_number
                break

        # 2. Determine the last eligible page
        processing_end_page = (
            notes_start_page - 1
            if notes_start_page is not None
            else total_pages
        )

        # 3. Associate pages with statement metadata
        page_metadata = {}

        for index, statement in enumerate(ordered_statements):

            start_page = statement.page_number

            if index + 1 < len(ordered_statements):

                end_page = (
                    ordered_statements[index + 1].page_number - 1
                )

            else:

                end_page = processing_end_page

            end_page = min(
                end_page,
                processing_end_page,
            )

            if start_page > end_page:
                continue

            for page_number in range(
                start_page,
                end_page + 1,
            ):

                page_metadata[page_number] = (
                    statement.model_copy(
                        update={
                            "page_number": page_number
                        }
                    )
                )

        return page_metadata
