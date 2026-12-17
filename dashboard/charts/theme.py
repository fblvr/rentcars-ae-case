"""Rentcars Brand Theme — Design tokens, Theme Factory and Plotly layout engine.

Governed by UI/UX Pro Max, Impeccable Design System, and Rentcars Brand Guidelines.
"""

from typing import Dict, Any, Optional
import plotly.graph_objects as go

# ==============================================================================
# 1. CORE BRAND DESIGN TOKENS (Static defaults for backward compatibility)
# ==============================================================================

# Primary Brand (Deep Royal Blue)
PRIMARY_DARK = "#1B1464"
PRIMARY_100 = "#2D2B8C"
PRIMARY_LIGHT = "#4A48A8"

# Accent Brand (Amber / Golden Orange — logo "cars", CTAs, highlights)
ACCENT_AMBER = "#F7A70A"
ACCENT_AMBER_LIGHT = "#FFCA4F"
ACCENT_AMBER_DARK = "#D48E00"

# Neutrals (Light Mode Defaults)
NEUTRAL_WHITE = "#FFFFFF"
NEUTRAL_BG = "#F5F7FA"
NEUTRAL_BORDER = "#E2E8F0"
NEUTRAL_TEXT = "#1E293B"
NEUTRAL_MUTED = "#64748B"

# Semantic Status
SUCCESS = "#28A745"
DANGER = "#DC3545"
WARNING = "#F59E0B"
INFO = "#0284C7"

# Standard categorical palette
RENTCARS_COLORS = [
    PRIMARY_DARK,
    ACCENT_AMBER,
    PRIMARY_100,
    ACCENT_AMBER_LIGHT,
    PRIMARY_LIGHT,
    NEUTRAL_MUTED,
    INFO,
    DANGER,
]


# ==============================================================================
# 2. THEME FACTORY (Dynamic Light & Dark Modes)
# ==============================================================================

LIGHT_TOKENS = {
    "bg_main": "#F5F7FA",
    "surface": "#FFFFFF",
    "surface_secondary": "#F8FAFC",
    "border": "#E2E8F0",
    "text": "#0F172A",
    "text_muted": "#475569",
    "axis_tick": "#1E293B",
    "axis_title": "#0F172A",
    "primary": "#1B1464",
    "primary_subtle": "#EEF2FF",
    "accent": "#F7A70A",
    "accent_hover": "#D48E00",
    "accent_glow": "rgba(247, 167, 10, 0.15)",
    "danger": "#DC2626",
    "success": "#16A34A",
    "plotly_template": "plotly_white",
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "gridcolor": "#E2E8F0",
    "zerolinecolor": "#CBD5E1",
    "linecolor": "#CBD5E1",
    "categorical": ["#1B1464", "#F7A70A", "#2D2B8C", "#D48E00", "#4A48A8", "#475569"]
}

DARK_TOKENS = {
    "bg_main": "#0E1117",
    "surface": "#1A1C23",
    "surface_secondary": "#22252E",
    "border": "#2D3748",
    "text": "#F8FAFC",
    "text_muted": "#CBD5E1",
    "axis_tick": "#F1F5F9",
    "axis_title": "#F8FAFC",
    "primary": "#4A48A8",
    "primary_subtle": "#1E1E38",
    "accent": "#FFCA4F",          # High-contrast bright amber for dark surfaces
    "accent_hover": "#F7A70A",
    "accent_glow": "rgba(255, 202, 79, 0.20)",
    "danger": "#EF4444",
    "success": "#22C55E",
    "plotly_template": "plotly_dark",
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "gridcolor": "#2D3748",
    "zerolinecolor": "#4A5568",
    "linecolor": "#4A5568",
    "categorical": ["#FFCA4F", "#6366F1", "#38BDF8", "#F7A70A", "#A5B4FC", "#CBD5E1"]
}


def get_theme_config(is_dark: bool = False) -> Dict[str, Any]:
    """Return comprehensive theme tokens and Plotly configuration dictionary."""
    tokens = DARK_TOKENS if is_dark else LIGHT_TOKENS
    config = dict(tokens)
    config["is_dark"] = is_dark
    config["css"] = get_css(is_dark)
    return config


