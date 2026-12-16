"""Sales & Product Analytics section."""

from __future__ import annotations

import streamlit as st

from components import (
    plot_country_bar,
    plot_monthly_sales_trend,
    plot_order_value_distribution,
    plot_top_products_bar,
    render_chart_header,
    render_page_header,
)

PRIMARY_BLUE = "#2563EB"
SOFT_TEAL = "#0D9488"


def render_analytics(data: dict) -> None:
    """Render aggregate sales, country, product, and order value analytics."""
    render_page_header(
        title="Sales & Product Analytics",
        subtitle="Aggregate monthly order volume, product performance, geographic revenue (£), and order value distribution.",
        is_placeholder=data.get("is_placeholder", False),
    )

    with st.container(border=True):
        render_chart_header("Monthly Sales & Orders Trend", "Revenue (£) alongside completed order volume")
        st.plotly_chart(
            plot_monthly_sales_trend(data["monthly_sales"]),
            width="stretch",
            config={"displayModeBar": False},
        )

    col_left, col_right = st.columns(2, gap="large")
    with col_left:
        with st.container(border=True):
            render_chart_header("Top 10 Products by Quantity Sold", "Highest unit volume items")
            st.plotly_chart(
                plot_top_products_bar(
                    data["top_products"],
                    metric="QuantitySold",
                    x_label="Units Sold",
                    color=SOFT_TEAL,
                ),
                width="stretch",
                config={"displayModeBar": False},
            )

    with col_right:
        with st.container(border=True):
            render_chart_header("Top 10 Products by Revenue", "Highest revenue-generating items (£)")
            st.plotly_chart(
                plot_top_products_bar(
                    data["top_products"],
                    metric="Revenue",
                    x_label="Revenue (£)",
                    color=PRIMARY_BLUE,
                ),
                width="stretch",
                config={"displayModeBar": False},
            )

    col_b_left, col_b_right = st.columns(2, gap="large")
    with col_b_left:
        with st.container(border=True):
            render_chart_header("Revenue by Country", "Top international markets by total revenue (£)")
            st.plotly_chart(
                plot_country_bar(
                    data["country_sales"],
                    metric="Revenue",
                    y_label="Revenue (£)",
                    color=PRIMARY_BLUE,
                ),
                width="stretch",
                config={"displayModeBar": False},
            )

    with col_b_right:
        with st.container(border=True):
            render_chart_header("Order Value Distribution", "Aggregated order counts by spend range (£)")
            st.plotly_chart(
                plot_order_value_distribution(data["order_value_distribution"]),
                width="stretch",
                config={"displayModeBar": False},
            )
