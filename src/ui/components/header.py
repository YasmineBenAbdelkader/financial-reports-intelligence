
import streamlit as st


PAGE_METADATA = {
    "Research Overview": {
        "eyebrow": "RESEARCH WORKSPACE",
        "title": "Financial Research Overview",
        "description": (
            "Monitor financial performance, "
            "key indicators and reporting trends."
        )
    },

    "Document Intelligence": {
        "eyebrow": "DOCUMENT PROCESSING",
        "title": "Document Intelligence",
        "description": (
            "Upload, process and manage financial reports."
        )
    },

    "Financial Statements": {
        "eyebrow": "FINANCIAL DATA",
        "title": "Financial Statements Explorer",
        "description": (
            "Explore structured financial statements "
            "and extracted indicators."
        )
    },

    "Quantitative Analytics": {
        "eyebrow": "QUANTITATIVE RESEARCH",
        "title": "Quantitative Analytics",
        "description": (
            "Analyze profitability, liquidity, "
            "leverage and financial performance."
        )
    },

    "AI Extraction Lab": {
        "eyebrow": "ARTIFICIAL INTELLIGENCE",
        "title": "AI Extraction Laboratory",
        "description": (
            "Inspect structured extraction, "
            "validation and data quality."
        )
    },

    "Evidence Explorer": {
        "eyebrow": "TRACEABILITY",
        "title": "Evidence Explorer",
        "description": (
            "Verify extracted financial information "
            "against original source documents."
        )
    }
}


def render_header(page: str) -> None:
    """
    Render a consistent page header.
    """

    metadata = PAGE_METADATA[page]

    left, right = st.columns([4, 1])

    with left:

        st.markdown(
            f"""
            <div class="page-eyebrow">
                {metadata["eyebrow"]}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.title(metadata["title"])

        st.markdown(
            f"""
            <div class="page-description">
                {metadata["description"]}
            </div>
            """,
            unsafe_allow_html=True
        )

    with right:

        st.markdown(
            """
            <div style="
                text-align:right;
                padding-top:12px;
            ">
                <span style="
                    background:#EDF4FF;
                    color:#3978D5;
                    border-radius:6px;
                    padding:7px 11px;
                    font-size:11px;
                    font-weight:700;
                ">
                    DEMO ENVIRONMENT
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")
