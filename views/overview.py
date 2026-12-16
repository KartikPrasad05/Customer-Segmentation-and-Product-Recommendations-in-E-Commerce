"""Overview section of the Shopper Spectrum dashboard."""

from __future__ import annotations

import streamlit as st

from components import (
    plot_country_bar,
    plot_monthly_revenue_trend,
    plot_purchase_distribution,
    plot_top_products_bar,
    render_chart_header,
    render_kpi_row,
    render_page_header,
)


def render_overview(data: dict) -> None:
    """Render business performance KPIs and overview charts."""
    render_page_header(
        title="Business Overview",
        subtitle="Key e-commerce performance metrics, sales trends, and customer activity.",
        is_placeholder=data.get("is_placeholder", False),
    )

    kpis = data["kpis"]
    render_kpi_row(
        [
            {"label": "Total Customers", "value": f"{kpis['total_customers']:,}", "caption": "Active buyers"},
            {"label": "Total Orders", "value": f"{kpis['total_orders']:,}", "caption": "Completed orders"},
            {"label": "Total Revenue", "value": f"${kpis['total_revenue']:,.0f}", "caption": "Annualized"},
            {"label": "Total Products", "value": f"{kpis['total_products']:,}", "caption": "Catalog SKUs"},
            {"label": "Avg Order Value", "value": f"${kpis['avg_order_value']:,.2f}", "caption": "Per transaction"},
        ]
    )

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns(2, gap="large")
    with col_left:
        with st.container(border=True):
            render_chart_header("Monthly Revenue Trend", "Total revenue generated per month")
            st.plotly_chart(
                plot_monthly_revenue_trend(data["monthly_sales"]),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with col_right:
        with st.container(border=True):
            render_chart_header("Top 10 Best-Selling Products", "Ranked by total revenue")
            st.plotly_chart(
                plot_top_products_bar(data["top_products"], metric="Revenue", x_label="Revenue ($)"),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    col_b_left, col_b_right = st.columns(2, gap="large")
    with col_b_left:
        with st.container(border=True):
            render_chart_header("Transactions by Country", "Order volume across top markets")
            st.plotly_chart(
                plot_country_bar(data["country_sales"], metric="Transactions", y_label="Transactions"),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with col_b_right:
        with st.container(border=True):
            render_chart_header("Customer Purchase Distribution", "Frequency of orders per customer")
            st.plotly_chart(
                plot_purchase_distribution(data["rfm"]),
                use_container_width=True,
                config={"displayModeBar": False},
            )
