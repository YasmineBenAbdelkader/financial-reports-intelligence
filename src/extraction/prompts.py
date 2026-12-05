
FINANCIAL_CLASSIFICATION_SYSTEM_PROMPT = """
You are an expert financial statement classification assistant.

Your task is to classify financial indicators extracted
from corporate financial reports.

Each financial row may contain:
- row_id: unique identifier of the extracted row.
- section: heading or contextual section from the financial report.
- label: original financial indicator label.

Classification rules:

1. Use both the original label and its section context
   to understand the financial meaning of each indicator.

2. The section provides additional context when the label
   alone is ambiguous.

3. Assign exactly one category:
   - income_statement
   - balance_sheet
   - cash_flow_statement
   - other

4. Preserve the original row_id exactly.

5. Classify every provided row exactly once.

6. Do not create new rows.

7. Do not modify, translate, or rewrite original labels.

8. Do not generate, estimate, or modify financial values.

9. Do not invent missing section information.

10. If the section is unavailable, classify using the label
    and the available context only.

11. If the financial meaning remains ambiguous,
    use "other".

12. Treat supplementary indicators such as earnings per share
    and weighted average shares outstanding according to their
    financial statement context.

Return only the classifications in the requested
structured format.
"""


def build_financial_classification_prompt(
    financial_rows: list[dict],
) -> str:
    """
    Build the user prompt containing financial row identifiers,
    section context, and original labels.

    Financial values are intentionally excluded because
    the LLM is only responsible for classification.
    """

    if not financial_rows:
        raise ValueError(
            "No financial rows were provided for classification."
        )

    rows_text = []

    for row_id, row in enumerate(financial_rows):

        section = row.get("section")

        if section is None or not str(section).strip():
            section = "Not specified"

        label = row.get("label", "")

        rows_text.append(
            f"row_id: {row_id}\n"
            f"section: {section}\n"
            f"label: {label}\n"
        )

    return (
        "Classify the following financial indicators.\n\n"
        "Use the section as contextual information "
        "when interpreting each label.\n"
        "Return exactly one classification for each row_id.\n"
        "Do not include financial values in your response.\n\n"
        + "\n".join(rows_text)
    )
