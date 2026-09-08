"""Export dashboard charts as PNG images and compile an executive PDF report."""

import os
import sys
from fpdf import FPDF

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from dashboard.data_loader import (
    get_connection,
    load_kpi_summary,
    load_temporal_data,
    load_funnel_data,
    load_cancellation_data,
    load_partner_performance,
    load_cohort_data,
    load_geo_data,
)
from dashboard.charts.temporal_series import create_temporal_chart
from dashboard.charts.funnel import create_funnel_chart
from dashboard.charts.cancellations import (
    create_cancellation_treemap,
    create_cancellation_timing_histogram,
)
from dashboard.charts.partner_performance import create_partner_scatter
from dashboard.charts.cohort_heatmap import create_cohort_chart
from dashboard.charts.geo_distribution import create_geo_chart


class DashboardPDF(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        # Top banner
        self.set_fill_color(13, 71, 161)
        self.rect(0, 0, 210, 18, "F")
        self.set_xy(12, 4)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(255, 255, 255)
        self.cell(150, 6, "Rentcars - Dashboard Analitico Executivo", ln=False)
        self.set_xy(160, 4)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(179, 229, 252)
        self.cell(40, 6, "Relatorio Consolidado", align="R")

    def footer(self):
        self.set_xy(12, 285)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 144, 156)
        self.cell(100, 5, "Rentcars Analytics Engineering - Desafio 3", ln=False)
        self.cell(86, 5, f"Pagina {self.page_no()}", align="R")


