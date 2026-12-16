"""Sales & Product Analytics section."""

from __future__ import annotations

import streamlit as st

from components import (
    plot_country_bar,
    plot_customer_spending_distribution,
    plot_monthly_sales_trend,
    plot_top_products_bar,
    plot_transaction_value_distribution,
    render_chart_header,
    render_page_header,
)

PRIMARY_BLUE = "#2563EB"
SOFT_TEAL = "#0D9488"


def render_analytics(data: dict) -> None:
    """Render detailed sales, country, product, and spending analytics."""
    render_page_header(
        title="Sales & Product Analytics",
        subtitle="Deep dive into monthly order volume, top-selling products, geographic revenue, and spend distributions.",
        is_placeholder=data.get("is_placeholder", False),
    )

    with st.container(border=True):
        render_chart_header("Monthly Sales Trend", "Revenue ($) alongside completed order volume")
        st.plotly_chart(
            plot_monthly_sales_trend(data["monthly_sales"]),
            use_container_width=True,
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
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with col_right:
        with st.container(border=True):
            render_chart_header("Revenue by Country", "Top international markets by total revenue")
            st.plotly_chart(
                plot_country_bar(
                    data["country_sales"],
                    metric="Revenue",
                    y_label="Revenue ($)",
                    color=PRIMARY_BLUE,
                ),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    col_b_left, col_b_right = st.columns(2, gap="large")
    with col_b_left:
        with st.container(border=True):
            render_chart_header("Transaction Value Distribution", "Spread of individual order totals")
            st.plotly_chart(
                plot_transaction_value_distribution(data["transaction_values"]),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with col_b_right:
        with st.container(border=True):
            render_chart_header("Customer Spending Distribution", "Distribution of lifetime customer spend")
            st.plotly_chart(
                plot_customer_spending_distribution(data["rfm"]),
                use_container_width=True,
                config={"displayModeBar": False},
            )
