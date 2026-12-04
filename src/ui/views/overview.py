
import pandas as pd
import streamlit as st

from src.ui.components.header import render_header
from src.ui.components.metric_cards import render_metric_grid

from src.ui.components.charts import (
    render_financial_trends,
    render_expense_breakdown,
    render_financial_comparison
)


def format_currency(value: float) -> str:
    """Format financial values in EUR millions."""
    return f"€{value:,.2f}M"


def calculate_change(
    current_value: float,
    previous_value: float
) -> tuple[float | None, str | None]:
    """Calculate absolute and relative variation."""

    absolute_change = current_value - previous_value

    if previous_value == 0:
        return None, None

    percentage_change = (
        absolute_change / abs(previous_value)
    ) * 100

    return percentage_change, f"{absolute_change:+.2f}M"


def build_metrics(
    data: pd.DataFrame,
    selected_year: str
) -> list[dict]:
    """
    Build financial KPI definitions for a selected year.

    The business interpretation of each indicator is
    separated from its mathematical variation.
    """

    current_rows = data[data["Year"] == selected_year]

    if current_rows.empty:
        return []

    current = current_rows.iloc[0]

    previous_rows = data[data["Year"] < selected_year]

    previous = (
        previous_rows.iloc[-1]
        if not previous_rows.empty
        else None
    )

    indicators = [
        {
            "label": "Total Revenue",
            "column": "Revenue",
            "trend": "positive",
            "helper": "Annual operating revenue"
        },
        {
            "label": "Net Income",
            "column": "Net Income",
            "trend": "positive",
            "helper": "Profit after expenses"
        },
        {
            "label": "Total Assets",
            "column": "Total Assets",
            "trend": "neutral",
            "helper": "Total reported assets"
        },
        {
            "label": "Total Liabilities",
            "column": "Total Liabilities",
            "trend": "negative",
            "helper": "Total reported liabilities"
        }
    ]

    metrics = []

    for indicator in indicators:

        current_value = float(
            current[indicator["column"]]
        )

        if previous is not None:

            previous_value = float(
                previous[indicator["column"]]
            )

            delta_percent, delta_absolute = calculate_change(
                current_value,
                previous_value
            )

            comparison_period = f"vs FY {previous['Year']}"

        else:

            delta_percent = None
            delta_absolute = None
            comparison_period = "No previous period"

        metrics.append({
            "label": indicator["label"],
            "value": format_currency(current_value),
            "delta_percent": delta_percent,
            "delta_absolute": delta_absolute,
            "comparison_period": comparison_period,
            "trend": indicator["trend"],
            "helper_text": indicator["helper"]
        })

    return metrics


def render_overview(
    financial_data: pd.DataFrame,
    expense_data: pd.DataFrame,
    reports: pd.DataFrame,
    company: str = "Demo Holdings Ltd.",
    reporting_period: str = "All periods"
) -> None:
    """
    Render the main financial research dashboard.
    """

    # ---------------------------------------------
    # 1. Filter data
    # ---------------------------------------------

    if reporting_period == "All periods":

        filtered_data = financial_data.copy()

    else:

        filtered_data = financial_data[
            financial_data["Year"] <= reporting_period
        ].copy()

    if filtered_data.empty:

        st.warning(
            "No financial data available for this period."
        )

        return

    selected_year = str(filtered_data.iloc[-1]["Year"])

    # ---------------------------------------------
    # 2. Page header
    # ---------------------------------------------

    render_header("Research Overview")

    st.caption(
        f"Company: {company} | "
        f"Reporting year: {selected_year} | "
        f"Currency: EUR"
    )

    st.divider()

    # ---------------------------------------------
    # 3. Financial KPI cards
    # ---------------------------------------------

    st.markdown("### Financial Performance")

    st.caption(
        "Key financial indicators and "
        "year-over-year variations."
    )

    metrics = build_metrics(
        financial_data,
        selected_year
    )

    render_metric_grid(metrics)

    st.write("")

    # ---------------------------------------------
    # 4. Main analytical charts
    # ---------------------------------------------

    st.markdown("### Financial Performance Analysis")

    left, right = st.columns([1.65, 1])

    with left:

        with st.container(border=True):

            st.markdown("#### Revenue & Profitability Trends")

            st.caption(
                "Annual evolution | EUR millions"
            )

            render_financial_trends(filtered_data)

    with right:

        with st.container(border=True):

            st.markdown("#### Operating Expense Structure")

            st.caption(
                "Illustrative expense allocation"
            )

            render_expense_breakdown(expense_data)

    st.write("")

    # ---------------------------------------------
    # 5. Financial comparison
    # ---------------------------------------------

    with st.container(border=True):

        st.markdown("#### Financial Performance Comparison")

        st.caption(
            "Revenue, expenses and net income | EUR millions"
        )

        render_financial_comparison(filtered_data)

    st.write("")

    # ---------------------------------------------
    # 6. Financial reports
    # ---------------------------------------------

    st.markdown("### Financial Research Documents")

    st.caption(
        "Available financial reports in the workspace."
    )

    visible_reports = reports[
        reports["Reporting Period"] <= selected_year
    ]

    st.dataframe(
        visible_reports,
        width="stretch",
        hide_index=True,
        column_config={
            "Document": st.column_config.TextColumn(
                "Document",
                width="large"
            ),
            "Reporting Period": st.column_config.TextColumn(
                "Reporting Period"
            ),
            "Pages": st.column_config.NumberColumn(
                "Pages",
                format="%d"
            ),
            "Document Type": st.column_config.TextColumn(
                "Document Type"
            ),
            "Status": st.column_config.TextColumn(
                "Status"
            )
        }
    )

    st.caption(
        "Demonstration environment: all financial figures "
        "and report metadata are synthetic."
    )
