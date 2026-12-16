
"""Product Recommendations section."""

from __future__ import annotations

import streamlit as st

from components import render_page_header, render_recommendation_cards
from services import get_product_recommendations


def render_recommendations(data: dict) -> None:
    """Render product recommendations."""

    render_page_header(
        title="Product Recommender",
        is_placeholder=data.get("is_placeholder", False),
    )

    available_products = data.get("available_products", [])

    default_product = (
        available_products[0]
        if available_products
        else "White Hanging Heart T-Light Holder"
    )

    with st.form("recommendation_form", clear_on_submit=False):
        product_query = st.text_input(
            "Enter Product Name",
            value=default_product,
            placeholder="e.g., White Hanging Heart T-Light Holder",
        )
        submitted = st.form_submit_button("Recommend")

    if submitted:
        if not product_query.strip():
            st.warning(
                "Please enter a product name before requesting recommendations."
            )
            return

        try:
            recommendations = get_product_recommendations(
                product_query.strip()
            )

            if recommendations:
                render_recommendation_cards(
                    recommendations,
                    product_query.strip(),
                )
            else:
                st.info(
                    "No recommendations found for this product. "
                    "Please check the product name and try again."
                )

        except ValueError as exc:
            st.error(str(exc))
