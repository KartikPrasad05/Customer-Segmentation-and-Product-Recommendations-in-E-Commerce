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
    """Render model evaluation visualizations from saved evaluation artifacts."""
    eval_data = get_model_evaluation_data()
    optimal_k = eval_data["optimal_k"]
    selected_silhouette = eval_data["silhouette_score"]
    best_k = eval_data["best_silhouette_k"]
    best_silhouette = eval_data["best_silhouette_score"]
    is_placeholder = eval_data.get("is_placeholder", False)

    render_page_header(
        title="Model Insights",
        subtitle="Evaluation metrics for customer clustering (K-Means) and item-based similarity.",
        is_placeholder=is_placeholder,
    )

    render_kpi_row(
        [
            {"label": "Deployed Clusters (k)", "value": str(optimal_k), "caption": "Selected K-Means model"},
            {
                "label": f"Model Silhouette (k={optimal_k})",
                "value": f"{selected_silhouette:.4f}",
                "caption": "Deployed configuration",
            },
            {
                "label": f"Best Silhouette (k={best_k})",
                "value": f"{best_silhouette:.4f}",
                "caption": "Highest evaluated score",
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
                width="stretch",
                config={"displayModeBar": False},
            )

    with col_right:
        with st.container(border=True):
            render_chart_header(
                "Silhouette Score Comparison",
                f"Blue: deployed k={optimal_k} ({selected_silhouette:.4f}) | Teal: highest k={best_k} ({best_silhouette:.4f})",
            )
            st.plotly_chart(
                plot_silhouette_scores(
                    eval_data["silhouette"],
                    optimal_k=optimal_k,
                    best_k=best_k,
                ),
                width="stretch",
                config={"displayModeBar": False},
            )

    col_b_left, col_b_right = st.columns(2, gap="large")
    with col_b_left:
        with st.container(border=True):
            render_chart_header("Customer Cluster Profiles", "Average RFM characteristics per segment (£)")
            st.plotly_chart(
                plot_cluster_profiles_heatmap(eval_data["cluster_profiles"]),
                width="stretch",
                config={"displayModeBar": False},
            )

    with col_b_right:
        with st.container(border=True):
            render_chart_header("Product Similarity Heatmap", "Pairwise item similarity scores")
            st.plotly_chart(
                plot_product_similarity_heatmap(
                    eval_data["similarity_labels"],
                    eval_data["similarity_matrix"],
                ),
                width="stretch",
                config={"displayModeBar": False},
            )
