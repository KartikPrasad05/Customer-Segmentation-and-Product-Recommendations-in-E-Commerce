
"""Shopper Spectrum - E-Commerce Analytics Dashboard."""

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
    page_icon="SS",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_OPTIONS = {
    "Home": "overview",
    "Clustering": "segmentation",
    "Recommendation": "recommendations",
    "Sales & Analytics": "analytics",
    "Model Insights": "model_insights",
}


def main() -> None:
    """Initialize styling, navigation, and the selected dashboard page."""

    inject_global_styles()

    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 0 0 0.6rem 0.25rem;">
                <div style="font-size: 1.05rem; font-weight: 700; color: #1E293B;">
                    Shopper Spectrum
                </div>
                <div style="font-size: 0.76rem; color: #64748B;">
                    E-Commerce Analytics
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected_label = st.radio(
            "Navigation",
            options=list(NAV_OPTIONS.keys()),
            label_visibility="collapsed",
        )

    page = NAV_OPTIONS[selected_label]

    try:
        if page == "overview":
            render_overview(get_dashboard_data())

        elif page == "segmentation":
            render_segmentation()

        elif page == "recommendations":
            render_recommendations()

        elif page == "analytics":
            render_analytics(get_dashboard_data())

        elif page == "model_insights":
            render_model_insights()

    except FileNotFoundError as exc:
        st.error("Required dashboard data or model file is missing.")
        st.caption(str(exc))

    except (ValueError, KeyError, TypeError) as exc:
        st.error("The selected dashboard section could not be loaded.")
        st.caption(str(exc))


if __name__ == "__main__":
    main()
