"""Export dashboard charts as PNG images and compile an executive PDF report."""

import os
import sys
from PIL import Image
from fpdf import FPDF
from fpdf.enums import XPos, YPos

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


# ==============================================================================
# RENTCARS DESIGN SYSTEM TOKENS (Shared with Streamlit Theme Factory)
# ==============================================================================
COLOR_NAVY = (27, 20, 100)          # #1B1464 - Deep Royal Navy (Brand Primary)
COLOR_NAVY_100 = (45, 43, 140)      # #2D2B8C - Primary 100
COLOR_AMBER = (247, 167, 10)        # #F7A70A - Brand Accent Amber (Cars)
COLOR_AMBER_LIGHT = (255, 202, 79)  # #FFCA4F - Accent Highlight
COLOR_TEXT_DARK = (15, 23, 42)      # #0F172A - High Contrast Dark Slate
COLOR_TEXT_MUTED = (71, 85, 105)    # #475569 - Secondary Text
COLOR_TEXT_SUBTLE = (100, 116, 139) # #64748B - Caption Text
COLOR_BORDER = (226, 232, 240)      # #E2E8F0 - Clean Slate Border
COLOR_SURFACE = (255, 255, 255)     # #FFFFFF - Card Surface
COLOR_BG_LIGHT = (248, 250, 252)    # #F8FAFC - Background Tint
COLOR_DANGER = (220, 38, 38)        # #DC2626 - Alert Crimson
COLOR_DANGER_BG = (254, 242, 242)   # #FEF2F2 - Alert Tinted BG
COLOR_DANGER_BORDER = (254, 202, 202) # #FECACA - Alert Border


