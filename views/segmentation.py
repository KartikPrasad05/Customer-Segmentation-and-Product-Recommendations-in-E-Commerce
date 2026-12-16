"""Customer Segmentation section (RFM analysis and segment prediction)."""

from __future__ import annotations

import streamlit as st

from components import (
    plot_rfm_comparison,
    plot_rfm_metrics_comparison,
    plot_segment_donut,
    plot_segmentation_scatter,
    render_chart_header,
    render_kpi_row,
    render_page_header,
    render_prediction_result,
)
from services import predict_customer_segment

SEGMENT_ORDER = ["High-Value", "Regular", "Occasional", "At-Risk"]


def render_segmentation(data: dict) -> None:
    """Render the clean customer segment predictor and RFM segmentation analytics."""
    render_page_header(
        title="Customer Segmentation",
        is_placeholder=data.get("is_placeholder", False),
    )

    with st.form("segment_prediction_form", clear_on_submit=False):
        recency = st.number_input(
            "Recency (days since last purchase)",
            min_value=0,
            max_value=3650,
            value=325,
            step=1,
        )
        frequency = st.number_input(
            "Frequency (number of purchases)",
            min_value=1,
            max_value=500,
            value=1,
            step=1,
        )
        monetary = st.number_input(
            "Monetary (total spend)",
            min_value=0.0,
            max_value=10000000.0,
            value=1200.0,
            step=50.0,
            format="%.2f",
        )
        submitted = st.form_submit_button("Predict Segment")

    if submitted:
        try:
            result = predict_customer_segment(
                recency=float(recency),
                frequency=int(frequency),
                monetary=float(monetary),
            )
            render_prediction_result(result)
        except ValueError as exc:
            st.error(str(exc))

    st.divider()

    rfm_df = data["rfm"]
    total_analysed = len(rfm_df)
    avg_recency = rfm_df["Recency"].mean()
    avg_frequency = rfm_df["Frequency"].mean()
    avg_monetary = rfm_df["Monetary"].mean()

    render_kpi_row(
        [
            {"label": "Customers Analysed", "value": f"{total_analysed:,}", "caption": "RFM scored"},
            {"label": "Customer Segments", "value": "4", "caption": "High-Value to At-Risk"},
            {"label": "Avg Recency", "value": f"{avg_recency:.1f} days", "caption": "Since last order"},
            {"label": "Avg Frequency", "value": f"{avg_frequency:.1f}", "caption": "Orders per customer"},
            {"label": "Avg Monetary", "value": f"${avg_monetary:,.0f}", "caption": "Lifetime spend"},
        ]
    )

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    segment_counts = rfm_df["Segment"].value_counts().reindex(SEGMENT_ORDER, fill_value=0)
    render_kpi_row(
        [
            {
                "label": seg,
                "value": f"{int(segment_counts[seg]):,}",
                "caption": f"{(segment_counts[seg] / total_analysed * 100):.1f}% of customers",
            }
            for seg in SEGMENT_ORDER
        ]
    )

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns(2, gap="large")
    with col_left:
        with st.container(border=True):
            render_chart_header("Customer Segment Distribution", "Share of customers across the 4 segments")
            st.plotly_chart(
                plot_segment_donut(rfm_df),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with col_right:
        with st.container(border=True):
            render_chart_header("RFM Comparison", "Normalized Recency, Frequency, and Monetary scores")
            st.plotly_chart(
                plot_rfm_comparison(rfm_df),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with st.container(border=True):
        render_chart_header(
            "Customer Segmentation Visualization",
            "Recency vs. Monetary spend (bubble size represents purchase frequency)",
        )
        st.plotly_chart(
            plot_segmentation_scatter(rfm_df),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    with st.container(border=True):
        render_chart_header("RFM Metrics Comparison", "Average Recency, Frequency, and Monetary values per segment")
        st.plotly_chart(
            plot_rfm_metrics_comparison(rfm_df),
            use_container_width=True,
            config={"displayModeBar": False},
        )
