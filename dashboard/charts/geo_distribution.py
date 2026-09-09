"""Chart module: Geographic distribution of sessions and conversion rate."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

try:
    from dashboard.charts.theme import get_theme_config, apply_plotly_theme
except ImportError:
    from theme import get_theme_config, apply_plotly_theme


def create_geo_chart(df: pd.DataFrame, is_dark: bool = False) -> go.Figure:
    """Create a side-by-side horizontal bar chart comparing volume and conversion by country."""
    t = get_theme_config(is_dark)

    if df.empty:
        fig = go.Figure()
        return apply_plotly_theme(fig, is_dark, title="Sem dados geográficos")

    sorted_df = df.sort_values("total_sessions", ascending=True)

    fig = make_subplots(
        rows=1, 
        cols=2, 
        shared_yaxes=True,
        subplot_titles=["<b>Volume de Sessões</b>", "<b>Taxa de Conversão (%)</b>"],
        horizontal_spacing=0.08
    )

    # Subplot 1: Volume of Sessions (Dark blue bars -> White text for maximum contrast)
    fig.add_trace(
        go.Bar(
            y=sorted_df["country"],
            x=sorted_df["total_sessions"],
            orientation="h",
            name="Sessões",
            marker_color=t["primary"],
            text=sorted_df["total_sessions"].apply(lambda v: f"{v:,}"),
            textposition="auto",
            textfont=dict(color="#FFFFFF", family="'Inter', sans-serif"),
            hovertemplate="<b>País %{y}</b><br>🌐 Tráfego: <b>%{x:,} sessões</b><extra></extra>"
        ),
        row=1, col=1
    )

    # Subplot 2: Conversion Rate (%) (Amber bars -> Black/dark text for maximum contrast)
    fig.add_trace(
        go.Bar(
            y=sorted_df["country"],
            x=sorted_df["conversion_rate"],
            orientation="h",
            name="Taxa de Conversão",
            marker_color=t["accent"],
            text=sorted_df["conversion_rate"].apply(lambda v: f"{v:.2f}%"),
            textposition="auto",
            textfont=dict(color="#0F172A", family="'Inter', sans-serif"),
            hovertemplate="<b>País %{y}</b><br>🚀 Conversão: <b>%{x:.2f}%</b><extra></extra>"
        ),
        row=1, col=2
    )

    fig.update_layout(showlegend=False)

    fig.update_xaxes(title_text="Total de Sessões", row=1, col=1)
    fig.update_xaxes(title_text="Conversão (%)", row=1, col=2)

    return apply_plotly_theme(
        fig,
        is_dark,
        title="<b>Comparativo Geográfico: Tráfego x Eficiência de Conversão</b>"
    )