class DashboardPDF(FPDF):
    """Executive Report PDF generator styled according to Rentcars Brand Design System."""

    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=False)
        self.alias_nb_pages()

    def draw_page_header(self, page_title: str, page_subtitle: str, category_badge: str = "CONSOLIDADO"):
        """Draw Rentcars Deep Navy header with Vibrant Amber accent stripe and brand lockup."""
        # Top banner background (Deep Navy)
        self.set_fill_color(*COLOR_NAVY)
        self.rect(0, 0, 210, 20, "F")

        # Accent stripe immediately below header (Rentcars Amber)
        self.set_fill_color(*COLOR_AMBER)
        self.rect(0, 20, 210, 2.5, "F")

        # Brand Lockup Title
        self.set_xy(12, 4)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(255, 255, 255)
        self.cell(26, 6, "RENTCARS", new_x=XPos.RIGHT, new_y=YPos.TOP)

        self.set_font("Helvetica", "", 10)
        self.set_text_color(*COLOR_AMBER_LIGHT)
        self.cell(4, 6, " | ", new_x=XPos.RIGHT, new_y=YPos.TOP)

        self.set_font("Helvetica", "B", 10)
        self.set_text_color(255, 255, 255)
        self.cell(105, 6, page_title, new_x=XPos.RIGHT, new_y=YPos.TOP)

        # Right Metadata Badge
        self.set_xy(152, 4)
        self.set_fill_color(*COLOR_NAVY_100)
        self.set_draw_color(*COLOR_AMBER)
        self.rect(152, 4.5, 46, 6.5, style="FD", round_corners=True, corner_radius=1.5)
        self.set_xy(152, 4.5)
        self.set_font("Helvetica", "B", 7)
        self.set_text_color(*COLOR_AMBER_LIGHT)
        self.cell(46, 6.5, category_badge, align="C", new_x=XPos.RIGHT, new_y=YPos.TOP)

        # Subtitle below title
        self.set_xy(12, 11)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(203, 213, 225)
        self.cell(140, 5, page_subtitle, new_x=XPos.RIGHT, new_y=YPos.TOP)

    def draw_footer(self):
        """Draw clean modern footer with page numbers and source metadata."""
        self.set_draw_color(*COLOR_BORDER)
        self.set_line_width(0.3)
        self.line(12, 284, 198, 284)

        # Amber dot
        self.set_fill_color(*COLOR_AMBER)
        self.rect(12, 286.5, 2.5, 2.5, "F")

        self.set_xy(16, 285)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*COLOR_TEXT_MUTED)
        self.cell(130, 5, "Rentcars Analytics Engineering - Painel Executivo | dbt Core + DuckDB", new_x=XPos.RIGHT, new_y=YPos.TOP)

        self.set_xy(150, 285)
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(*COLOR_NAVY)
        self.cell(48, 5, f"Página {self.page_no()} de {{nb}}", align="R", new_x=XPos.RIGHT, new_y=YPos.TOP)

    def draw_kpi_card(self, x: float, y: float, w: float, h: float, title: str, val: str, sub: str):
        """Draw metric card matching Streamlit stMetric: white card, rounded corners, amber top strip."""
        self.set_fill_color(*COLOR_SURFACE)
        self.set_draw_color(*COLOR_BORDER)
        self.set_line_width(0.3)
        self.rect(x, y, w, h, style="FD", round_corners=True, corner_radius=2.5)

        # Top Amber accent bar (replicates stMetric::before)
        self.set_fill_color(*COLOR_AMBER)
        self.rect(x, y, w, 2.2, "F", round_corners=True, corner_radius=1.0)

        # Title Label
        self.set_xy(x + 2.5, y + 4.2)
        self.set_font("Helvetica", "B", 6.8)
        self.set_text_color(*COLOR_TEXT_MUTED)
        self.cell(w - 5, 4, title.upper(), new_x=XPos.RIGHT, new_y=YPos.TOP)

        # Big Metric Value
        self.set_xy(x + 2.5, y + 9.5)
        self.set_font("Helvetica", "B", 10.5)
        self.set_text_color(*COLOR_NAVY)
        self.cell(w - 5, 6, val, new_x=XPos.RIGHT, new_y=YPos.TOP)

        # Subtitle caption
        self.set_xy(x + 2.5, y + 17.5)
        self.set_font("Helvetica", "", 6.2)
        self.set_text_color(*COLOR_TEXT_SUBTLE)
        self.cell(w - 5, 3.5, sub, new_x=XPos.RIGHT, new_y=YPos.TOP)

    def draw_section_header(self, x: float, y: float, module_code: str, title: str, subtitle: str = ""):
        """Draw clean module section header with badge pill."""
        self.set_fill_color(*COLOR_NAVY)
        self.set_draw_color(*COLOR_NAVY)
        self.rect(x, y, 22, 5.2, style="FD", round_corners=True, corner_radius=1.5)
        self.set_xy(x, y)
        self.set_font("Helvetica", "B", 6.5)
        self.set_text_color(255, 255, 255)
        self.cell(22, 5.2, module_code, align="C", new_x=XPos.RIGHT, new_y=YPos.TOP)

        # Section Title
        self.set_xy(x + 25, y - 0.5)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*COLOR_TEXT_DARK)
        self.cell(140, 6, title, new_x=XPos.RIGHT, new_y=YPos.TOP)

        if subtitle:
            self.set_xy(x + 25, y + 4.8)
            self.set_font("Helvetica", "", 7)
            self.set_text_color(*COLOR_TEXT_MUTED)
            self.cell(140, 4, subtitle, new_x=XPos.RIGHT, new_y=YPos.TOP)

    def draw_alert_callout(self, x: float, y: float, w: float, h: float, title: str, text: str):
        """Draw operational alert card with crimson left border and tinted background."""
        self.set_fill_color(*COLOR_DANGER_BG)
        self.set_draw_color(*COLOR_DANGER_BORDER)
        self.set_line_width(0.4)
        self.rect(x, y, w, h, style="FD", round_corners=True, corner_radius=2.5)

        # Solid crimson left accent strip
        self.set_fill_color(*COLOR_DANGER)
        self.rect(x, y, 3.5, h, "F", round_corners=True, corner_radius=1.0)

        # Title
        self.set_xy(x + 6, y + 3)
        self.set_font("Helvetica", "B", 8.5)
        self.set_text_color(185, 28, 28)
        self.cell(w - 10, 5, title, new_x=XPos.RIGHT, new_y=YPos.TOP)

        # Body
        self.set_xy(x + 6, y + 9)
        self.set_font("Helvetica", "", 7.5)
        self.set_text_color(51, 65, 85)
        self.multi_cell(w - 10, 4.2, text)

    def draw_fitted_image(self, img_path: str, box_x: float, box_y: float, box_w: float, box_h: float):
        """Draw image centered within bounding box (box_w, box_h) strictly preserving aspect ratio.
        
        Guarantees zero distortion, stretching or squishing.
        """
        if not os.path.exists(img_path):
            return

        with Image.open(img_path) as im:
            orig_w, orig_h = im.size
        aspect = orig_w / orig_h

        target_w = box_w
        target_h = target_w / aspect
        if target_h > box_h:
            target_h = box_h
            target_w = target_h * aspect

        # Center horizontally and vertically within bounding box
        pos_x = box_x + (box_w - target_w) / 2
        pos_y = box_y + (box_h - target_h) / 2
        self.image(img_path, x=pos_x, y=pos_y, w=target_w, h=target_h)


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

    print("Gerando e exportando figuras PNG com proporcoes nativas exatas...")
    # Page 1: 2 charts (w=186mm, h=88mm -> ratio 2.114:1)
    fig_temporal = create_temporal_chart(df_temporal)
    temporal_png = os.path.join(screenshots_dir, "01_temporal_gmv.png")
    fig_temporal.write_image(temporal_png, width=1000, height=473, scale=2)

    fig_funnel = create_funnel_chart(df_funnel)
    funnel_png = os.path.join(screenshots_dir, "02_conversion_funnel.png")
    fig_funnel.write_image(funnel_png, width=1000, height=473, scale=2)

    # Page 2: 2 charts (w=186mm, h=82mm -> ratio 2.268:1)
    fig_treemap = create_cancellation_treemap(df_cancellations)
    treemap_png = os.path.join(screenshots_dir, "03_cancellation_treemap.png")
    fig_treemap.write_image(treemap_png, width=1000, height=441, scale=2)

    fig_hist = create_cancellation_timing_histogram(df_cancellations)
    hist_png = os.path.join(screenshots_dir, "04_cancellation_histogram.png")
    fig_hist.write_image(hist_png, width=1000, height=441, scale=2)

    # Page 3: 3 charts (w=186mm, h=72mm -> ratio 2.583:1)
    fig_partner = create_partner_scatter(df_partners)
    partner_png = os.path.join(screenshots_dir, "05_partner_performance.png")
    fig_partner.write_image(partner_png, width=1000, height=387, scale=2)

    fig_cohort = create_cohort_chart(df_cohort)
    cohort_png = os.path.join(screenshots_dir, "06_cohort_retention.png")
    fig_cohort.write_image(cohort_png, width=1000, height=387, scale=2)

    fig_geo = create_geo_chart(df_geo)
    geo_png = os.path.join(screenshots_dir, "07_geo_distribution.png")
    fig_geo.write_image(geo_png, width=1000, height=387, scale=2)

    print("Figuras PNG exportadas com sucesso.")

    print("Montando PDF executivo de alta fidelidade...")
    pdf = DashboardPDF()

    # ==========================================================================
    # PÁGINA 1: Resumo Executivo, 5 KPIs e Top Funil
    # ==========================================================================
    pdf.add_page()
    pdf.draw_page_header(
        "Relatório Analítico Executivo",
        "Período: 01/10/2024 a 31/03/2025 | Fonte: dbt/rentcars.duckdb",
        "PERFORMANCE GLOBAL"
    )

    pdf.set_xy(12, 26)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*COLOR_TEXT_DARK)
    pdf.cell(186, 6, "Painel Executivo de Performance - Rentcars Marketplace", new_x=XPos.RIGHT, new_y=YPos.TOP)

    pdf.set_xy(12, 32)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(*COLOR_TEXT_MUTED)
    pdf.cell(186, 4.5, "Consolidação multimonetária em BRL com expurgo ativo de crawlers e integridade dimensional dbt.", new_x=XPos.RIGHT, new_y=YPos.TOP)

    # 5 KPI Metric Cards
    kpi_cards = [
        ("Total Reservas", f"{kpis['total_bookings']:,}".replace(",", "."), "Volume transacionado"),
        ("Receita Bruta (GMV)", f"R$ {kpis['total_gmv']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "Consolidado em BRL"),
        ("Ticket Médio", f"R$ {kpis['avg_ticket']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "Média por reserva"),
        ("Taxa Conversão", f"{kpis['conversion_rate']:.2f}%", "Sessões convertidas"),
        ("Cancelamentos", f"{kpis['cancellation_rate']:.2f}%", "Proporção desfeita"),
    ]

    card_w = 35.2
    card_gap = 2.5
    y_cards = 39.0
    for i, (title, val, sub) in enumerate(kpi_cards):
        x = 12 + i * (card_w + card_gap)
        pdf.draw_kpi_card(x, y_cards, card_w, 24.5, title, val, sub)

    # Imagem 1: Evolução Temporal (Preserving Exact Aspect Ratio)
    pdf.draw_section_header(
        12, 68, "MOD 01",
        "Sazonalidade e Faturamento Mensal (GMV)",
        "Evolução temporal de volume de reservas e faturamento consolidado por mês de competência"
    )
    pdf.draw_fitted_image(temporal_png, 12, 77, 186, 88)

    # Imagem 2: Funil de Conversão (Preserving Exact Aspect Ratio)
    pdf.draw_section_header(
        12, 172, "MOD 02",
        "Funil de Conversão de Usuários",
        "Diagnóstico de atrito e eficiência transacional entre Sessões, Buscas e Reservas Concluídas"
    )
    pdf.draw_fitted_image(funnel_png, 12, 181, 186, 88)

    pdf.draw_footer()

    # ==========================================================================
    # PÁGINA 2: Risco Operacional, Cancelamentos e Alerta Crítico
    # ==========================================================================
    pdf.add_page()
    pdf.draw_page_header(
        "Qualidade Operacional e Gestão de Riscos",
        "Auditoria de motivos, iniciadores e dispersão temporal de cancelamentos",
        "AUDITORIA OPERACIONAL"
    )

    # Imagem 3: Treemap de Cancelamentos (Preserving Exact Aspect Ratio)
    pdf.draw_section_header(
        12, 28, "MOD 03",
        "Análise de Motivos e Iniciadores de Cancelamento",
        "Decomposição hierárquica por ator iniciante e frequência de causas declaradas"
    )
    pdf.draw_fitted_image(treemap_png, 12, 37, 186, 82)

    # Imagem 4: Histograma de Antecedência (Preserving Exact Aspect Ratio)
    pdf.draw_section_header(
        12, 125, "MOD 04",
        "Distribuição de Antecedência e Lead Time de Cancelamento",
        "Concentração de churn em janelas temporais críticas e identificação de cancelamentos tardios"
    )
    pdf.draw_fitted_image(hist_png, 12, 134, 186, 82)

    # Operational Alert Box
    alert_text = (
        "Foram detectados 87 cancelamentos efetuados após a data prevista de retirada (days_before_pickup < 0), "
        "gerando passivo operacional de reembolso e atrito com as locadoras parceiras. Adicionalmente, reservas de última "
        "hora (< 7 dias de antecedência) sofrem a maior taxa de cancelamento da plataforma (25,56%), impulsionadas por "
        "falta de frota confirmada no balcão ('parceiro_sem_veiculo') e preenchimento incorreto de dados ('erro_usuario')."
    )
    pdf.draw_alert_callout(
        12, 222, 186, 32,
        "ALERTA OPERACIONAL: Cancelamentos Tardios & Risco de Churn Last-Minute",
        alert_text
    )

    pdf.draw_footer()

    # ==========================================================================
    # PÁGINA 3: Performance de Parceiros, Cohort LTV e Geografia (CORRIGIDA)
    # ==========================================================================
    pdf.add_page()
    pdf.draw_page_header(
        "Supply, Retenção de Clientes e Geografia",
        "Matriz de risco de parceiros, maturação de coortes (LTV) e eficiência por país",
        "SUPPLY & GEOGRAFIA"
    )

    # Imagem 5: Scatter Parceiros (w=186, h=72, aspect ratio 2.583:1)
    pdf.draw_section_header(
        12, 27, "MOD 05",
        "Quadrante de Risco: Volume vs. Taxa de Cancelamento de Parceiros",
        "Identificação de locadoras com desvio estatístico (> 2 Sigma) e avaliação de tiers comerciais"
    )
    pdf.draw_fitted_image(partner_png, 12, 35, 186, 72)

    # Imagem 6: Cohort LTV (w=186, h=72, aspect ratio 2.583:1)
    pdf.draw_section_header(
        12, 110, "MOD 06",
        "Maturação e LTV Acumulado por Coorte Mensal",
        "Acompanhamento do valor monetário cumulativo gerado por novos clientes cadastrados"
    )
    pdf.draw_fitted_image(cohort_png, 12, 118, 186, 72)

    # Imagem 7: Distribuição Geográfica (w=186, h=72, aspect ratio 2.583:1)
    pdf.draw_section_header(
        12, 193, "MOD 07",
        "Volume de Acessos e Eficiência de Conversão por País",
        "Comparativo de tráfego absoluto e percentual de conversão nos mercados atendidos"
    )
    pdf.draw_fitted_image(geo_png, 12, 201, 186, 72)

    pdf.draw_footer()

    # Saída
    pdf_out = os.path.join(exports_dir, "dashboard_export.pdf")
    pdf.output(pdf_out)
    print(f"Relatório executivo PDF gerado com sucesso em: {pdf_out}")


if __name__ == "__main__":
    export_charts_and_pdf()
