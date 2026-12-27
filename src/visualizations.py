"""Interactive Plotly visualization helpers with consistent banking analytics styling."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

STATUS_COLORS = {
    "Approved": "#16a34a",
    "Refused": "#dc2626",
    "Canceled": "#f59e0b",
    "Unused offer": "#64748b",
}

BANKING_PALETTE = [
    "#1e3a8a",
    "#0f766e",
    "#2563eb",
    "#d97706",
    "#dc2626",
    "#475569",
    "#0891b2",
    "#7c3aed",
]


def _apply_layout(fig: go.Figure, title: str, height: int = 400) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color="#0f172a")),
        template="plotly_white",
        height=height,
        margin=dict(l=24, r=24, t=48, b=36),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1e293b"),
    )
    return fig


def plot_status_distribution(df: pd.DataFrame) -> go.Figure:
    """Donut chart of application contract statuses."""
    counts = df["NAME_CONTRACT_STATUS"].value_counts().reset_index()
    counts.columns = ["Status", "Count"]
    fig = px.pie(
        counts,
        names="Status",
        values="Count",
        hole=0.48,
        color="Status",
        color_discrete_map=STATUS_COLORS,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return _apply_layout(fig, "Application Status Distribution", height=380)


def plot_status_by_category(
    df: pd.DataFrame, category_col: str, title: str, top_n: int = 10
) -> go.Figure:
    """Stacked horizontal bar chart showing status breakdown by category."""
    top_cats = df[category_col].value_counts().head(top_n).index
    sub = df[df[category_col].isin(top_cats)]
    grouped = (
        sub.groupby([category_col, "NAME_CONTRACT_STATUS"])
        .size()
        .reset_index(name="Applications")
    )
    fig = px.bar(
        grouped,
        y=category_col,
        x="Applications",
        color="NAME_CONTRACT_STATUS",
        orientation="h",
        color_discrete_map=STATUS_COLORS,
        category_orders={category_col: list(top_cats)},
    )
    fig.update_yaxes(autorange="reversed")
    return _apply_layout(fig, title, height=400)


def plot_numeric_histogram(
    df: pd.DataFrame,
    column: str,
    title: str,
    color: str = "#1e3a8a",
    upper_quantile: float = 0.99,
    nbins: int = 45,
) -> go.Figure:
    """Histogram of a numerical column trimmed at upper quantile to show core distribution cleanly."""
    s = pd.to_numeric(df[column], errors="coerce").dropna()
    s = s[s >= 0]
    if s.empty:
        return _apply_layout(go.Figure(), f"{title} (No Data)")
    cap = float(s.quantile(upper_quantile))
    clipped = s[s <= cap] if cap > 0 else s
    fig = px.histogram(
        x=clipped,
        nbins=nbins,
        labels={"x": column, "y": "Applications"},
        color_discrete_sequence=[color],
    )
    fig.update_traces(marker_line_color="white", marker_line_width=0.5)
    return _apply_layout(fig, f"{title} (<= {int(upper_quantile * 100)}th pct)", height=360)


def plot_box_by_status(
    df: pd.DataFrame, value_col: str, title: str, upper_quantile: float = 0.98
) -> go.Figure:
    """Box plot comparing a numerical feature across contract statuses."""
    sub = df[["NAME_CONTRACT_STATUS", value_col]].dropna()
    if sub.empty:
        return _apply_layout(go.Figure(), f"{title} (No Data)")
    cap = float(sub[value_col].quantile(upper_quantile))
    sub = sub[sub[value_col] <= cap]
    fig = px.box(
        sub,
        x="NAME_CONTRACT_STATUS",
        y=value_col,
        color="NAME_CONTRACT_STATUS",
        color_discrete_map=STATUS_COLORS,
    )
    fig.update_layout(showlegend=False)
    return _apply_layout(fig, title, height=380)


def plot_correlation_heatmap(corr_df: pd.DataFrame) -> go.Figure:
    """Interactive correlation heatmap."""
    fig = px.imshow(
        corr_df,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
    )
    return _apply_layout(fig, "Correlation Matrix of Financial & Processing Features", height=520)


def plot_segment_risk_bar(
    segment_df: pd.DataFrame,
    segment_col: str,
    metric_col: str = "Refusal_Rate_%",
    title: str = "Refusal Rate (%) by Segment",
    top_n: int = 12,
) -> go.Figure:
    """Bar chart ranking segments by a risk indicator metric."""
    sub = segment_df.head(top_n).copy()
    fig = px.bar(
        sub,
        x=segment_col,
        y=metric_col,
        text=metric_col,
        color=metric_col,
        color_continuous_scale="YlOrRd",
        hover_data=["Applications", "Approval_Rate_%", "Avg_Credit"],
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig.update_layout(coloraxis_showscale=False)
    return _apply_layout(fig, title, height=400)


def plot_sql_result_chart(df: pd.DataFrame, chart_cfg: dict | None) -> go.Figure | None:
    """Build an automatic Plotly chart from a SQL query's chart configuration."""
    if not chart_cfg or df.empty:
        return None
    x_col = chart_cfg.get("x")
    y_col = chart_cfg.get("y")
    if x_col not in df.columns or y_col not in df.columns:
        return None

    fig = px.bar(
        df,
        x=x_col,
        y=y_col,
        text=y_col,
        color=x_col,
        color_discrete_sequence=BANKING_PALETTE,
    )
    fig.update_traces(texttemplate="%{text:,.2f}", textposition="outside")
    fig.update_layout(showlegend=False)
    return _apply_layout(fig, chart_cfg.get("title", "SQL Query Visualization"), height=400)
