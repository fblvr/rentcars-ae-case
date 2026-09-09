"""Chart module: Cancellation Reasons (Treemap) and Timing (Histogram)."""

import colorsys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

try:
    from dashboard.charts.theme import get_theme_config, apply_plotly_theme
except ImportError:
    from theme import get_theme_config, apply_plotly_theme


def _hex_to_hsv(hex_str: str):
    hex_str = hex_str.lstrip("#")
    r, g, b = (int(hex_str[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    return colorsys.rgb_to_hsv(r, g, b)


def _hsv_to_hex(h: float, s: float, v: float) -> str:
    r, g, b = colorsys.hsv_to_rgb(h, max(0.0, min(1.0, s)), max(0.0, min(1.0, v)))
    return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}".upper()


def _get_child_shade(base_hex: str, rank: int, total: int, is_dark: bool = False) -> str:
    """Generate subtle gradient shade from deeper/vibrant (high volume) to softer tone."""
    if total <= 1:
        return base_hex
    h, s, v = _hex_to_hsv(base_hex)
    factor = rank / (total - 1)  # 0.0 for highest volume, 1.0 for lowest
    if is_dark:
        # In dark mode: top volume is most saturated & bright; lower volume transitions softly
        new_s = s * (1.0 - 0.40 * factor)
        new_v = max(0.40, v * (1.0 - 0.35 * factor))
    else:
        # In light mode: top volume is deep; lower volume transitions to lighter tone
        new_s = s * (1.0 - 0.50 * factor)
        new_v = min(1.0, v + (1.0 - v) * (0.60 * factor))
    return _hsv_to_hex(h, new_s, new_v)


def create_cancellation_treemap(df: pd.DataFrame, is_dark: bool = False) -> go.Figure:
    """Create a treemap showing breakdown by actor and reason with gradient shading and borders."""
    t = get_theme_config(is_dark)

    if df.empty:
        fig = go.Figure()
        return apply_plotly_theme(fig, is_dark, title="Sem dados de cancelamento")

    # Group by cancelled_by and reason
    agg = df.groupby(["cancelled_by", "reason"], as_index=False)["cancel_count"].sum()

    base_palettes = {
        True: {
            "customer": "#6366F1",      # Indigo
            "system": "#38BDF8",        # Sky Blue
            "partner": "#F7A70A",       # Amber
            "admin": "#EC4899",         # Pink/Rose
            "desconhecido": "#94A3B8"   # Slate
        },
        False: {
            "customer": "#1B1464",      # Royal Navy Blue
            "system": "#0284C7",        # Sky Blue
            "partner": "#D97706",       # Amber Orange
            "admin": "#7C3AED",         # Purple
            "desconhecido": "#64748B"   # Slate
        }
    }
    palette = base_palettes[is_dark]
    fallback_color = "#64748B"

    fig = px.treemap(
        agg,
        path=["cancelled_by", "reason"],
        values="cancel_count"
    )

    # Compute custom gradient shades per topic branch
    n_nodes = len(fig.data[0].labels)
    new_colors = [""] * n_nodes
    parent_children = {}

    for idx, parent in enumerate(fig.data[0].parents):
        if parent != "":
            parent_children.setdefault(parent, []).append(idx)

    for parent, child_indices in parent_children.items():
        base_color = palette.get(parent, fallback_color)
        child_indices.sort(key=lambda i: fig.data[0].values[i], reverse=True)
        total = len(child_indices)
        for rank, c_idx in enumerate(child_indices):
            new_colors[c_idx] = _get_child_shade(base_color, rank, total, is_dark)

    for idx, parent in enumerate(fig.data[0].parents):
        if parent == "":
            label = fig.data[0].labels[idx]
            new_colors[idx] = palette.get(label, fallback_color)

    fig.data[0].marker.colors = new_colors

    # Add crisp, visible border outline around every variable box
    border_color = "#0E1117" if is_dark else "#FFFFFF"
    fig.data[0].marker.line.width = 2
    fig.data[0].marker.line.color = border_color

    fig.update_layout(margin=dict(l=20, r=20, t=50, b=20))
    return apply_plotly_theme(fig, is_dark, title="<b>Motivos de Cancelamento por Iniciador</b>")


def create_cancellation_timing_histogram(df: pd.DataFrame, is_dark: bool = False) -> go.Figure:
    """Create a histogram of days_before_pickup with bar spacing, outlines, and late cancellation alert."""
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

    # Add distinct outline to each histogram bar
    bar_outline_color = "#1A1C23" if is_dark else "#FFFFFF"
    fig.update_traces(
        marker_line_width=1.2,
        marker_line_color=bar_outline_color,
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

    # Add bar spacing (bargap) for enhanced readability
    fig.update_layout(
        bargap=0.15,
        xaxis_title="Dias de Antecedência",
        yaxis_title="Volume de Cancelamentos"
    )

    return apply_plotly_theme(
        fig,
        is_dark,
        title="<b>Distribuição de Antecedência do Cancelamento (Dias antes do Pickup)</b>"
    )
