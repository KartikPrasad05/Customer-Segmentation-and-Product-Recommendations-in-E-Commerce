"""Customer Segmentation section (RFM prediction and aggregate cluster profiles)."""

from __future__ import annotations

import streamlit as st

from components import (
    plot_cluster_profiles_heatmap,
    render_chart_header,
    render_kpi_row,
    render_page_header,
    render_prediction_result,
)
from services import get_model_evaluation_data, predict_customer_segment


def render_segmentation(data: dict | None = None) -> None:
    """Render the customer segment predictor and aggregate RFM cluster profiles."""
    render_page_header(
        title="Customer Segmentation",
        subtitle="Predict customer segments using the trained K-Means (k=4) RFM model.",
        is_placeholder=data.get("is_placeholder", False) if data else False,
    )

    with st.form("segment_prediction_form", clear_on_submit=False):
        recency = st.number_input(
            "Recency (days since last purchase)",
            min_value=0,
            max_value=3650,
            value=30,
            step=1,
        )
        frequency = st.number_input(
            "Frequency (number of purchases)",
            min_value=1,
            max_value=500,
            value=5,
            step=1,
        )
        monetary = st.number_input(
            "Monetary (total spend £)",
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

    eval_data = get_model_evaluation_data()
    profiles = eval_data["cluster_profiles"]

    render_kpi_row(
        [
            {"label": "Deployed Clusters", "value": str(eval_data["optimal_k"]), "caption": "K-Means RFM model"},
            {"label": "Model Silhouette", "value": f"{eval_data['silhouette_score']:.4f}", "caption": f"At k={eval_data['optimal_k']}"},
            {"label": "Highest Avg Spend", "value": f"£{profiles['Monetary (£)'].max():,.2f}", "caption": "High-Value segment"},
            {"label": "Lowest Avg Recency", "value": f"{profiles['Recency (Days)'].min():.1f} days", "caption": "Most recent buyers"},
        ]
    )

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1.15, 1], gap="large")
    with col_left:
        with st.container(border=True):
            render_chart_header(
                "Aggregate RFM Cluster Profiles",
                "Normalized segment averages across Recency, Frequency, and Monetary (£)",
            )
            st.plotly_chart(
                plot_cluster_profiles_heatmap(profiles),
                width="stretch",
                config={"displayModeBar": False},
            )

    with col_right:
        with st.container(border=True):
            render_chart_header("Segment Averages Table", "Mean RFM values per cluster")
            display_df = profiles[["Segment", "Recency (Days)", "Frequency (Orders)", "Monetary (£)"]].copy()
            display_df["Recency (Days)"] = display_df["Recency (Days)"].map(lambda v: f"{v:.2f}")
            display_df["Frequency (Orders)"] = display_df["Frequency (Orders)"].map(lambda v: f"{v:.2f}")
            display_df["Monetary (£)"] = display_df["Monetary (£)"].map(lambda v: f"£{v:,.2f}")
            st.dataframe(display_df, width="stretch", hide_index=True)
