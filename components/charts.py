"""Reusable Plotly chart builders with a clean white-background theme."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

PRIMARY_BLUE = "#2563EB"
SOFT_TEAL = "#0D9488"
SLATE_GREY = "#64748B"
LIGHT_GREY = "#E2E8F0"
TEXT_DARK = "#111827"


def _apply_clean_layout(
    fig: go.Figure,
    height: int = 340,
    x_title: str = "",
    y_title: str = "",
    show_legend: bool = False,
) -> go.Figure:
    """Apply consistent minimal styling to all Plotly figures."""
    fig.update_layout(
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", size=12, color=TEXT_DARK),
        margin=dict(l=16, r=16, t=16, b=16),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0)",
            font=dict(size=11, color=TEXT_DARK),
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=LIGHT_GREY,
            font=dict(size=12, color=TEXT_DARK),
        ),
    )
    fig.update_xaxes(
        title_text=x_title,
        showgrid=False,
        linecolor=LIGHT_GREY,
        tickfont=dict(color=SLATE_GREY, size=11),
        title_font=dict(color=TEXT_DARK, size=12),
    )
    fig.update_yaxes(
        title_text=y_title,
        gridcolor="#F1F5F9",
        zerolinecolor=LIGHT_GREY,
        tickfont=dict(color=SLATE_GREY, size=11),
        title_font=dict(color=TEXT_DARK, size=12),
    )
    return fig


def _empty_figure(message: str = "No data available", height: int = 320) -> go.Figure:
    """Return a clean empty placeholder figure when a dataset is empty."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(size=13, color=SLATE_GREY),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _apply_clean_layout(fig, height=height)


def plot_monthly_revenue_trend(monthly_sales: pd.DataFrame) -> go.Figure:
    """Line chart of monthly revenue in GBP."""
    if monthly_sales.empty:
        return _empty_figure("No monthly sales data available.", height=330)

    fig = go.Figure(
        go.Scatter(
            x=monthly_sales["Month"],
            y=monthly_sales["Revenue"],
            mode="lines+markers",
            line=dict(color=PRIMARY_BLUE, width=2.5),
            marker=dict(size=6, color=PRIMARY_BLUE),
            fill="tozeroy",
            fillcolor="rgba(37, 99, 235, 0.08)",
            hovertemplate="<b>%{x}</b><br>Revenue: £%{y:,.0f}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, height=330, x_title="Month", y_title="Revenue (£)")


def plot_monthly_sales_trend(monthly_sales: pd.DataFrame) -> go.Figure:
    """Dual-axis chart for monthly revenue (GBP) and order volume."""
    if monthly_sales.empty:
        return _empty_figure("No monthly sales data available.", height=340)

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=monthly_sales["Month"],
            y=monthly_sales["Orders"],
            name="Orders",
            marker_color="rgba(13, 148, 136, 0.28)",
            hovertemplate="<b>%{x}</b><br>Orders: %{y:,}<extra></extra>",
        ),
        secondary_y=True,
    )
    fig.add_trace(
        go.Scatter(
            x=monthly_sales["Month"],
            y=monthly_sales["Revenue"],
            name="Revenue (£)",
            mode="lines+markers",
            line=dict(color=PRIMARY_BLUE, width=2.5),
            marker=dict(size=6, color=PRIMARY_BLUE),
            hovertemplate="<b>%{x}</b><br>Revenue: £%{y:,.0f}<extra></extra>",
        ),
        secondary_y=False,
    )
    _apply_clean_layout(fig, height=340, x_title="Month", show_legend=True)
    fig.update_yaxes(title_text="Revenue (£)", secondary_y=False)
    fig.update_yaxes(title_text="Orders", showgrid=False, secondary_y=True)
    return fig


