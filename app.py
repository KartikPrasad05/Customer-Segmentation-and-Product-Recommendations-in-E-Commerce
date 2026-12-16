"""Shopper Spectrum – E-Commerce Customer Segmentation & Product Recommendations."""

from __future__ import annotations

import streamlit as st

from components import inject_global_styles
from services import get_dashboard_data
from views import (
    render_analytics,
    render_model_insights,
    render_overview,
    render_recommendations,
    render_segmentation,
)

st.set_page_config(
    page_title="Shopper Spectrum | E-Commerce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_OPTIONS = {
    "🖥️  Home": "overview",
    "📋  Clustering": "segmentation",
    "🛍️  Recommendation": "recommendations",
    "📈  Sales & Analytics": "analytics",
    "⚙️  Model Insights": "model_insights",
}


def main() -> None:
    """Initialize styling, sidebar navigation, and render the selected section."""
    inject_global_styles()

    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 0 0.25rem 0.6rem 0.25rem;">
                <div style="font-size: 1.05rem; font-weight: 700; color: #1E293B;">Shopper Spectrum</div>
                <div style="font-size: 0.76rem; color: #64748B;">E-Commerce Analytics</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected_label = st.radio(
            "Navigation",
            options=list(NAV_OPTIONS.keys()),
            label_visibility="collapsed",
        )

    page_key = NAV_OPTIONS[selected_label]
    data = get_dashboard_data()

    if page_key == "overview":
        render_overview(data)
    elif page_key == "segmentation":
        render_segmentation(data)
    elif page_key == "recommendations":
        render_recommendations(data)
    elif page_key == "analytics":
        render_analytics(data)
    elif page_key == "model_insights":
        render_model_insights()


if __name__ == "__main__":
    main()