# ==============================================================================
# 3. CSS GENERATOR (High Precision Contrast, Typography & Widgets)
# ==============================================================================

def get_css(is_dark: bool = False) -> str:
    """Generate dynamic CSS to inject into Streamlit layout."""
    t = DARK_TOKENS if is_dark else LIGHT_TOKENS
    
    if is_dark:
        sidebar_bg = "#12151D"
        sidebar_text = "#F8FAFC"
        sidebar_muted = "#94A3B8"
        input_bg = "#1A1C23"
        input_border = "#2D3748"
        input_text = "#F8FAFC"
    else:
        sidebar_bg = "#FFFFFF"
        sidebar_text = "#0F172A"
        sidebar_muted = "#475569"
        input_bg = "#FFFFFF"
        input_border = "#CBD5E1"
        input_text = "#0F172A"

    return f"""
<style>
    /* 1. Global Reset & Body Background */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header[data-testid="stHeader"] {{
        background-color: transparent !important;
    }}

    /* Full App Canvas Background */
    .stApp, 
    [data-testid="stAppViewContainer"], 
    [data-testid="stAppViewBlockContainer"],
    .main,
    .block-container {{
        background-color: {t['bg_main']} !important;
        color: {t['text']} !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    }}

    /* Global Headings & Markdown text */
    h1, h2, h3, h4, h5, h6, p, span, label {{
        color: {t['text']} !important;
    }}
    .stCaption {{
        color: {t['text_muted']} !important;
    }}

    /* 2. Metric KPI Cards (UI/UX Pro Max Hover & Elevation) */
    div[data-testid="stMetric"] {{
        background-color: {t['surface']} !important;
        border: 1px solid {t['border']} !important;
        border-radius: 14px !important;
        padding: 18px 22px !important;
        box-shadow: {'0 4px 6px -1px rgba(0,0,0,0.04), 0 2px 4px -2px rgba(0,0,0,0.03)' if not is_dark else '0 4px 14px rgba(0,0,0,0.35)'} !important;
        transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.25s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.25s ease !important;
        position: relative !important;
        overflow: hidden !important;
    }}
    div[data-testid="stMetric"]::before {{
        content: "" !important;
        position: absolute !important;
        top: 0 !important;
        left: 0 !important;
        width: 4px !important;
        height: 100% !important;
        background: linear-gradient(180deg, #F7A70A 0%, #D48E00 100%) !important;
        opacity: 0.85 !important;
        transition: width 0.25s ease, opacity 0.25s ease !important;
    }}
    div[data-testid="stMetric"]:hover {{
        transform: translateY(-4px) scale(1.01) !important;
        border-color: {'#F7A70A' if not is_dark else '#FFCA4F'} !important;
        box-shadow: {'0 12px 24px -4px rgba(247, 167, 10, 0.18), 0 4px 8px -2px rgba(0,0,0,0.06)' if not is_dark else '0 12px 28px -4px rgba(255, 202, 79, 0.25), 0 4px 12px rgba(0,0,0,0.5)'} !important;
    }}
    div[data-testid="stMetric"]:hover::before {{
        width: 6px !important;
        opacity: 1 !important;
    }}
    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] label p {{
        color: {t['text_muted']} !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.03em !important;
        text-transform: uppercase !important;
    }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
        color: {t['accent'] if is_dark else t['primary']} !important;
        font-size: 1.65rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
    }}

    /* 3. Sidebar Container & Text High-Contrast */
    section[data-testid="stSidebar"], 
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"],
    section[data-testid="stSidebar"] > div:first-child {{
        background-color: {sidebar_bg} !important;
        border-right: 1px solid {t['border']} !important;
    }}
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] ul,
    section[data-testid="stSidebar"] ol,
    section[data-testid="stSidebar"] li,
    section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
    section[data-testid="stSidebar"] .stMarkdown * {{
        color: {sidebar_text} !important;
    }}
    /* Explicitly prevent sidebar text from overriding multiselect tag text */
    section[data-testid="stSidebar"] span:not([data-baseweb="tag"]):not([data-baseweb="tag"] *) {{
        color: {sidebar_text} !important;
    }}
    section[data-testid="stSidebar"] li {{
        color: {sidebar_text} !important;
        font-size: 0.88rem !important;
        line-height: 1.5 !important;
    }}
    section[data-testid="stSidebar"] strong {{
        color: {sidebar_text} !important;
        font-weight: 700 !important;
    }}

    /* 4. Theme Switcher Toggle (Clean Text + Icon, No Box) */
    div[data-testid="stCheckbox"] label,
    div[data-testid="stCheckbox"] label p,
    div[data-testid="stCheckbox"] label span,
    div[data-testid="stWidgetLabel"],
    div[data-testid="stWidgetLabel"] p,
    div[data-testid="stWidgetLabel"] span {{
        color: {sidebar_text} !important;
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
        padding: 0 !important;
        margin: 0 !important;
    }}
    
    /* Toggle Track Pill */
    div[data-testid="stCheckbox"] [data-baseweb="checkbox"] > div:first-child {{
        background-color: {'#64748B' if not is_dark else '#475569'} !important;
        border: 2px solid {'#334155' if not is_dark else '#64748B'} !important;
        transition: background-color 0.2s ease, border-color 0.2s ease !important;
    }}
    
    /* Toggle Thumb Circle */
    div[data-testid="stCheckbox"] [data-baseweb="checkbox"] > div:first-child > div {{
        background-color: #FFFFFF !important;
        box-shadow: 0 1px 4px rgba(0,0,0,0.35) !important;
    }}

    /* 5. Inputs, Selectbox, Multiselect & Date Input */
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"],
    div[data-baseweb="input"] > div,
    div[data-baseweb="input"] input,
    div[data-baseweb="base-input"],
    div[data-baseweb="base-input"] input {{
        background-color: {input_bg} !important;
        color: {input_text} !important;
        border-color: {input_border} !important;
        border-radius: 8px !important;
    }}
    div[data-baseweb="select"] svg {{
        fill: {input_text} !important;
    }}
    div[data-baseweb="select"] span {{
        color: {input_text} !important;
    }}
    
    /* Multiselect Applied Filter Tags (Pure White Text in BOTH Light & Dark Modes) */
    section[data-testid="stSidebar"] span[data-baseweb="tag"],
    section[data-testid="stSidebar"] div[data-baseweb="tag"],
    section[data-testid="stSidebar"] [data-baseweb="tag"],
    span[data-baseweb="tag"],
    div[data-baseweb="tag"],
    [data-baseweb="tag"] {{
        background-color: #E85D04 !important;
        border: 1px solid #C2410C !important;
        border-radius: 6px !important;
        color: #FFFFFF !important;
    }}
    section[data-testid="stSidebar"] [data-baseweb="tag"] *,
    section[data-testid="stSidebar"] span[data-baseweb="tag"] *,
    section[data-testid="stSidebar"] div[data-baseweb="tag"] *,
    span[data-baseweb="tag"] *,
    div[data-baseweb="tag"] *,
    [data-baseweb="tag"] * {{
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
        font-weight: 600 !important;
    }}
    section[data-testid="stSidebar"] [data-baseweb="tag"]:hover,
    span[data-baseweb="tag"]:hover,
    div[data-baseweb="tag"]:hover {{
        background-color: #D45200 !important;
    }}
    [data-baseweb="tag"] svg:hover {{
        fill: #FEE2E2 !important;
    }}

    /* Dropdown Popover Menu & Calendar */
    ul[data-baseweb="menu"],
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    div[data-baseweb="calendar"],
    div[data-baseweb="calendar"] * {{
        background-color: {input_bg} !important;
        border-color: {t['border']} !important;
        color: {input_text} !important;
    }}
    ul[data-baseweb="menu"] li,
    ul[data-baseweb="menu"] li span {{
        color: {input_text} !important;
    }}

    /* 6. Section Separators */
    hr {{
        margin: 1.5rem 0 !important;
        border: none !important;
        border-top: 1px solid {t['border']} !important;
    }}

    /* 7. Plotly Chart Containers (UI/UX Pro Max Card Elevation) */
    div[data-testid="stPlotlyChart"] {{
        background-color: {t['surface']} !important;
        border: 1px solid {t['border']} !important;
        border-radius: 14px !important;
        padding: 10px !important;
        box-shadow: {'0 4px 6px -1px rgba(0,0,0,0.03), 0 2px 4px -2px rgba(0,0,0,0.02)' if not is_dark else '0 4px 16px rgba(0,0,0,0.3)'} !important;
        transition: border-color 0.25s ease, box-shadow 0.25s ease !important;
    }}
    div[data-testid="stPlotlyChart"]:hover {{
        border-color: {'#CBD5E1' if not is_dark else '#4A5568'} !important;
        box-shadow: {'0 10px 20px -3px rgba(0,0,0,0.06), 0 4px 6px -2px rgba(0,0,0,0.03)' if not is_dark else '0 10px 24px -3px rgba(0,0,0,0.45)'} !important;
    }}

    /* 8. Custom Minimal Scrollbar */
    ::-webkit-scrollbar {{
        width: 6px;
        height: 6px;
    }}
    ::-webkit-scrollbar-track {{
        background: transparent;
    }}
    ::-webkit-scrollbar-thumb {{
        background: {t['border']};
        border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: {t['text_muted']};
    }}
</style>
"""

