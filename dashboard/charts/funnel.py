"""Chart module: Conversion Funnel (Sessions -> Searches -> Bookings)."""

import pandas as pd
import plotly.graph_objects as go

try:
    from dashboard.charts.theme import get_theme_config, apply_plotly_theme
except ImportError:
    from theme import get_theme_config, apply_plotly_theme


def create_funnel_chart(df: pd.DataFrame, is_dark: bool = False) -> go.Figure:
    """Create a funnel chart from aggregated funnel data with Rentcars brand gradient."""
    t = get_theme_config(is_dark)

    if df.empty:
        fig = go.Figure()
        return apply_plotly_theme(fig, is_dark, title="Sem dados de funil para o filtro selecionado")

    total_sessions = int(df["total_sessions"].sum())
    total_searches = int(df["sessions_with_search"].sum())
    total_bookings = int(df["sessions_with_booking"].sum())

    stages = ["1. Sessões (Não-Bot)", "2. Com Busca Realizada", "3. Com Reserva Confirmada"]
    values = [total_sessions, total_searches, total_bookings]

    # Harmonious brand funnel sequence: Deep/Mid Blue to converted Amber
    stage_colors = (
        ["#4A48A8", "#6366F1", "#FFCA4F"] if is_dark
        else ["#1B1464", "#2D2B8C", "#F7A70A"]
    )

    fig = go.Figure(
        go.Funnel(
            y=stages,
            x=values,
            textinfo="value+percent initial+percent previous",
            textposition="inside",
            marker=dict(
                color=stage_colors
            ),
            connector=dict(line=dict(color=t["border"], width=1.5))
        )
    )

    apply_plotly_theme(fig, is_dark, title="<b>Funil de Conversão: Sessão ➔ Busca ➔ Reserva</b>")
    return fig
