"""Reusable UI components and styling for the Shopper Spectrum dashboard."""

from __future__ import annotations

import html
import streamlit as st

SEGMENT_STYLES = {
    "High-Value": {"bg": "#EFF6FF", "text": "#1D4ED8", "border": "#BFDBFE"},
    "Regular": {"bg": "#F0FDFA", "text": "#0F766E", "border": "#99F6E4"},
    "Occasional": {"bg": "#F8FAFC", "text": "#475569", "border": "#CBD5E1"},
    "At-Risk": {"bg": "#FEF2F2", "text": "#B91C1C", "border": "#FECACA"},
}


def inject_global_styles() -> None:
    """Apply minimal light-theme CSS matching the clean card-sidebar layout."""
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #FFFFFF;
            color: #1E293B;
        }
        [data-testid="stSidebar"] {
            background-color: #F0F2F6;
            border-right: 1px solid #E5E7EB;
        }
        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1.5rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        /* Style sidebar radio buttons to look like clean option-menu pills inside a white card */
        [data-testid="stSidebar"] [role="radiogroup"] {
            gap: 0.35rem;
            background-color: #FFFFFF;
            border-radius: 10px;
            padding: 0.75rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
            border: 1px solid #E5E7EB;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label {
            width: 100%;
            padding: 0.55rem 0.75rem;
            border-radius: 6px;
            margin: 0 !important;
            cursor: pointer;
            transition: background-color 0.15s ease;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background-color: #F1F5F9;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
            display: none !important;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
            background-color: #2563EB !important;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"] p,
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
            color: #FFFFFF !important;
            font-weight: 600 !important;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label p {
            color: #1E293B;
            font-size: 0.92rem;
            font-weight: 500;
            margin: 0;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2.5rem;
            max-width: 1120px;
        }
        /* Clean light-grey rounded inputs matching reference */
        .stNumberInput input,
        .stTextInput input {
            background-color: #F0F2F6 !important;
            border: 1px solid #E5E7EB !important;
            border-radius: 8px !important;
            color: #111827 !important;
        }
        /* Clean outlined action buttons matching reference */
        .stButton > button,
        .stFormSubmitButton > button {
            background-color: #FFFFFF !important;
            color: #2563EB !important;
            border: 1px solid #2563EB !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            padding: 0.45rem 1.15rem !important;
        }
        .stButton > button:hover,
        .stFormSubmitButton > button:hover {
            background-color: #EFF6FF !important;
            border-color: #1D4ED8 !important;
            color: #1D4ED8 !important;
        }
        .ss-page-title {
            font-size: 2rem;
            font-weight: 700;
            color: #1E293B;
            margin: 0 0 0.35rem 0;
            letter-spacing: -0.02em;
        }
        .ss-page-subtitle {
            font-size: 0.92rem;
            color: #64748B;
            margin: 0 0 1.25rem 0;
        }
        .ss-badge {
            display: inline-block;
            font-size: 0.74rem;
            font-weight: 600;
            padding: 0.2rem 0.6rem;
            border-radius: 999px;
            background-color: #EFF6FF;
            color: #2563EB;
            border: 1px solid #BFDBFE;
            vertical-align: middle;
        }
        .ss-kpi-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 1rem 1.1rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            height: 100%;
        }
        .ss-kpi-label {
            font-size: 0.78rem;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-bottom: 0.35rem;
        }
        .ss-kpi-value {
            font-size: 1.5rem;
            font-weight: 700;
            color: #111827;
            line-height: 1.2;
        }
        .ss-kpi-caption {
            font-size: 0.78rem;
            color: #0D9488;
            margin-top: 0.3rem;
            font-weight: 500;
        }
        .ss-chart-title {
            font-size: 1rem;
            font-weight: 600;
            color: #111827;
            margin: 0.25rem 0 0.1rem 0;
        }
        .ss-chart-subtitle {
            font-size: 0.82rem;
            color: #64748B;
            margin: 0 0 0.5rem 0;
        }
        .ss-rec-item {
            background-color: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            padding: 0.75rem 1rem;
            margin-bottom: 0.55rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
        }
        .ss-rec-name {
            font-size: 0.92rem;
            font-weight: 500;
            color: #1E293B;
            letter-spacing: 0.01em;
        }
        .ss-rec-score {
            font-size: 0.78rem;
            font-weight: 600;
            color: #0F766E;
            background-color: #F0FDFA;
            border: 1px solid #99F6E4;
            padding: 0.18rem 0.55rem;
            border-radius: 999px;
            white-space: nowrap;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str = "", is_placeholder: bool = False) -> None:
    """Render a clean page heading with optional subtitle and sample badge."""
    safe_title = html.escape(title)
    badge_html = ' <span class="ss-badge">Sample Preview</span>' if is_placeholder else ""
    subtitle_html = (
        f'<p class="ss-page-subtitle">{html.escape(subtitle)}</p>' if subtitle else ""
    )
    st.markdown(
        f'<h1 class="ss-page-title">{safe_title}{badge_html}</h1>{subtitle_html}',
        unsafe_allow_html=True,
    )