def export_charts_and_pdf():
    screenshots_dir = os.path.join("dashboard", "exports", "screenshots")
    os.makedirs(screenshots_dir, exist_ok=True)
    exports_dir = os.path.join("dashboard", "exports")
    os.makedirs(exports_dir, exist_ok=True)

    print("Carregando dados para exportacao...")
    con = get_connection()
    kpis = load_kpi_summary(con)
    df_temporal = load_temporal_data(con)
    df_funnel = load_funnel_data(con)
    df_cancellations = load_cancellation_data(con)
    df_partners = load_partner_performance(con)
    df_cohort = load_cohort_data(con)
    df_geo = load_geo_data(con)

    print("Gerando e exportando figuras PNG...")
    # 1. Temporal
    fig_temporal = create_temporal_chart(df_temporal)
    temporal_png = os.path.join(screenshots_dir, "01_temporal_gmv.png")
    fig_temporal.write_image(temporal_png, width=1000, height=480, scale=2)

    # 2. Funnel
    fig_funnel = create_funnel_chart(df_funnel)
    funnel_png = os.path.join(screenshots_dir, "02_conversion_funnel.png")
    fig_funnel.write_image(funnel_png, width=1000, height=480, scale=2)

    # 3. Treemap
    fig_treemap = create_cancellation_treemap(df_cancellations)
    treemap_png = os.path.join(screenshots_dir, "03_cancellation_treemap.png")
    fig_treemap.write_image(treemap_png, width=1000, height=480, scale=2)

    # 4. Histogram
    fig_hist = create_cancellation_timing_histogram(df_cancellations)
    hist_png = os.path.join(screenshots_dir, "04_cancellation_histogram.png")
    fig_hist.write_image(hist_png, width=1000, height=480, scale=2)

    # 5. Partner
    fig_partner = create_partner_scatter(df_partners)
    partner_png = os.path.join(screenshots_dir, "05_partner_performance.png")
    fig_partner.write_image(partner_png, width=1000, height=480, scale=2)

    # 6. Cohort
    fig_cohort = create_cohort_chart(df_cohort)
    cohort_png = os.path.join(screenshots_dir, "06_cohort_retention.png")
    fig_cohort.write_image(cohort_png, width=1000, height=480, scale=2)

    # 7. Geo
    fig_geo = create_geo_chart(df_geo)
    geo_png = os.path.join(screenshots_dir, "07_geo_distribution.png")
    fig_geo.write_image(geo_png, width=1000, height=480, scale=2)

    print("Figuras PNG exportadas com sucesso.")

    print("Montando PDF consolidado...")
    pdf = DashboardPDF()

    # --- PAGINA 1: Resumo Executivo e KPIs ---
    pdf.add_page()
    pdf.set_xy(12, 24)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(33, 33, 33)
    pdf.cell(186, 8, "Painel Executivo de Performance - Rentcars", ln=True)

    pdf.set_xy(12, 32)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(84, 110, 122)
    pdf.cell(186, 6, "Periodo Analisado: 01/10/2024 a 31/03/2025 | Fonte: dbt/rentcars.duckdb", ln=True)

    # Cards de KPI
    kpi_cards = [
        ("Total de Reservas", f"{kpis['total_bookings']:,}".replace(",", "."), "Volume transacionado"),
        ("Receita Total (GMV)", f"R$ {kpis['total_gmv']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "GMV nominal consolidado"),
        ("Taxa de Conversao", f"{kpis['conversion_rate']:.2f}%", "Sessoes convertidas"),
        ("Taxa Cancelamento", f"{kpis['cancellation_rate']:.2f}%", "Proporcao desfeita"),
    ]

    for i, (title, val, sub) in enumerate(kpi_cards):
        x = 12 + i * 47
        y = 42
        pdf.set_fill_color(245, 247, 250)
        pdf.set_draw_color(207, 216, 220)
        pdf.rect(x, y, 44, 25, "FD")

        pdf.set_xy(x + 2, y + 2)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(69, 90, 100)
        pdf.cell(40, 4, title, ln=True)

        pdf.set_xy(x + 2, y + 8)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(13, 71, 161)
        pdf.cell(40, 6, val, ln=True)

        pdf.set_xy(x + 2, y + 16)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(120, 144, 156)
        pdf.cell(40, 4, sub, ln=True)

    # Imagem 1: Evolucao Temporal
    pdf.set_xy(12, 72)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(13, 71, 161)
    pdf.cell(186, 6, "1. Sazonalidade e Faturamento Mensal", ln=True)

    pdf.image(temporal_png, x=12, y=80, w=186, h=88)

    # Imagem 2: Funil de Conversao
    pdf.set_xy(12, 175)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(13, 71, 161)
    pdf.cell(186, 6, "2. Funil de Conversao de Usuarios", ln=True)

    pdf.image(funnel_png, x=12, y=183, w=186, h=88)

    # --- PAGINA 2: Risco de Cancelamento e Parceiros ---
    pdf.add_page()
    pdf.set_xy(12, 24)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(33, 33, 33)
    pdf.cell(186, 8, "Qualidade Operacional e Gestao de Riscos", ln=True)

    # Imagem 3: Treemap de Cancelamentos
    pdf.set_xy(12, 34)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(13, 71, 161)
    pdf.cell(186, 6, "3. Analise de Motivos e Iniciadores de Cancelamento", ln=True)
    pdf.image(treemap_png, x=12, y=42, w=186, h=80)

    # Imagem 4: Histograma de Antecedencia
    pdf.set_xy(12, 128)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(13, 71, 161)
    pdf.cell(186, 6, "4. Distribuicao de Antecedencia e Cancelamentos Tardios", ln=True)
    pdf.image(hist_png, x=12, y=136, w=186, h=80)

    # Nota de Auditoria
    pdf.set_xy(12, 222)
    pdf.set_fill_color(255, 235, 238)
    pdf.set_draw_color(239, 154, 154)
    pdf.rect(12, 222, 186, 35, "FD")

    pdf.set_xy(16, 225)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(198, 40, 40)
    pdf.cell(178, 5, "Alerta Operacional: Cancelamentos Tardios (Passivo de Reembolso)", ln=True)

    pdf.set_xy(16, 232)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(55, 71, 79)
    pdf.multi_cell(178, 4, 
        "Foram detectados 87 cancelamentos efetuados apos a data de retirada (days_before_pickup < 0). "
        "Adicionalmente, reservas de ultima hora (< 7 dias de lead time) apresentam a maior taxa de churn (25,56%), "
        "com alta frequencia de cancelamentos provocados por falta de frota no balcao ('parceiro_sem_veiculo')."
    )

    # --- PAGINA 3: Performance de Parceiros, Cohort e Geografia ---
    pdf.add_page()
    pdf.set_xy(12, 24)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(33, 33, 33)
    pdf.cell(186, 8, "Supply, Retencao de Clientes e Geografia", ln=True)

    # Imagem 5: Scatter Parceiros
    pdf.set_xy(12, 34)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(13, 71, 161)
    pdf.cell(186, 6, "5. Quadrante de Risco: Volume vs. Taxa de Cancelamento de Parceiros", ln=True)
    pdf.image(partner_png, x=12, y=42, w=186, h=72)

    # Imagem 6: Cohort LTV
    pdf.set_xy(12, 118)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(13, 71, 161)
    pdf.cell(186, 6, "6. Maturacao e LTV Acumulado por Coorte Mensal", ln=True)
    pdf.image(cohort_png, x=12, y=126, w=186, h=70)

    # Imagem 7: Distribuicao Geografica
    pdf.set_xy(12, 200)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(13, 71, 161)
    pdf.cell(186, 6, "7. Volume de Acessos e Eficiencia de Conversao por Pais", ln=True)
    pdf.image(geo_png, x=12, y=208, w=186, h=65)

    pdf_out = os.path.join(exports_dir, "dashboard_export.pdf")
    pdf.output(pdf_out)
    print(f"Relatorio executivo PDF gerado em: {pdf_out}")


if __name__ == "__main__":
    export_charts_and_pdf()
