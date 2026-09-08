"""Chart module: Conversion Funnel (Sessions -> Searches -> Bookings)."""

import pandas as pd
import plotly.graph_objects as go


def create_funnel_chart(df: pd.DataFrame) -> go.Figure:
    """Create a funnel chart from aggregated funnel data."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Sem dados de funil para o filtro selecionado")
        return fig

    total_sessions = int(df["total_sessions"].sum())
    total_searches = int(df["sessions_with_search"].sum())
    total_bookings = int(df["sessions_with_booking"].sum())

    stages = ["1. Sessões (Não-Bot)", "2. Com Busca Realizada", "3. Com Reserva Confirmada"]
    values = [total_sessions, total_searches, total_bookings]

    fig = go.Figure(
        go.Funnel(
            y=stages,
            x=values,
            textinfo="value+percent initial+percent previous",
            textposition="inside",
            marker=dict(
                color=["#00897B", "#039BE5", "#3949AB"]
            ),
            connector=dict(line=dict(color="#B0BEC5", width=1))
        )
    )

    fig.update_layout(
        title="<b>Funil de Conversão: Sessão ➔ Busca ➔ Reserva</b>",
        template="plotly_white",
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig
