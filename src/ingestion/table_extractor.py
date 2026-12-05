
from pathlib import Path
import re

import pdfplumber


NUMBER_PATTERN = re.compile(
    r"^\(?-?\$?[\d,]+(?:\.\d+)?\)?$"
)

YEAR_PATTERN = re.compile(r"20\d{2}")


def extract_tables(file_path: str | Path) -> dict:
    """
    Extract tables detected by pdfplumber from a PDF.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("The provided file is not a PDF.")

    extracted_tables = []

    try:
        with pdfplumber.open(file_path) as pdf:

            for page_number, page in enumerate(pdf.pages, start=1):

                page_tables = page.extract_tables()

                for table_index, table in enumerate(page_tables):

                    cleaned_table = [
                        [
                            cell.strip() if cell else None
                            for cell in row
                        ]
                        for row in table
                        if any(cell and cell.strip() for cell in row)
                    ]

                    if cleaned_table:
                        extracted_tables.append({
                            "page_number": page_number,
                            "table_index": table_index,
                            "data": cleaned_table,
                        })

    except Exception as error:
        raise ValueError(
            f"Unable to extract tables from PDF: {error}"
        ) from error

    return {
        "filename": file_path.name,
        "total_tables": len(extracted_tables),
        "tables": extracted_tables,
    }


def _group_words_by_row(words: list[dict]) -> list[dict]:
    """
    Group PDF words that belong to the same horizontal row.
    """

    sorted_words = sorted(
        words,
        key=lambda word: word["top"]
    )

    rows = []

    for word in sorted_words:

        if (
            not rows
            or abs(word["top"] - rows[-1]["top"]) > 2
        ):
            rows.append({
                "top": word["top"],
                "words": [word],
            })

        else:
            rows[-1]["words"].append(word)

    for row in rows:
        row["words"].sort(
            key=lambda word: word["x0"]
        )

    return rows


def _detect_year_columns(rows: list[dict]) -> dict:
    """
    Detect financial year columns using year header coordinates.
    """

    for row in rows:

        year_columns = {}

        for word in row["words"]:

            token = word["text"].strip()

            if YEAR_PATTERN.fullmatch(token):
                year_columns[token] = word["x1"]

        if len(year_columns) >= 2:
            return year_columns

    return {}


def _is_year_header_row(
    words: list[dict],
    year_columns: dict,
) -> bool:
    """
    Identify rows containing financial year headers.

    These rows must not be interpreted as financial records.
    """

    detected_years = {
        word["text"].strip()
        for word in words
        if YEAR_PATTERN.fullmatch(
            word["text"].strip()
        )
    }

    return (
        len(detected_years.intersection(year_columns)) >= 2
    )


def _extract_row_values(
    words: list[dict],
    year_columns: dict,
    tolerance: float = 12,
) -> tuple[str, dict]:
    """
    Separate financial values from descriptive labels.
    """

    values = {
        year: None
        for year in year_columns
    }

    label_parts = []

    for word in words:

        token = word["text"].strip()

        if NUMBER_PATTERN.fullmatch(token):

            nearest_year = min(
                year_columns,
                key=lambda year: abs(
                    word["x1"] - year_columns[year]
                )
            )

            distance = abs(
                word["x1"] - year_columns[nearest_year]
            )

            if distance <= tolerance:
                values[nearest_year] = token
                continue

        # Preserve explanatory numbers and other label tokens.
        if token != "$":
            label_parts.append(token)

    return " ".join(label_parts).strip(), values


def extract_financial_rows(
    file_path: str | Path,
    page_numbers: list[int] | None = None,
) -> dict:
    """
    Extract financial statement rows using PDF word coordinates.

    Supports continuation pages that do not repeat year headers.

    Page numbers are physical PDF page numbers, starting at 1.

    Each extracted row contains:
    - page_number
    - section
    - label
    - values
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("The provided file is not a PDF.")

    extracted_rows = []

    try:
        with pdfplumber.open(file_path) as pdf:

            selected_pages = (
                page_numbers
                if page_numbers is not None
                else list(range(1, len(pdf.pages) + 1))
            )

            # Context retained between consecutive pages.
            previous_year_columns = {}
            previous_page_number = None

            for page_number in selected_pages:

                if (
                    not isinstance(page_number, int)
                    or isinstance(page_number, bool)
                    or page_number < 1
                    or page_number > len(pdf.pages)
                ):
                    raise ValueError(
                        f"Invalid PDF page number: {page_number}"
                    )

                page = pdf.pages[page_number - 1]

                rows = _group_words_by_row(
                    page.extract_words()
                )

                # Detect year columns on the current page.
                detected_year_columns = _detect_year_columns(rows)

                if detected_year_columns:

                    # A new year header provides a fresh layout.
                    year_columns = detected_year_columns

                elif (
                    previous_year_columns
                    and previous_page_number is not None
                    and page_number == previous_page_number + 1
                ):

                    # Reuse the previous layout only for
                    # a physically consecutive page.
                    year_columns = previous_year_columns.copy()

                else:

                    # Do not reuse stale coordinates across gaps.
                    previous_year_columns = {}
                    previous_page_number = page_number
                    continue

                # Save the current column layout.
                previous_year_columns = year_columns.copy()
                previous_page_number = page_number

                current_section = None
                pending_label = ""

                for row in rows:

                    words = row["words"]

                    # Do not interpret year headers as financial data.
                    if _is_year_header_row(
                        words,
                        year_columns,
                    ):
                        continue

                    label, values = _extract_row_values(
                        words,
                        year_columns,
                    )

                    has_financial_values = any(
                        value is not None
                        for value in values.values()
                    )

                    # Detect section headings.
                    if not has_financial_values:

                        if label.endswith(":"):

                            current_section = (
                                label.rstrip(":").strip()
                            )

                            pending_label = ""

                        elif label.rstrip().endswith(
                            ("and", "-", "–")
                        ):

                            pending_label = (
                                f"{pending_label} {label}".strip()
                            )

                        continue

                    # Complete a label continued on another row.
                    if pending_label:

                        label = (
                            f"{pending_label} {label}"
                        ).strip()

                        pending_label = ""

                    if not label:
                        continue

                    extracted_rows.append({
                        "page_number": page_number,
                        "section": current_section,
                        "label": label,
                        "values": values,
                    })

                    # A total row generally closes its subsection.
                    if label.lower().startswith("total "):
                        current_section = None

    except Exception as error:

        if isinstance(
            error,
            (FileNotFoundError, ValueError),
        ):
            raise

        raise ValueError(
            f"Unable to extract financial rows: {error}"
        ) from error

    return {
        "filename": file_path.name,
        "total_rows": len(extracted_rows),
        "rows": extracted_rows,
    }
