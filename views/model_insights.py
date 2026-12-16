"""Model Insights section for displaying clustering and similarity evaluation."""

from __future__ import annotations

import streamlit as st

from components import (
    plot_cluster_profiles_heatmap,
    plot_elbow_curve,
    plot_product_similarity_heatmap,
    plot_silhouette_scores,
    render_chart_header,
    render_kpi_row,
    render_page_header,
)
from services import get_model_evaluation_data


def render_model_insights() -> None:
    """Render compact model evaluation visualizations using placeholder/sample outputs."""
    eval_data = get_model_evaluation_data()
    optimal_k = eval_data["optimal_k"]
    best_silhouette = eval_data["silhouette"].loc[
        eval_data["silhouette"]["k"] == optimal_k, "SilhouetteScore"
    ].iloc[0]

    is_placeholder = eval_data.get("is_placeholder", False)

    render_page_header(
        title="Model Insights",
        subtitle="Evaluation metrics for customer clustering and item-based similarity.",
        is_placeholder=is_placeholder,
    )

    render_kpi_row(
        [
            {"label": "Selected Clusters (k)", "value": str(optimal_k), "caption": "Elbow & Silhouette"},
            {
                "label": "Silhouette Score",
                "value": f"{best_silhouette:.2f}",
                "caption": "Sample evaluation" if is_placeholder else f"At k={optimal_k}",
            },
            {"label": "Similarity Metric", "value": "Cosine", "caption": "Item-based"},
        ]
    )

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns(2, gap="large")
    with col_left:
        with st.container(border=True):
            render_chart_header("K-Means Elbow Curve", "Within-cluster sum of squares across k")
            st.plotly_chart(
                plot_elbow_curve(eval_data["elbow"], optimal_k=optimal_k),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with col_right:
        with st.container(border=True):
            render_chart_header("Silhouette Score Comparison", "Cluster separation quality across k")
            st.plotly_chart(
                plot_silhouette_scores(eval_data["silhouette"], optimal_k=optimal_k),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    col_b_left, col_b_right = st.columns(2, gap="large")
    with col_b_left:
        with st.container(border=True):
            render_chart_header("Customer Cluster Profiles", "Average RFM characteristics per segment")
            st.plotly_chart(
                plot_cluster_profiles_heatmap(eval_data["cluster_profiles"]),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with col_b_right:
        with st.container(border=True):
            render_chart_header("Product Similarity Heatmap", "Sample pairwise product similarity scores")
            st.plotly_chart(
                plot_product_similarity_heatmap(
                    eval_data["similarity_labels"],
                    eval_data["similarity_matrix"],
                ),
                use_container_width=True,
                config={"displayModeBar": False},
            )
