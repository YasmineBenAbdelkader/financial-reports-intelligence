
from pathlib import Path

import pdfplumber


def extract_tables(file_path: str | Path) -> dict:
    """
    Extract tables from a PDF document page by page.

    Args:
        file_path: Path to the PDF file.

    Returns:
        Dictionary containing the filename, total number of tables,
        and extracted tables with their page numbers.
    """

    file_path = Path(file_path)

    # 1. Check that the file exists
    if not file_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    # 2. Check the file extension
    if file_path.suffix.lower() != ".pdf":
        raise ValueError("The provided file is not a PDF.")

    extracted_tables = []

    # 3. Open the PDF document
    try:
        with pdfplumber.open(file_path) as pdf:

            # 4. Iterate through every page
            for page_number, page in enumerate(pdf.pages, start=1):

                # 5. Extract tables from the current page
                page_tables = page.extract_tables()

                # 6. Process each detected table
                for table_index, table in enumerate(page_tables):

                    # 7. Remove completely empty rows
                    cleaned_table = [
                        [
                            cell.strip() if cell else None
                            for cell in row
                        ]
                        for row in table
                        if any(cell and cell.strip() for cell in row)
                    ]

                    # 8. Ignore empty tables
                    if not cleaned_table:
                        continue

                    extracted_tables.append({
                        "page_number": page_number,
                        "table_index": table_index,
                        "data": cleaned_table,
                    })

    except Exception as error:
        raise ValueError(
            f"Unable to extract tables from PDF: {error}"
        ) from error

    # 9. Build the final result
    return {
        "filename": file_path.name,
        "total_tables": len(extracted_tables),
        "tables": extracted_tables,
    }