# Default static CSS instance for backward compatibility
CUSTOM_CSS = get_css(is_dark=False)


# ==============================================================================
# 4. PLOTLY LAYOUT HELPER
# ==============================================================================

def apply_plotly_theme(
    fig: go.Figure,
    is_dark: bool = False,
    title: Optional[str] = None
) -> go.Figure:
    """Apply consistent Rentcars theme and accessibility rules to any Plotly figure."""
    t = DARK_TOKENS if is_dark else LIGHT_TOKENS
    axis_title_color = t["axis_title"]
    axis_tick_color = t["axis_tick"]
    font_family = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
    
    layout_update = dict(
        template=t["plotly_template"],
        paper_bgcolor=t["paper_bgcolor"],
        plot_bgcolor=t["plot_bgcolor"],
        font=dict(
            family=font_family,
            color=t["text"],
            size=12
        ),
        hoverlabel=dict(
            bgcolor="#0F172A" if not is_dark else "#1A1D27",
            bordercolor="#F7A70A" if not is_dark else "#FFCA4F",
            font=dict(
                family=font_family,
                color="#FFFFFF",
                size=12
            ),
            align="left",
            namelength=-1
        ),
        margin=dict(l=45, r=35, t=55, b=45)
    )
    if title:
        layout_update["title"] = dict(
            text=title,
            font=dict(size=15, color=t["text"], weight=600),
            x=0.02,
            xanchor="left"
        )
        
    fig.update_layout(**layout_update)

    # Ensure legend high contrast
    if hasattr(fig.layout, "legend") and fig.layout.legend:
        fig.layout.legend.font = dict(color=axis_title_color, size=12, family=font_family)
        if hasattr(fig.layout.legend, "title") and fig.layout.legend.title:
            fig.layout.legend.title.font = dict(color=axis_title_color, size=12, family=font_family)
    else:
        fig.update_layout(
            legend=dict(
                font=dict(color=axis_title_color, size=12, family=font_family),
                title=dict(font=dict(color=axis_title_color, size=12, family=font_family))
            )
        )

    # Apply high-contrast axis tick & title styling across all subplots & secondary axes
    fig.update_xaxes(
        gridcolor=t["gridcolor"],
        zerolinecolor=t["zerolinecolor"],
        showline=True,
        linecolor=t["linecolor"],
        tickfont=dict(color=axis_tick_color, size=11, family=font_family),
        title_font=dict(color=axis_title_color, size=12, family=font_family)
    )
    fig.update_yaxes(
        gridcolor=t["gridcolor"],
        zerolinecolor=t["zerolinecolor"],
        showline=True,
        linecolor=t["linecolor"],
        tickfont=dict(color=axis_tick_color, size=11, family=font_family),
        title_font=dict(color=axis_title_color, size=12, family=font_family)
    )

    # Subplot titles and general annotations high-contrast styling
    if hasattr(fig.layout, "annotations") and fig.layout.annotations:
        for a in fig.layout.annotations:
            # Preserve semantic danger annotations (e.g. late cancellations, outlier line)
            if a.font and a.font.color in [DARK_TOKENS["danger"], LIGHT_TOKENS["danger"]]:
                continue
            a.font = dict(
                family=font_family,
                color=axis_title_color,
                size=a.font.size if (a.font and a.font.size) else 13
            )

    return fig
