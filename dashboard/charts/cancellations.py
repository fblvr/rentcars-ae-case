"""Chart module: Cancellation Reasons (Treemap) and Timing (Histogram)."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

try:
    from dashboard.charts.theme import get_theme_config, apply_plotly_theme
except ImportError:
    from theme import get_theme_config, apply_plotly_theme


def create_cancellation_treemap(df: pd.DataFrame, is_dark: bool = False) -> go.Figure:
    """Create a treemap showing breakdown by actor and reason."""
    t = get_theme_config(is_dark)

    if df.empty:
        fig = go.Figure()
        return apply_plotly_theme(fig, is_dark, title="Sem dados de cancelamento")

    # Group by cancelled_by and reason
    agg = df.groupby(["cancelled_by", "reason"], as_index=False)["cancel_count"].sum()

    treemap_colors = (
        ["#FFCA4F", "#6366F1", "#38BDF8", "#F7A70A"] if is_dark
        else ["#1B1464", "#F7A70A", "#2D2B8C", "#D48E00"]
    )

    fig = px.treemap(
        agg,
        path=["cancelled_by", "reason"],
        values="cancel_count",
        color="cancelled_by",
        color_discrete_sequence=treemap_colors
    )
    fig.update_layout(margin=dict(l=20, r=20, t=50, b=20))
    return apply_plotly_theme(fig, is_dark, title="<b>Motivos de Cancelamento por Iniciador</b>")


def create_cancellation_timing_histogram(df: pd.DataFrame, is_dark: bool = False) -> go.Figure:
    """Create a histogram of days_before_pickup with a callout for late cancellations."""
    t = get_theme_config(is_dark)

    if df.empty:
        fig = go.Figure()
        return apply_plotly_theme(fig, is_dark, title="Sem dados de antecedência de cancelamento")

    # Filter non-null days_before_pickup
    timing_df = df[df["days_before_pickup"].notnull()]

    fig = px.histogram(
        timing_df,
        x="days_before_pickup",
        y="cancel_count",
        nbins=40,
        histfunc="sum",
        color_discrete_sequence=[t["danger"]]
    )
    fig.update_traces(
        hovertemplate="<b>%{x} dias de antecedência</b><br>❌ Volume: <b>%{y:,} cancelamentos</b><extra></extra>"
    )

    # Highlight late cancellations (< 0 days) with subtle danger zone
    vrect_color = "rgba(239, 68, 68, 0.25)" if is_dark else "rgba(220, 38, 38, 0.15)"
    fig.add_vrect(
        x0=-10,
        x1=0,
        fillcolor=vrect_color,
        line_width=1,
        line_dash="dash",
        annotation_text="Cancelamento Tardio (após pickup)",
        annotation_position="top left",
        annotation_font_color=t["danger"]
    )

    fig.update_layout(
        xaxis_title="Dias de Antecedência",
        yaxis_title="Volume de Cancelamentos"
    )

    return apply_plotly_theme(
        fig,
        is_dark,
        title="<b>Distribuição de Antecedência do Cancelamento (Dias antes do Pickup)</b>"
    )
