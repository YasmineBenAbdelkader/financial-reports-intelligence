
from pathlib import Path
import re

import pdfplumber


NUMBER_PATTERN = re.compile(
    r"^\(?-?\$?[\d,]+(?:\.\d+)?\)?$"
)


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
        row["words"].sort(key=lambda word: word["x0"])

    return rows


def _detect_year_columns(rows: list[dict]) -> dict:
    """
    Detect financial year columns using the year header coordinates.
    """
    for row in rows:
        year_columns = {}

        for word in row["words"]:
            token = word["text"].strip()

            if re.fullmatch(r"20\d{2}", token):
                year_columns[token] = word["x1"]

        if len(year_columns) >= 2:
            return year_columns

    return {}


def _extract_row_values(
    words: list[dict],
    year_columns: dict,
    tolerance: float = 12,
) -> tuple[str, dict]:
    """
    Separate financial values from the descriptive label.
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

        # Keep all other tokens, including explanatory numbers.
        if token != "$":
            label_parts.append(token)

    return " ".join(label_parts).strip(), values


def extract_financial_rows(
    file_path: str | Path,
    page_numbers: list[int] | None = None,
) -> dict:
    """
    Extract financial statement rows using PDF word coordinates.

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

            for page_number in selected_pages:

                if page_number < 1 or page_number > len(pdf.pages):
                    raise ValueError(
                        f"Invalid PDF page number: {page_number}"
                    )

                page = pdf.pages[page_number - 1]

                rows = _group_words_by_row(
                    page.extract_words()
                )

                year_columns = _detect_year_columns(rows)

                if not year_columns:
                    continue

                pending_label = ""
                current_section = None

                for row in rows:

                    label, values = _extract_row_values(
                        row["words"],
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

                        # Preserve labels continuing on the next row.
                        elif label.rstrip().endswith(("and", "-", "–")):
                            pending_label = (
                                f"{pending_label} {label}".strip()
                            )

                        continue

                    # Complete a label continued from a previous row.
                    if pending_label:
                        label = (
                            f"{pending_label} {label}"
                        ).strip()

                        pending_label = ""

                    if not label:
                        continue

                    # Save the extracted financial row.
                    extracted_rows.append({
                        "page_number": page_number,
                        "section": current_section,
                        "label": label,
                        "values": values,
                    })

                    # A total row generally closes its current subsection.
                    if label.lower().startswith("total "):
                        current_section = None

    except Exception as error:
        if isinstance(error, (FileNotFoundError, ValueError)):
            raise

        raise ValueError(
            f"Unable to extract financial rows: {error}"
        ) from error

    return {
        "filename": file_path.name,
        "total_rows": len(extracted_rows),
        "rows": extracted_rows,
    }
