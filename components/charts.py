"""Reusable Plotly chart builders with a clean white-background theme."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

PRIMARY_BLUE = "#2563EB"
SOFT_TEAL = "#0D9488"
SLATE_GREY = "#64748B"
LIGHT_GREY = "#E2E8F0"
TEXT_DARK = "#111827"

SEGMENT_COLORS = {
    "High-Value": "#2563EB",
    "Regular": "#0D9488",
    "Occasional": "#64748B",
    "At-Risk": "#DC2626",
}
SEGMENT_ORDER = ["High-Value", "Regular", "Occasional", "At-Risk"]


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


def plot_monthly_revenue_trend(monthly_sales: pd.DataFrame) -> go.Figure:
    """Line chart of monthly revenue."""
    fig = go.Figure(
        go.Scatter(
            x=monthly_sales["Month"],
            y=monthly_sales["Revenue"],
            mode="lines+markers",
            line=dict(color=PRIMARY_BLUE, width=2.5),
            marker=dict(size=6, color=PRIMARY_BLUE),
            fill="tozeroy",
            fillcolor="rgba(37, 99, 235, 0.08)",
            hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, height=330, x_title="Month", y_title="Revenue ($)")


def plot_top_products_bar(
    top_products: pd.DataFrame,
    metric: str = "Revenue",
    x_label: str = "Revenue ($)",
    color: str = PRIMARY_BLUE,
) -> go.Figure:
    """Horizontal bar chart for top 10 products by revenue or quantity."""
    df = top_products.sort_values(metric, ascending=True)
    value_fmt = "$%{x:,.0f}" if metric == "Revenue" else "%{x:,.0f} units"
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
) -> go.Figure:
    """Bar chart of transactions or revenue by country."""
    df = country_sales.sort_values(metric, ascending=False)
    value_fmt = "$%{y:,.0f}" if metric == "Revenue" else "%{y:,.0f}"
    fig = go.Figure(
        go.Bar(
            x=df["Country"],
            y=df[metric],
            marker_color=color,
            hovertemplate=f"<b>%{{x}}</b><br>{y_label}: {value_fmt}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, height=330, x_title="Country", y_title=y_label)


def plot_purchase_distribution(rfm_df: pd.DataFrame) -> go.Figure:
    """Histogram of customer purchase frequency."""
    fig = go.Figure(
        go.Histogram(
            x=rfm_df["Frequency"],
            nbinsx=20,
            marker_color=PRIMARY_BLUE,
            opacity=0.88,
            hovertemplate="Orders: %{x}<br>Customers: %{y}<extra></extra>",
        )
    )
    return _apply_clean_layout(
        fig, height=330, x_title="Number of Purchases", y_title="Customer Count"
    )


def plot_segment_donut(rfm_df: pd.DataFrame) -> go.Figure:
    """Donut chart of customer segment distribution."""
    counts = (
        rfm_df["Segment"]
        .value_counts()
        .reindex(SEGMENT_ORDER, fill_value=0)
        .reset_index()
    )
    counts.columns = ["Segment", "Count"]
    colors = [SEGMENT_COLORS[s] for s in counts["Segment"]]

    fig = go.Figure(
        go.Pie(
            labels=counts["Segment"],
            values=counts["Count"],
            hole=0.58,
            marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
            textinfo="percent+label",
            textfont=dict(size=11, color=TEXT_DARK),
            hovertemplate="<b>%{label}</b><br>Customers: %{value:,}<br>Share: %{percent}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, height=340, show_legend=False)


def plot_rfm_comparison(rfm_df: pd.DataFrame) -> go.Figure:
    """Normalized RFM comparison bar chart across customer segments."""
    summary = (
        rfm_df.groupby("Segment")[["Recency", "Frequency", "Monetary"]]
        .mean()
        .reindex(SEGMENT_ORDER)
    )
    norm = summary / summary.max()

    fig = go.Figure()
    metric_colors = {
        "Recency": SLATE_GREY,
        "Frequency": SOFT_TEAL,
        "Monetary": PRIMARY_BLUE,
    }
    for col in ["Recency", "Frequency", "Monetary"]:
        fig.add_trace(
            go.Bar(
                name=col,
                x=norm.index,
                y=norm[col],
                marker_color=metric_colors[col],
                customdata=summary[col],
                hovertemplate=(
                    f"<b>%{{x}}</b><br>{col} (Normalized): %{{y:.2f}}"
                    f"<br>Avg {col}: %{{customdata:,.1f}}<extra></extra>"
                ),
            )
        )
    fig.update_layout(barmode="group")
    return _apply_clean_layout(
        fig,
        height=340,
        x_title="Customer Segment",
        y_title="Normalized Score (0–1)",
        show_legend=True,
    )


def plot_segmentation_scatter(rfm_df: pd.DataFrame) -> go.Figure:
    """Scatter plot of Recency vs Monetary colored by segment."""
    sample_df = rfm_df.sample(n=min(600, len(rfm_df)), random_state=42)
    fig = px.scatter(
        sample_df,
        x="Recency",
        y="Monetary",
        color="Segment",
        size="Frequency",
        size_max=16,
        category_orders={"Segment": SEGMENT_ORDER},
        color_discrete_map=SEGMENT_COLORS,
        hover_data={"CustomerID": True, "Frequency": True, "Recency": True, "Monetary": ":.2f"},
    )
    fig.update_traces(marker=dict(opacity=0.78, line=dict(width=0.5, color="#FFFFFF")))
    return _apply_clean_layout(
        fig,
        height=360,
        x_title="Recency (Days Since Last Purchase)",
        y_title="Monetary Value ($)",
        show_legend=True,
    )


def plot_rfm_metrics_comparison(rfm_df: pd.DataFrame) -> go.Figure:
    """Side-by-side average Recency, Frequency, and Monetary metrics by segment."""
    summary = (
        rfm_df.groupby("Segment")[["Recency", "Frequency", "Monetary"]]
        .mean()
        .reindex(SEGMENT_ORDER)
    )
    fig = make_subplots(
        rows=1,
        cols=3,
        subplot_titles=("Avg Recency (Days)", "Avg Frequency (Orders)", "Avg Monetary ($)"),
        horizontal_spacing=0.1,
    )
    colors = [SEGMENT_COLORS[s] for s in summary.index]

    fig.add_trace(
        go.Bar(
            x=summary.index,
            y=summary["Recency"],
            marker_color=colors,
            hovertemplate="<b>%{x}</b><br>Avg Recency: %{y:.1f} days<extra></extra>",
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=summary.index,
            y=summary["Frequency"],
            marker_color=colors,
            hovertemplate="<b>%{x}</b><br>Avg Frequency: %{y:.1f} orders<extra></extra>",
        ),
        row=1,
        col=2,
    )
    fig.add_trace(
        go.Bar(
            x=summary.index,
            y=summary["Monetary"],
            marker_color=colors,
            hovertemplate="<b>%{x}</b><br>Avg Monetary: $%{y:,.0f}<extra></extra>",
        ),
        row=1,
        col=3,
    )
    _apply_clean_layout(fig, height=340, show_legend=False)
    fig.update_annotations(font=dict(size=12, color=TEXT_DARK))
    return fig


def plot_monthly_sales_trend(monthly_sales: pd.DataFrame) -> go.Figure:
    """Dual-axis chart for monthly revenue and order volume."""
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
            name="Revenue ($)",
            mode="lines+markers",
            line=dict(color=PRIMARY_BLUE, width=2.5),
            marker=dict(size=6, color=PRIMARY_BLUE),
            hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>",
        ),
        secondary_y=False,
    )
    _apply_clean_layout(fig, height=340, x_title="Month", show_legend=True)
    fig.update_yaxes(title_text="Revenue ($)", secondary_y=False)
    fig.update_yaxes(title_text="Orders", showgrid=False, secondary_y=True)
    return fig


def plot_transaction_value_distribution(transaction_values: pd.Series) -> go.Figure:
    """Histogram of transaction values."""
    fig = go.Figure(
        go.Histogram(
            x=transaction_values,
            nbinsx=30,
            marker_color=SOFT_TEAL,
            opacity=0.88,
            hovertemplate="Order Value: $%{x:,.0f}<br>Count: %{y}<extra></extra>",
        )
    )
    return _apply_clean_layout(
        fig, height=330, x_title="Transaction Value ($)", y_title="Number of Orders"
    )


def plot_customer_spending_distribution(rfm_df: pd.DataFrame) -> go.Figure:
    """Histogram of total customer spending."""
    fig = go.Figure(
        go.Histogram(
            x=rfm_df["Monetary"],
            nbinsx=30,
            marker_color=PRIMARY_BLUE,
            opacity=0.85,
            hovertemplate="Total Spend: $%{x:,.0f}<br>Customers: %{y}<extra></extra>",
        )
    )
    return _apply_clean_layout(
        fig, height=330, x_title="Total Customer Spend ($)", y_title="Customer Count"
    )


def plot_elbow_curve(elbow_df: pd.DataFrame, optimal_k: int = 4) -> go.Figure:
    """Line chart for the K-Means elbow curve."""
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
        annotation_text=f"Selected k={optimal_k}",
        annotation_position="top right",
    )
    return _apply_clean_layout(
        fig, height=320, x_title="Number of Clusters (k)", y_title="Inertia (WCSS)"
    )


def plot_silhouette_scores(silhouette_df: pd.DataFrame, optimal_k: int = 4) -> go.Figure:
    """Bar chart comparing silhouette scores across cluster counts."""
    colors = [
        PRIMARY_BLUE if k == optimal_k else "#CBD5E1" for k in silhouette_df["k"]
    ]
    fig = go.Figure(
        go.Bar(
            x=silhouette_df["k"].astype(str),
            y=silhouette_df["SilhouetteScore"],
            marker_color=colors,
            hovertemplate="k = %{x}<br>Silhouette Score: %{y:.2f}<extra></extra>",
        )
    )
    return _apply_clean_layout(
        fig, height=320, x_title="Number of Clusters (k)", y_title="Silhouette Score"
    )


def plot_cluster_profiles_heatmap(cluster_profiles: pd.DataFrame) -> go.Figure:
    """Normalized heatmap of RFM cluster profiles."""
    metrics = ["Recency (Days)", "Frequency (Orders)", "Monetary ($)"]
    raw = cluster_profiles.set_index("Segment")[metrics]
    norm = raw / raw.max()

    text_vals = [
        [
            f"{raw.loc[seg, 'Recency (Days)']:.0f}d",
            f"{raw.loc[seg, 'Frequency (Orders)']:.1f}",
            f"${raw.loc[seg, 'Monetary ($)']:.0f}",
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
    """Heatmap of sample item-to-item cosine similarity scores."""
    fig = go.Figure(
        go.Heatmap(
            z=matrix,
            x=labels,
            y=labels,
            text=np.round(matrix, 2),
            texttemplate="%{text:.2f}",
            colorscale=[[0.0, "#F8FAFC"], [0.5, "#99F6E4"], [1.0, "#0D9488"]],
            zmin=0,
            zmax=1,
            showscale=True,
            hovertemplate="%{y} ↔ %{x}<br>Similarity: %{z:.2f}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, height=320, x_title="", y_title="")