def render_kpi_row(items: list[dict]) -> None:
    """Render a responsive row of KPI cards."""
    cols = st.columns(len(items), gap="medium")
    for col, item in zip(cols, items):
        label = html.escape(str(item.get("label", "")))
        value = html.escape(str(item.get("value", "")))
        caption = html.escape(str(item.get("caption", "")))
        caption_html = f'<div class="ss-kpi-caption">{caption}</div>' if caption else ""
        with col:
            st.markdown(
                f'<div class="ss-kpi-card">'
                f'<div class="ss-kpi-label">{label}</div>'
                f'<div class="ss-kpi-value">{value}</div>'
                f'{caption_html}</div>',
                unsafe_allow_html=True,
            )


def render_chart_header(title: str, subtitle: str = "") -> None:
    """Render a consistent title and optional subtitle above a chart."""
    safe_title = html.escape(title)
    subtitle_html = (
        f'<p class="ss-chart-subtitle">{html.escape(subtitle)}</p>' if subtitle else ""
    )
    st.markdown(
        f'<p class="ss-chart-title">{safe_title}</p>{subtitle_html}',
        unsafe_allow_html=True,
    )


def render_prediction_result(result: dict) -> None:
    """Display the customer segment prediction result using native Streamlit components."""
    segment = str(result.get("segment", "Unknown"))
    summary = str(result.get("summary", ""))
    inputs = result.get("inputs", {})
    is_placeholder = bool(result.get("is_placeholder", False))
    style = SEGMENT_STYLES.get(segment, SEGMENT_STYLES["Occasional"])
    placeholder_note = (
        '<span class="ss-badge" style="margin-left:0.5rem;">Placeholder Result</span>'
        if is_placeholder
        else ""
    )

    with st.container(border=True):
        st.markdown(
            f'<div style="display:inline-block; background-color:{style["bg"]}; color:{style["text"]}; '
            f'border:1px solid {style["border"]}; padding:0.2rem 0.65rem; border-radius:6px; '
            f'font-size:0.82rem; font-weight:700;">{html.escape(segment)}</div>{placeholder_note}',
            unsafe_allow_html=True,
        )
        st.markdown(f"**This customer belongs to:** {segment} Shopper")
        if summary:
            st.caption(summary)
        if inputs:
            st.caption(
                f"Recency: {inputs.get('recency', '-')} days  |  "
                f"Frequency: {inputs.get('frequency', '-')} orders  |  "
                f"Monetary: £{inputs.get('monetary', 0):,.2f}"
            )


def render_recommendation_cards(recommendations: list[dict], query_product: str) -> None:
    """Display recommended products as clean, minimal items."""
    safe_query = html.escape(query_product)
    st.markdown(
        f'<p style="margin: 1rem 0 0.65rem 0; font-size: 0.95rem; font-weight: 600; color: #1E293B;">'
        f'Recommended Products <span style="font-weight:400; color:#64748B;">for {safe_query}</span></p>',
        unsafe_allow_html=True,
    )
    for rec in recommendations:
        code = html.escape(str(rec.get("product_code", "")))
        name = html.escape(str(rec.get("product_name", "Unknown Product")))
        score = rec.get("similarity_score")
        code_html = (
            f'<span style="font-size:0.78rem; color:#64748B; margin-left:0.5rem;">[{code}]</span>'
            if code
            else ""
        )
        score_html = (
            f'<span class="ss-rec-score">Similarity: {score:.1%}</span>'
            if isinstance(score, (int, float))
            else ""
        )
        st.markdown(
            f'<div class="ss-rec-item">'
            f'<span class="ss-rec-name">{name.upper()}{code_html}</span>'
            f'{score_html}</div>',
            unsafe_allow_html=True,
        )
