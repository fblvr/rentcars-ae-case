"""Chart module: Cancellation Reasons (Treemap) and Timing (Histogram)."""

from typing import Tuple
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


try:
    from dashboard.charts.theme import (
        PRIMARY_DARK, PRIMARY_100, ACCENT_AMBER, ACCENT_AMBER_LIGHT, DANGER
    )
except ImportError:
    from theme import (
        PRIMARY_DARK, PRIMARY_100, ACCENT_AMBER, ACCENT_AMBER_LIGHT, DANGER
    )


def create_cancellation_treemap(df: pd.DataFrame) -> go.Figure:
    """Create a treemap showing breakdown by actor and reason."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Sem dados de cancelamento")
        return fig

    # Group by cancelled_by and reason
    agg = df.groupby(["cancelled_by", "reason"], as_index=False)["cancel_count"].sum()

    fig = px.treemap(
        agg,
        path=["cancelled_by", "reason"],
        values="cancel_count",
        color="cancelled_by",
        color_discrete_sequence=[PRIMARY_DARK, ACCENT_AMBER, PRIMARY_100, ACCENT_AMBER_LIGHT],
        title="<b>Motivos de Cancelamento por Iniciador</b>"
    )
    fig.update_layout(
        template="plotly_white",
        margin=dict(l=20, r=20, t=60, b=20)
    )
    return fig


def create_cancellation_timing_histogram(df: pd.DataFrame) -> go.Figure:
    """Create a histogram of days_before_pickup with a callout for late cancellations."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Sem dados de antecedência de cancelamento")
        return fig

    # Filter non-null days_before_pickup
    timing_df = df[df["days_before_pickup"].notnull()]

    fig = px.histogram(
        timing_df,
        x="days_before_pickup",
        y="cancel_count",
        nbins=40,
        histfunc="sum",
        title="<b>Distribuição de Antecedência do Cancelamento (Dias antes do Pickup)</b>",
        color_discrete_sequence=[DANGER]
    )

    # Highlight late cancellations (< 0 days)
    fig.add_vrect(
        x0=-10,
        x1=0,
        fillcolor="rgba(220, 53, 69, 0.2)",
        line_width=1,
        line_dash="dash",
        annotation_text="Cancelamento Tardio (após pickup)",
        annotation_position="top left"
    )

    fig.update_layout(
        template="plotly_white",
        xaxis_title="Dias de Antecedência",
        yaxis_title="Volume de Cancelamentos",
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig
