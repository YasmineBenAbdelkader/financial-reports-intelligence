
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


CHART_COLORS = {
    "revenue": "#3978D5",
    "income": "#16865B",
    "expenses": "#D9534F",
    "grid": "#E9EDF3",
    "text": "#68778D"
}


def _base_layout(fig, height=350):
    """Apply a consistent layout to Plotly figures."""

    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=15, r=15, t=30, b=15),
        font=dict(
            family="Inter, sans-serif",
            color=CHART_COLORS["text"],
            size=11
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        legend=dict(
            orientation="h",
            y=1.15,
            x=0
        )
    )

    fig.update_xaxes(
        showgrid=False,
        showline=True,
        linecolor=CHART_COLORS["grid"]
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=CHART_COLORS["grid"],
        zeroline=False
    )

    return fig


def render_financial_trends(
    data: pd.DataFrame
) -> None:
    """
    Display revenue and net income evolution.
    """

    required_columns = {
        "Year",
        "Revenue",
        "Net Income"
    }

    if not required_columns.issubset(data.columns):
        st.warning("Financial trend data is incomplete.")
        return

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=data["Year"],
            y=data["Revenue"],
            name="Revenue",
            mode="lines+markers",
            line=dict(
                color=CHART_COLORS["revenue"],
                width=3
            ),
            marker=dict(size=7),
            hovertemplate=(
                "Year: %{x}<br>"
                "Revenue: €%{y:.2f}M"
                "<extra></extra>"
            )
        )
    )

    fig.add_trace(
        go.Scatter(
            x=data["Year"],
            y=data["Net Income"],
            name="Net Income",
            mode="lines+markers",
            line=dict(
                color=CHART_COLORS["income"],
                width=3
            ),
            marker=dict(size=7),
            hovertemplate=(
                "Year: %{x}<br>"
                "Net income: €%{y:.2f}M"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        yaxis_title="EUR (Millions)",
        xaxis_title=None
    )

    _base_layout(fig, height=360)

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False}
    )


def render_expense_breakdown(
    expense_data: pd.DataFrame
) -> None:
    """
    Display operating expense composition.
    """

    required_columns = {"Category", "Amount"}

    if not required_columns.issubset(expense_data.columns):
        st.warning("Expense breakdown data is incomplete.")
        return

    fig = go.Figure(
        data=[
            go.Pie(
                labels=expense_data["Category"],
                values=expense_data["Amount"],
                hole=0.68,
                sort=False,
                marker=dict(
                    colors=[
                        "#3978D5",
                        "#16865B",
                        "#E6AE55",
                        "#AAB6C5",
                        "#8B79C6"
                    ]
                ),
                textinfo="percent",
                textposition="outside",
                hovertemplate=(
                    "%{label}<br>"
                    "Share: %{percent}"
                    "<extra></extra>"
                )
            )
        ]
    )

    fig.update_layout(
        height=360,
        showlegend=True,
        legend=dict(
            orientation="h",
            y=-0.12,
            x=0
        ),
        margin=dict(l=15, r=15, t=20, b=50),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter, sans-serif",
            size=11,
            color=CHART_COLORS["text"]
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False}
    )


def render_financial_comparison(
    data: pd.DataFrame
) -> None:
    """
    Display a grouped comparison of revenue,
    expenses and net income.
    """

    required_columns = {
        "Year",
        "Revenue",
        "Expenses",
        "Net Income"
    }

    if not required_columns.issubset(data.columns):
        st.warning("Comparison data is incomplete.")
        return

    fig = go.Figure()

    series = [
        ("Revenue", CHART_COLORS["revenue"]),
        ("Expenses", CHART_COLORS["expenses"]),
        ("Net Income", CHART_COLORS["income"])
    ]

    for column, color in series:
        fig.add_trace(
            go.Bar(
                x=data["Year"],
                y=data[column],
                name=column,
                marker_color=color
            )
        )

    fig.update_layout(
        barmode="group",
        yaxis_title="EUR (Millions)",
        xaxis_title=None
    )

    _base_layout(fig, height=360)

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False}
    )
