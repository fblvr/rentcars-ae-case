"""Rentcars Brand Theme — Design tokens for Plotly charts and Streamlit UI."""

# === Color Palette (Extracted from rentcars.com, Sep 2025) ===

# Primary
PRIMARY_DARK = "#1B1464"
PRIMARY_100 = "#2D2B8C"
PRIMARY_LIGHT = "#4A48A8"

# Accent (Amber — logo "cars", icons, CTAs)
ACCENT_AMBER = "#F7A70A"
ACCENT_AMBER_LIGHT = "#FFCA4F"
ACCENT_AMBER_DARK = "#D48E00"

# Neutrals
NEUTRAL_WHITE = "#FFFFFF"
NEUTRAL_BG = "#F5F7FA"
NEUTRAL_BORDER = "#CED4DA"
NEUTRAL_TEXT = "#333333"
NEUTRAL_MUTED = "#6C757D"

# Semantic / Status
SUCCESS = "#28A745"
DANGER = "#DC3545"
WARNING = "#FFC107"
INFO = "#17A2B8"

# Categorical color sequence for Plotly charts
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

# Streamlit custom CSS (injected via st.markdown)
CUSTOM_CSS = """
<style>
    /* Hide Streamlit hamburger menu and footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Header bar styling */
    header[data-testid="stHeader"] {
        background-color: """ + PRIMARY_DARK + """;
    }

    /* KPI metric cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid """ + NEUTRAL_BORDER + """;
        border-radius: 8px;
        padding: 12px 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }

    div[data-testid="stMetric"] label {
        color: """ + NEUTRAL_MUTED + """;
        font-size: 0.85rem;
    }

    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: """ + PRIMARY_DARK + """;
        font-weight: 600;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: """ + PRIMARY_DARK + """;
    }

    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stMultiSelect label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
    }

    /* Caption/footer styling */
    .stCaption {
        color: """ + NEUTRAL_MUTED + """;
    }
</style>
"""
