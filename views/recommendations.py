"""Product Recommendations section."""

from __future__ import annotations

import streamlit as st

from components import render_page_header, render_recommendation_cards
from services import get_product_recommendations


def render_recommendations(data: dict | None = None) -> None:
    """Render product recommendations using public catalog and similarity pairs."""
    render_page_header(
        title="Product Recommender",
        subtitle="Search by product code (e.g., 10002) or product description to find up to 5 similar items.",
        is_placeholder=data.get("is_placeholder", False) if data else False,
    )

    with st.form("recommendation_form", clear_on_submit=False):
        product_query = st.text_input(
            "Enter Product Code or Name",
            value="",
            placeholder="e.g., 10002 or WHITE HANGING HEART T-LIGHT HOLDER",
        )
        submitted = st.form_submit_button("Recommend")

    if submitted:
        if not product_query.strip():
            st.warning("Please enter a product code or name before requesting recommendations.")
            return

        try:
            recommendations = get_product_recommendations(product_query.strip())
            if recommendations:
                render_recommendation_cards(recommendations, product_query.strip())
            else:
                st.info(
                    "No matching product or recommendations found. "
                    "Please check the product code or description and try again."
                )
        except ValueError as exc:
            st.error(str(exc))