def plot_top_products_bar(
    top_products: pd.DataFrame,
    metric: str = "Revenue",
    x_label: str = "Revenue (£)",
    color: str = PRIMARY_BLUE,
    top_n: int = 10,
) -> go.Figure:
    """Horizontal bar chart for top N products by revenue or quantity."""
    if top_products.empty or metric not in top_products.columns:
        return _empty_figure("No product performance data available.", height=340)

    df = top_products.nlargest(top_n, metric).sort_values(metric, ascending=True)
    value_fmt = "£%{x:,.0f}" if metric == "Revenue" else "%{x:,.0f} units"
    fig = go.Figure(
        go.Bar(
            x=df[metric],
            y=df["Product"],
            orientation="h",
            marker_color=color,
            hovertemplate=f"<b>%{{y}}</b><br>{x_label}: {value_fmt}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, height=340, x_title=x_label, y_title="")


def plot_country_bar(
    country_sales: pd.DataFrame,
    metric: str = "Transactions",
    y_label: str = "Transactions",
    color: str = SOFT_TEAL,
    top_n: int = 10,
) -> go.Figure:
    """Bar chart of transactions or revenue by country."""
    if country_sales.empty or metric not in country_sales.columns:
        return _empty_figure("No country data available.", height=330)

    df = country_sales.nlargest(top_n, metric)
    value_fmt = "£%{y:,.0f}" if metric == "Revenue" else "%{y:,.0f}"
    fig = go.Figure(
        go.Bar(
            x=df["Country"],
            y=df[metric],
            marker_color=color,
            hovertemplate=f"<b>%{{x}}</b><br>{y_label}: {value_fmt}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, height=330, x_title="Country", y_title=y_label)


def plot_order_value_distribution(order_distribution: pd.DataFrame) -> go.Figure:
    """Bar chart of aggregated order counts by order value range (GBP)."""
    if order_distribution.empty:
        return _empty_figure("No order value distribution available.", height=330)

    fig = go.Figure(
        go.Bar(
            x=order_distribution["OrderValueRange"],
            y=order_distribution["OrderCount"],
            marker_color=SOFT_TEAL,
            hovertemplate="<b>%{x}</b><br>Orders: %{y:,}<extra></extra>",
        )
    )
    return _apply_clean_layout(
        fig, height=330, x_title="Order Value Range (£)", y_title="Number of Orders"
    )


def plot_elbow_curve(elbow_df: pd.DataFrame, optimal_k: int = 4) -> go.Figure:
    """Line chart for the K-Means elbow curve."""
    if elbow_df.empty:
        return _empty_figure("No elbow evaluation data available.", height=320)

    fig = go.Figure(
        go.Scatter(
            x=elbow_df["k"],
            y=elbow_df["Inertia"],
            mode="lines+markers",
            line=dict(color=PRIMARY_BLUE, width=2.5),
            marker=dict(size=7, color=PRIMARY_BLUE),
            hovertemplate="k = %{x}<br>Inertia: %{y:,.0f}<extra></extra>",
        )
    )
    fig.add_vline(
        x=optimal_k,
        line_dash="dash",
        line_color=SOFT_TEAL,
        annotation_text=f"Deployed k={optimal_k}",
        annotation_position="top right",
    )
    return _apply_clean_layout(
        fig, height=320, x_title="Number of Clusters (k)", y_title="Inertia (WCSS)"
    )


def plot_silhouette_scores(
    silhouette_df: pd.DataFrame,
    optimal_k: int = 4,
    best_k: int | None = None,
) -> go.Figure:
    """Bar chart comparing silhouette scores across cluster counts."""
    if silhouette_df.empty:
        return _empty_figure("No silhouette evaluation data available.", height=320)

    colors = []
    for k_val in silhouette_df["k"]:
        if int(k_val) == optimal_k:
            colors.append(PRIMARY_BLUE)
        elif best_k is not None and int(k_val) == best_k:
            colors.append(SOFT_TEAL)
        else:
            colors.append("#CBD5E1")

    fig = go.Figure(
        go.Bar(
            x=silhouette_df["k"].astype(str),
            y=silhouette_df["SilhouetteScore"],
            marker_color=colors,
            hovertemplate="k = %{x}<br>Silhouette Score: %{y:.4f}<extra></extra>",
        )
    )
    return _apply_clean_layout(
        fig, height=320, x_title="Number of Clusters (k)", y_title="Silhouette Score"
    )


def plot_cluster_profiles_heatmap(cluster_profiles: pd.DataFrame) -> go.Figure:
    """Normalized heatmap of aggregate RFM cluster profiles (GBP)."""
    metrics = ["Recency (Days)", "Frequency (Orders)", "Monetary (£)"]
    if cluster_profiles.empty or not set(metrics + ["Segment"]).issubset(cluster_profiles.columns):
        return _empty_figure("No cluster profile data available.", height=320)

    raw = cluster_profiles.set_index("Segment")[metrics].astype(float)
    col_max = raw.max().replace(0, 1.0)
    norm = (raw / col_max).fillna(0.0)

    text_vals = [
        [
            f"{raw.loc[seg, 'Recency (Days)']:.1f}d",
            f"{raw.loc[seg, 'Frequency (Orders)']:.2f}",
            f"£{raw.loc[seg, 'Monetary (£)']:,.2f}",
        ]
        for seg in raw.index
    ]

    fig = go.Figure(
        go.Heatmap(
            z=norm.values,
            x=metrics,
            y=raw.index.tolist(),
            text=text_vals,
            texttemplate="%{text}",
            colorscale=[[0.0, "#F8FAFC"], [0.5, "#93C5FD"], [1.0, "#2563EB"]],
            showscale=False,
            hovertemplate="<b>%{y}</b><br>%{x}: %{text}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, height=320, x_title="", y_title="")


def plot_product_similarity_heatmap(labels: list[str], matrix: np.ndarray) -> go.Figure:
    """Heatmap of item-to-item cosine similarity scores."""
    if not labels or matrix.size == 0:
        return _empty_figure("No similarity matrix available.", height=320)

    clean_matrix = np.nan_to_num(np.asarray(matrix, dtype=float), nan=0.0)
    fig = go.Figure(
        go.Heatmap(
            z=clean_matrix,
            x=labels,
            y=labels,
            text=np.round(clean_matrix, 2),
            texttemplate="%{text:.2f}",
            colorscale=[[0.0, "#F8FAFC"], [0.5, "#99F6E4"], [1.0, "#0D9488"]],
            zmin=0,
            zmax=1,
            showscale=True,
            hovertemplate="%{y} ↔ %{x}<br>Similarity: %{z:.2f}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, height=320, x_title="", y_title="")
