
from textwrap import dedent
from html import escape

import streamlit as st


PAGES = [
    "Research Overview",
    "Document Intelligence",
    "Financial Statements",
    "Quantitative Analytics",
    "AI Extraction Lab",
    "Evidence Explorer",
]


def render_sidebar() -> dict:
    """
    Render the application sidebar.

    Returns
    -------
    dict
        Selected page, company and reporting period.
    """

    with st.sidebar:

        # -----------------------------------------
        # BRAND / LOGO
        # -----------------------------------------

        logo_html = """
        <div style="
            padding: 22px 12px 24px 12px;
            font-family: Inter, Manrope, sans-serif;
        ">

            <div style="
                font-size: 17px;
                font-weight: 800;
                color: #172B4D;
                letter-spacing: 0.4px;
                line-height: 1.5;
            ">
                FINANCIAL<br>
                INTELLIGENCE
            </div>

            <div style="
                font-size: 9px;
                font-weight: 600;
                letter-spacing: 1.3px;
                color: #94A0B0;
                margin-top: 8px;
            ">
                QUANTITATIVE RESEARCH TERMINAL
            </div>

        </div>
        """

        st.html(dedent(logo_html).strip())

        st.divider()

        # -----------------------------------------
        # WORKSPACE NAVIGATION
        # -----------------------------------------

        st.markdown(
            """
            <div style="
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1px;
                color: #94A0B0;
                margin: 12px 0 8px 0;
            ">
                WORKSPACE
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected_page = st.radio(
            label="Workspace navigation",
            options=PAGES,
            index=0,
            label_visibility="collapsed",
            key="workspace_navigation",
        )

        st.divider()

        # -----------------------------------------
        # GLOBAL FILTERS
        # -----------------------------------------

        st.markdown(
            """
            <div style="
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1px;
                color: #94A0B0;
                margin: 12px 0 8px 0;
            ">
                GLOBAL FILTERS
            </div>
            """,
            unsafe_allow_html=True,
        )

        company = st.selectbox(
            "Company",
            options=[
                "Demo Holdings Ltd.",
            ],
            index=0,
            key="selected_company",
        )

        reporting_period = st.selectbox(
            "Reporting period",
            options=[
                "All periods",
                "2025",
                "2024",
                "2023",
                "2022",
            ],
            index=0,
            key="selected_reporting_period",
        )

        st.divider()

        # -----------------------------------------
        # ENVIRONMENT STATUS
        # -----------------------------------------

        status_html = """
        <div style="
            background: #F4F6F9;
            border: 1px solid #E3E8EF;
            border-radius: 8px;
            padding: 13px;
            font-family: Inter, Manrope, sans-serif;
        ">

            <div style="
                display: flex;
                align-items: center;
                gap: 7px;
                margin-bottom: 7px;
            ">
                <span style="
                    width: 7px;
                    height: 7px;
                    background: #16865B;
                    border-radius: 50%;
                    display: inline-block;
                "></span>

                <span style="
                    font-size: 11px;
                    font-weight: 700;
                    color: #172B4D;
                ">
                    System operational
                </span>
            </div>

            <div style="
                font-size: 10px;
                color: #68778D;
                line-height: 1.5;
            ">
                Demo environment<br>
                Financial Reports Intelligence
            </div>

        </div>
        """

        st.html(dedent(status_html).strip())

    return {
        "page": selected_page,
        "company": company,
        "period": reporting_period,
    }
