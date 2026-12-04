
from pathlib import Path

import pymupdf


def load_pdf(file_path: str | Path) -> dict:
    """
    Extract text from a PDF document page by page.

    Args:
        file_path: Path to the PDF file.

    Returns:
        Dictionary containing:
            - filename: PDF filename
            - total_pages: Number of pages
            - pages: List of pages with extracted text and metadata

    Raises:
        FileNotFoundError: If the PDF file does not exist.
        ValueError: If the file is not a valid PDF or cannot be opened.
    """

    file_path = Path(file_path)

    # 1. Check that the file exists
    if not file_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    # 2. Check the file extension
    if file_path.suffix.lower() != ".pdf":
        raise ValueError(
            "The provided file is not a PDF."
        )

    # 3. Open the PDF document
    try:
        document = pymupdf.open(file_path)

        if not document.is_pdf:
            document.close()
            raise ValueError("The provided file is not a valid PDF.")

    except Exception as error:
        raise ValueError(
            f"Unable to open PDF: {error}"
        ) from error

    pages = []

    try:
        # 4. Extract text from each page
        for page_index, page in enumerate(document):

            text = page.get_text("text").strip()

            page_data = {
                "page_number": page_index + 1,
                "text": text,
                "has_text": bool(text),
                "needs_ocr": len(text) < 30,
                "image_count": len(page.get_images()),
            }

            pages.append(page_data)

        # 5. Build the final document structure
        result = {
            "filename": file_path.name,
            "total_pages": len(document),
            "pages": pages,
        }

    finally:
        # 6. Always close the PDF document
        document.close()

    return result
