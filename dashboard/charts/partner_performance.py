"""Chart module: Partner Performance & Cancellation Outlier Quadrant."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

try:
    from dashboard.charts.theme import get_theme_config, apply_plotly_theme
except ImportError:
    from theme import get_theme_config, apply_plotly_theme


def create_partner_scatter(df: pd.DataFrame, is_dark: bool = False) -> go.Figure:
    """Create a scatter plot of total bookings vs cancellation rate with 2-sigma threshold."""
    t = get_theme_config(is_dark)

    if df.empty:
        fig = go.Figure()
        return apply_plotly_theme(fig, is_dark, title="Sem dados de parceiros")

    # Calculate threshold (avg + 2*stddev)
    avg_rate = df["avg_cancellation_rate"].iloc[0] if "avg_cancellation_rate" in df.columns else df["cancellation_rate"].mean()
    stddev_rate = df["stddev_rate"].iloc[0] if "stddev_rate" in df.columns else df["cancellation_rate"].std()
    threshold = avg_rate + 2.0 * stddev_rate

    tier_colors = {
        "gold": "#FFCA4F" if is_dark else "#D48E00",
        "silver": "#94A3B8" if is_dark else "#475569",
        "bronze": "#FB923C" if is_dark else "#B45309",
        "unranked": "#475569" if is_dark else "#CBD5E1"
    }

    fig = px.scatter(
        df,
        x="total_bookings",
        y="cancellation_rate",
        size="total_revenue",
        color="tier",
        hover_name="partner_name",
        hover_data={
            "partner_id": True,
            "cancellation_rate": ":.2f%",
            "total_revenue": ":,.2f",
            "z_score": ":.2f",
            "outlier_flag": True,
            "total_bookings": True
        },
        color_discrete_map=tier_colors
    )

    # Add 2-sigma outlier threshold line
    fig.add_hline(
        y=threshold,
        line_dash="dash",
        line_color=t["danger"],
        line_width=1.5,
        annotation_text=f"Limite de Outlier (+2σ: {threshold:.2f}%)",
        annotation_position="top right",
        annotation_font_color=t["danger"]
    )

    fig.update_layout(
        xaxis_title="Volume Total de Reservas",
        yaxis_title="Taxa de Cancelamento (%)",
        legend_title="Tier Comercial"
    )

    return apply_plotly_theme(
        fig,
        is_dark,
        title="<b>Performance das Locadoras: Volume x Taxa de Cancelamento</b>"
    )
