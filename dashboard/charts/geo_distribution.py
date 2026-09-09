"""Chart module: Geographic distribution of sessions and conversion rate."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


try:
    from dashboard.charts.theme import PRIMARY_DARK, ACCENT_AMBER
except ImportError:
    from theme import PRIMARY_DARK, ACCENT_AMBER


def create_geo_chart(df: pd.DataFrame) -> go.Figure:
    """Create a side-by-side horizontal bar chart comparing volume and conversion by country."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Sem dados geográficos")
        return fig

    sorted_df = df.sort_values("total_sessions", ascending=True)

    fig = make_subplots(
        rows=1, 
        cols=2, 
        shared_yaxes=True,
        subplot_titles=["<b>Volume de Sessões</b>", "<b>Taxa de Conversão (%)</b>"],
        horizontal_spacing=0.08
    )

    # Subplot 1: Volume of Sessions
    fig.add_trace(
        go.Bar(
            y=sorted_df["country"],
            x=sorted_df["total_sessions"],
            orientation="h",
            name="Sessões",
            marker_color=PRIMARY_DARK,
            text=sorted_df["total_sessions"].apply(lambda v: f"{v:,}"),
            textposition="auto",
            hovertemplate="País: %{y}<br>Sessões: %{x:,}<extra></extra>"
        ),
        row=1, col=1
    )

    # Subplot 2: Conversion Rate (%)
    fig.add_trace(
        go.Bar(
            y=sorted_df["country"],
            x=sorted_df["conversion_rate"],
            orientation="h",
            name="Taxa de Conversão",
            marker_color=ACCENT_AMBER,
            text=sorted_df["conversion_rate"].apply(lambda v: f"{v:.2f}%"),
            textposition="auto",
            hovertemplate="País: %{y}<br>Conversão: %{x:.2f}%<extra></extra>"
        ),
        row=1, col=2
    )

    fig.update_layout(
        title="<b>Comparativo Geográfico: Tráfego x Eficiência de Conversão</b>",
        template="plotly_white",
        showlegend=False,
        margin=dict(l=40, r=40, t=60, b=40)
    )

    fig.update_xaxes(title_text="Total de Sessões", row=1, col=1, showgrid=True)
    fig.update_xaxes(title_text="Conversão (%)", row=1, col=2, showgrid=True)

    return fig
