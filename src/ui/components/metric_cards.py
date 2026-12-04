
from html import escape
from textwrap import dedent

import streamlit as st


def render_metric_card(
    label: str,
    value: str,
    delta_percent: float | None = None,
    delta_absolute: str | None = None,
    comparison_period: str = "vs previous period",
    trend: str = "neutral",
    helper_text: str | None = None,
) -> None:
    """
    Display a financial KPI card.
    """

    trend_styles = {
        "positive": {
            "color": "#16865B",
            "background": "#EAF7F0",
        },
        "negative": {
            "color": "#D9534F",
            "background": "#FFF0EF",
        },
        "neutral": {
            "color": "#68778D",
            "background": "#F0F2F5",
        },
    }

    if trend not in trend_styles:
        raise ValueError(
            "trend must be positive, negative, or neutral."
        )

    style = trend_styles[trend]

    safe_label = escape(str(label))
    safe_value = escape(str(value))
    safe_comparison = escape(str(comparison_period))

    safe_absolute = (
        escape(str(delta_absolute))
        if delta_absolute is not None
        else "N/A"
    )

    safe_helper = (
        escape(str(helper_text))
        if helper_text
        else ""
    )

    if delta_percent is None:
        arrow = "—"
        percentage = "N/A"
    else:
        arrow = (
            "↑" if delta_percent > 0
            else "↓" if delta_percent < 0
            else "—"
        )
        percentage = f"{abs(delta_percent):.1f}%"

    safe_percentage = escape(percentage)

    html = f"""
    <div style="
        background: #FFFFFF;
        border: 1px solid #E3E8EF;
        border-radius: 10px;
        padding: 18px 16px;
        min-height: 185px;
        box-sizing: border-box;
        font-family: Inter, Manrope, sans-serif;
    ">

        <div style="
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 0.8px;
            text-transform: uppercase;
            color: #68778D;
            margin-bottom: 12px;
        ">
            {safe_label}
        </div>

        <div style="
            font-size: 27px;
            font-weight: 750;
            color: #172B4D;
            margin-bottom: 17px;
            line-height: 1.3;
        ">
            {safe_value}
        </div>

        <div style="
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 7px;
            margin-bottom: 12px;
        ">

            <span style="
                display: inline-block;
                padding: 5px 8px;
                border-radius: 5px;
                font-size: 11px;
                font-weight: 700;
                color: {style['color']};
                background: {style['background']};
            ">
                {arrow} {safe_percentage}
            </span>

            <span style="
                font-size: 11px;
                color: #68778D;
            ">
                {safe_comparison}
            </span>

        </div>

        <div style="
            font-size: 11px;
            color: #8995A5;
            margin-bottom: 8px;
        ">
            Absolute change: {safe_absolute}
        </div>

        <div style="
            font-size: 11px;
            color: #68778D;
            line-height: 1.5;
        ">
            {safe_helper}
        </div>

    </div>
    """

    st.html(dedent(html).strip())


def render_metric_grid(metrics: list[dict]) -> None:
    """
    Display multiple KPI cards in a horizontal grid.
    """

    if not metrics:
        return

    columns = st.columns(len(metrics), gap="medium")

    for column, metric in zip(columns, metrics):
        with column:
            render_metric_card(
                label=metric.get("label", "N/A"),
                value=metric.get("value", "N/A"),
                delta_percent=metric.get("delta_percent"),
                delta_absolute=metric.get("delta_absolute"),
                comparison_period=metric.get(
                    "comparison_period",
                    "vs previous period",
                ),
                trend=metric.get("trend", "neutral"),
                helper_text=metric.get("helper_text"),
            )
