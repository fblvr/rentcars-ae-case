"""Chart module: Temporal Series (Dual-Axis Monthly Bookings & Revenue)."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


try:
    from dashboard.charts.theme import PRIMARY_DARK, ACCENT_AMBER, ACCENT_AMBER_DARK
except ImportError:
    from theme import PRIMARY_DARK, ACCENT_AMBER, ACCENT_AMBER_DARK


def create_temporal_chart(df: pd.DataFrame, currency: str = "Todas") -> go.Figure:
    """Create a dual-axis chart showing monthly booking volume and total revenue."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Sem dados temporais para o filtro selecionado")
        return fig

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
            marker_color=ACCENT_AMBER,
            opacity=0.85,
            hovertemplate="Mês: %{x}<br>Reservas: %{y:,}<extra></extra>"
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
            line=dict(color=PRIMARY_DARK, width=3),
            marker=dict(size=8, color=ACCENT_AMBER_DARK),
            hovertemplate="Mês: %{x}<br>Receita: %{y:,.2f}<extra></extra>"
        ),
        secondary_y=True
    )

    fig.update_layout(
        title="<b>Evolução Mensal de Reservas e Faturamento</b>",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_white",
        margin=dict(l=40, r=40, t=60, b=40)
    )

    fig.update_xaxes(title_text="Mês de Competência", showgrid=True)
    curr_title = f"Receita Total ({'R$ Consolidado' if currency == 'Todas' or not currency else currency})"
    fig.update_yaxes(title_text=curr_title, secondary_y=True, showgrid=False)

    return fig
