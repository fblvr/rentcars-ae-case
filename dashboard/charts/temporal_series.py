"""Chart module: Temporal Series (Dual-Axis Monthly Bookings & Revenue)."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

try:
    from dashboard.charts.theme import get_theme_config, apply_plotly_theme
except ImportError:
    from theme import get_theme_config, apply_plotly_theme


def create_temporal_chart(
    df: pd.DataFrame,
    currency: str = "Todas",
    is_dark: bool = False
) -> go.Figure:
    """Create a dual-axis chart showing monthly booking volume and total revenue."""
    t = get_theme_config(is_dark)

    if df.empty:
        fig = go.Figure()
        return apply_plotly_theme(fig, is_dark, title="Sem dados temporais para o filtro selecionado")

    # Aggregate by month across selected currencies if multiple exist
    agg_df = df.groupby("month", as_index=False).agg({
        "booking_count": "sum",
        "total_revenue": "sum"
    }).sort_values("month")

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Left Y-axis: Booking count (bars)
    fig.add_trace(
        go.Bar(
            x=agg_df["month"],
            y=agg_df["booking_count"],
            name="Reservas Concluídas",
            marker_color=t["accent"],
            opacity=0.85,
            hovertemplate="<b>%{x}</b><br>📦 Reservas: <b>%{y:,}</b><extra></extra>"
        ),
        secondary_y=False
    )

    # Right Y-axis: Revenue (line with markers)
    fig.add_trace(
        go.Scatter(
            x=agg_df["month"],
            y=agg_df["total_revenue"],
            name="Receita Bruta (GMV)",
            mode="lines+markers",
            line=dict(color=t["primary"], width=3),
            marker=dict(size=8, color=t["accent_hover"]),
            hovertemplate="<b>%{x}</b><br>💰 Receita: <b>R$ %{y:,.2f}</b><extra></extra>"
        ),
        secondary_y=True
    )

    fig.update_layout(
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    fig.update_xaxes(title_text="Mês de Competência")
    curr_title = f"Receita Total ({'R$ Consolidado' if currency == 'Todas' or not currency else currency})"
    fig.update_yaxes(title_text=curr_title, secondary_y=True, showgrid=False)

    return apply_plotly_theme(fig, is_dark, title="<b>Evolução Mensal de Reservas e Faturamento</b>")
