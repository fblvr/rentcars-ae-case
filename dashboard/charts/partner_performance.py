"""Chart module: Partner Performance & Cancellation Outlier Quadrant."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


try:
    from dashboard.charts.theme import (
        PRIMARY_100, ACCENT_AMBER, ACCENT_AMBER_DARK, NEUTRAL_MUTED, DANGER
    )
except ImportError:
    from theme import (
        PRIMARY_100, ACCENT_AMBER, ACCENT_AMBER_DARK, NEUTRAL_MUTED, DANGER
    )


def create_partner_scatter(df: pd.DataFrame) -> go.Figure:
    """Create a scatter plot of total bookings vs cancellation rate with 2-sigma threshold."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Sem dados de parceiros")
        return fig

    # Calculate threshold (avg + 2*stddev)
    avg_rate = df["avg_cancellation_rate"].iloc[0] if "avg_cancellation_rate" in df.columns else df["cancellation_rate"].mean()
    stddev_rate = df["stddev_rate"].iloc[0] if "stddev_rate" in df.columns else df["cancellation_rate"].std()
    threshold = avg_rate + 2.0 * stddev_rate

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
        color_discrete_map={
            "gold": ACCENT_AMBER,
            "silver": PRIMARY_100,
            "bronze": ACCENT_AMBER_DARK,
            "unranked": NEUTRAL_MUTED
        },
        title="<b>Performance das Locadoras: Volume x Taxa de Cancelamento</b>"
    )

    # Add 2-sigma outlier threshold line
    fig.add_hline(
        y=threshold,
        line_dash="dash",
        line_color=DANGER,
        annotation_text=f"Limite de Outlier (+2σ: {threshold:.2f}%)",
        annotation_position="top right"
    )

    fig.update_layout(
        template="plotly_white",
        xaxis_title="Volume Total de Reservas",
        yaxis_title="Taxa de Cancelamento (%)",
        legend_title="Tier Comercial",
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig
