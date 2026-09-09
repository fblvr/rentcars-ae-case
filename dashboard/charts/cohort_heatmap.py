"""Chart module: LTV Cohort Performance."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


try:
    from dashboard.charts.theme import PRIMARY_DARK, ACCENT_AMBER, ACCENT_AMBER_DARK
except ImportError:
    from theme import PRIMARY_DARK, ACCENT_AMBER, ACCENT_AMBER_DARK


def create_cohort_chart(df: pd.DataFrame) -> go.Figure:
    """Create a dual-axis cohort analysis chart showing LTV per user and conversion rate."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Sem dados de coorte")
        return fig

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Bar: LTV per user
    fig.add_trace(
        go.Bar(
            x=df["cohort_month"],
            y=df["ltv_per_user"],
            name="LTV Médio por Usuário (R$)",
            marker_color=PRIMARY_DARK,
            hovertemplate="Coorte: %{x}<br>LTV Médio: R$ %{y:,.2f}<extra></extra>"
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
            line=dict(color=ACCENT_AMBER, width=3),
            marker=dict(size=9, color=ACCENT_AMBER_DARK),
            hovertemplate="Coorte: %{x}<br>Conversão: %{y:.2f}%<extra></extra>"
        ),
        secondary_y=True
    )

    fig.update_layout(
        title="<b>Maturidade de Coorte: LTV Médio por Usuário x Taxa de Conversão</b>",
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=40, r=40, t=60, b=40)
    )

    fig.update_xaxes(title_text="Mês da Primeira Visita (Coorte)")
    fig.update_yaxes(title_text="LTV Médio por Usuário", secondary_y=False, showgrid=True)
    fig.update_yaxes(title_text="Conversão em Reserva (%)", secondary_y=True, showgrid=False)

    return fig
