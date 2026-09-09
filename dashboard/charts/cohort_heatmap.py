"""Chart module: LTV Cohort Performance."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

try:
    from dashboard.charts.theme import get_theme_config, apply_plotly_theme
except ImportError:
    from theme import get_theme_config, apply_plotly_theme


def create_cohort_chart(df: pd.DataFrame, is_dark: bool = False) -> go.Figure:
    """Create a dual-axis cohort analysis chart showing LTV per user and conversion rate."""
    t = get_theme_config(is_dark)

    if df.empty:
        fig = go.Figure()
        return apply_plotly_theme(fig, is_dark, title="Sem dados de coorte")

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Bar: LTV per user
    fig.add_trace(
        go.Bar(
            x=df["cohort_month"],
            y=df["ltv_per_user"],
            name="LTV Médio por Usuário (R$)",
            marker_color=t["primary"],
            opacity=0.9,
            hovertemplate="<b>Coorte %{x}</b><br>💎 LTV Médio: <b>R$ %{y:,.2f}</b><extra></extra>"
        ),
        secondary_y=False
    )

    # Line: Conversion rate (%)
    fig.add_trace(
        go.Scatter(
            x=df["cohort_month"],
            y=df["pct_converted"],
            name="Taxa de Conversão da Coorte (%)",
            mode="lines+markers+text",
            text=[f"{v:.1f}%" for v in df["pct_converted"]],
            textposition="top center",
            textfont=dict(color=t["text"], size=11),
            line=dict(color=t["accent"], width=3),
            marker=dict(size=8, color=t["accent_hover"]),
            hovertemplate="<b>Coorte %{x}</b><br>🎯 Conversão: <b>%{y:.2f}%</b><extra></extra>"
        ),
        secondary_y=True
    )

    fig.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    fig.update_xaxes(title_text="Mês da Primeira Visita (Coorte)")
    fig.update_yaxes(title_text="LTV Médio por Usuário", secondary_y=False)
    fig.update_yaxes(title_text="Conversão em Reserva (%)", secondary_y=True, showgrid=False)

    return apply_plotly_theme(
        fig,
        is_dark,
        title="<b>Maturidade de Coorte: LTV Médio por Usuário x Taxa de Conversão</b>"
    )
