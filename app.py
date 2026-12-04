
import streamlit as st

from src.demo_data import (
    get_financial_data,
    get_expense_data,
    get_demo_reports
)

from src.ui.styles.theme import load_theme

from src.ui.components.sidebar import render_sidebar
from src.ui.components.header import render_header

from src.ui.views.overview import render_overview


# =====================================================
# 1. APPLICATION CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Financial Reports Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_theme()


# =====================================================
# 2. LOAD DEMONSTRATION DATA
# =====================================================

financial_data = get_financial_data()

expense_data = get_expense_data()

reports = get_demo_reports()


# =====================================================
# 3. GLOBAL NAVIGATION
# =====================================================

navigation = render_sidebar()

selected_page = navigation["page"]

selected_company = navigation["company"]

selected_period = navigation["period"]


# =====================================================
# 4. PAGE ROUTING
# =====================================================

if selected_page == "Research Overview":

    render_overview(
        financial_data=financial_data,
        expense_data=expense_data,
        reports=reports,
        company=selected_company,
        reporting_period=selected_period
    )


elif selected_page == "Document Intelligence":

    render_header(selected_page)

    st.info(
        "Document management and PDF ingestion "
        "will be implemented in the next milestone."
    )


elif selected_page == "Financial Statements":

    render_header(selected_page)

    st.info(
        "Financial statement exploration "
        "will be implemented in the next milestone."
    )


elif selected_page == "Quantitative Analytics":

    render_header(selected_page)

    st.info(
        "Advanced financial ratios and quantitative "
        "analysis will be implemented in the next milestone."
    )


elif selected_page == "AI Extraction Lab":

    render_header(selected_page)

    st.info(
        "LLM extraction, structured outputs and "
        "validation monitoring will be implemented later."
    )


elif selected_page == "Evidence Explorer":

    render_header(selected_page)

    st.info(
        "Source document traceability and evidence "
        "verification will be implemented later."
    )
