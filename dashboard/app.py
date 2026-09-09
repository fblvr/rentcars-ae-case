"""Rentcars Executive Analytics Dashboard - Streamlit Application."""

import sys
import os
import datetime

# Ensure repo root is in Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from dashboard.data_loader import (
    get_connection,
    load_kpi_summary,
    load_temporal_data,
    load_funnel_data,
    load_cancellation_data,
    load_partner_performance,
    load_cohort_data,
    load_geo_data
)
from dashboard.charts.temporal_series import create_temporal_chart
from dashboard.charts.funnel import create_funnel_chart
from dashboard.charts.cancellations import (
    create_cancellation_treemap,
    create_cancellation_timing_histogram
)
from dashboard.charts.partner_performance import create_partner_scatter
from dashboard.charts.cohort_heatmap import create_cohort_chart
from dashboard.charts.geo_distribution import create_geo_chart
from dashboard.charts.theme import get_theme_config

st.set_page_config(
    page_title="Rentcars — Analytics Dashboard",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------------------------------------------------------------
# 1. Global Theme Management & CSS Injection
# ------------------------------------------------------------------------------
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Dark"

is_dark = st.session_state.theme_mode == "Dark"
theme_cfg = get_theme_config(is_dark=is_dark)
st.markdown(theme_cfg["css"], unsafe_allow_html=True)


@st.cache_resource
def init_db_connection():
    return get_connection()


con = init_db_connection()

# Header & Context
st.title("🚗 Rentcars — Painel Executivo de Analytics")
st.caption("Visão Consolidada de Aquisição, Faturamento e Parcerias Comerciais | Período: 01/10/2024 a 31/03/2025")

# ------------------------------------------------------------------------------
# 2. Sidebar Filters & Theme Switcher
# ------------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Configurações & Filtros")

    # Dark / Light Mode Switcher (Dynamic label & icon)
    toggle_label = "☀️ Modo Claro" if is_dark else "🌙 Modo Escuro"
    switch_triggered = st.toggle(
        toggle_label,
        value=False,
        key=f"theme_toggle_{st.session_state.theme_mode}"
    )
    if switch_triggered:
        st.session_state.theme_mode = "Light" if is_dark else "Dark"
        st.rerun()

    st.markdown("---")
    st.subheader("🔍 Filtros Globais")
    
    currency_options = ["Todas", "BRL", "USD", "ARS", "CLP", "COP"]
    selected_currency = st.selectbox("Moeda Transacional", currency_options, index=0)
    
    country_options = ["AR", "BR", "CL", "CO", "MX", "PE", "US"]
    selected_countries = st.multiselect("Países de Origem", country_options, default=country_options)
    
    device_options = ["desktop", "mobile", "tablet"]
    selected_devices = st.multiselect("Dispositivo de Acesso", device_options, default=device_options)

    min_date = datetime.date(2024, 10, 1)
    max_date = datetime.date(2025, 3, 31)
    date_selection = st.date_input(
        "Período de Análise",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if isinstance(date_selection, (list, tuple)) and len(date_selection) == 2:
        selected_date_range = date_selection
    else:
        selected_date_range = (min_date, max_date)
    
    st.markdown("---")
    st.markdown("📊 **Arquitetura de Dados:**")
    st.markdown("- **Motor:** DuckDB (In-Process)")
    st.markdown("- **Modelagem:** dbt Star Schema (Core)")
    st.markdown("- **Qualidade:** Expurgo ativo de crawlers")
    st.markdown("- **Câmbio:** Taxas estáticas para consolidação em BRL")

# ------------------------------------------------------------------------------
# 3. Data Retrieval
# ------------------------------------------------------------------------------
kpis = load_kpi_summary(
    con,
    currency=selected_currency,
    countries=selected_countries,
    devices=selected_devices,
    date_range=selected_date_range,
)
df_temporal = load_temporal_data(
    con,
    currency=selected_currency,
    countries=selected_countries,
    devices=selected_devices,
    date_range=selected_date_range,
)
df_funnel = load_funnel_data(
    con,
    currency=selected_currency,
    countries=selected_countries,
    devices=selected_devices,
    date_range=selected_date_range,
)
df_cancel = load_cancellation_data(
    con,
    currency=selected_currency,
    countries=selected_countries,
    devices=selected_devices,
    date_range=selected_date_range,
)
df_partners = load_partner_performance(
    con,
    currency=selected_currency,
    countries=selected_countries,
    devices=selected_devices,
    date_range=selected_date_range,
)
df_cohort = load_cohort_data(
    con,
    currency=selected_currency,
    countries=selected_countries,
    devices=selected_devices,
    date_range=selected_date_range,
)
df_geo = load_geo_data(
    con,
    currency=selected_currency,
    countries=selected_countries,
    devices=selected_devices,
    date_range=selected_date_range,
)

# Empty state guard
if kpis["total_bookings"] == 0 and kpis["total_sessions"] == 0:
    st.warning("⚠️ Não há dados disponíveis para os filtros selecionados. Por favor ajuste os parâmetros.")
    st.stop()

# ------------------------------------------------------------------------------
# 4. Top Executive KPI Metric Cards
# ------------------------------------------------------------------------------
currency_suffix = " (BRL Consolidado)" if selected_currency == "Todas" else f" ({selected_currency})"
curr_symbol = "R$" if selected_currency == "Todas" else selected_currency

kpi_col1, kpi_col2, kpi_col3, kpi_col4, kpi_col5 = st.columns(5)

with kpi_col1:
    st.metric("Total de Reservas", f"{kpis['total_bookings']:,}")
with kpi_col2:
    st.metric(f"Faturamento Bruto (GMV){currency_suffix}", f"{curr_symbol} {kpis['total_gmv']:,.2f}")
with kpi_col3:
    st.metric(f"Ticket Médio{currency_suffix}", f"{curr_symbol} {kpis['avg_ticket']:,.2f}")
with kpi_col4:
    st.metric("Taxa de Conversão Global", f"{kpis['conversion_rate']:.2f}%")
with kpi_col5:
    st.metric("Taxa de Cancelamento", f"{kpis['cancellation_rate']:.2f}%")

st.markdown("---")

# ------------------------------------------------------------------------------
# 5. Visualizations Grid
# ------------------------------------------------------------------------------

# Row 1: Sazonalidade Temporal & Funil de Conversão
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    fig_temporal = create_temporal_chart(df_temporal, currency=selected_currency, is_dark=is_dark)
    st.plotly_chart(fig_temporal, use_container_width=True)

with row1_col2:
    fig_funnel = create_funnel_chart(df_funnel, is_dark=is_dark)
    st.plotly_chart(fig_funnel, use_container_width=True)

st.markdown("---")

# Row 2: Cancelamentos - Motivos (Treemap) & Antecedência (Histograma)
row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    fig_treemap = create_cancellation_treemap(df_cancel, is_dark=is_dark)
    st.plotly_chart(fig_treemap, use_container_width=True)

with row2_col2:
    fig_timing = create_cancellation_timing_histogram(df_cancel, is_dark=is_dark)
    st.plotly_chart(fig_timing, use_container_width=True)

st.markdown("---")

# Row 3: Performance de Parceiros (Z-Score) & Distribuição Geográfica
row3_col1, row3_col2 = st.columns(2)

with row3_col1:
    fig_partner = create_partner_scatter(df_partners, is_dark=is_dark)
    st.plotly_chart(fig_partner, use_container_width=True)

with row3_col2:
    fig_geo = create_geo_chart(df_geo, is_dark=is_dark)
    st.plotly_chart(fig_geo, use_container_width=True)

st.markdown("---")

# Row 4: Ciclo de Vida e Coortes LTV
st.subheader("📈 Análise de Ciclo de Vida e Coortes (LTV)")
fig_cohort = create_cohort_chart(df_cohort, is_dark=is_dark)
st.plotly_chart(fig_cohort, use_container_width=True)

st.markdown("---")
st.caption("Rentcars Analytics Engineering Challenge — Desenvolvido com dbt, DuckDB, Plotly & Streamlit.")
