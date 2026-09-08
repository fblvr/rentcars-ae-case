"""Generate executive presentation slides in PDF format using fpdf2."""

import os
from fpdf import FPDF


class PresentationPDF(FPDF):
    def __init__(self):
        super().__init__(orientation="L", unit="mm", format="A4")
        self.set_auto_page_break(auto=False)

    def draw_slide_header(self, title: str, subtitle: str, slide_num: int):
        # Top banner background
        self.set_fill_color(13, 71, 161)  # Rentcars Navy
        self.rect(0, 0, 297, 24, "F")

        # Header Title
        self.set_xy(15, 5)
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(255, 255, 255)
        self.cell(200, 8, title, ln=False)

        # Header Subtitle
        self.set_xy(15, 14)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(179, 229, 252)
        self.cell(200, 6, subtitle, ln=False)

        # Slide Number
        self.set_xy(260, 8)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(255, 255, 255)
        # Footer
        self.set_xy(15, 198)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 144, 156)
        self.cell(200, 5, "Rentcars Analytics Engineering - Apresentacao Executiva | Out/2024 a Mar/2025")


def build_slides():
    pdf = PresentationPDF()
    pdf.set_font("Helvetica", "", 11)

    # -------------------------------------------------------------
    # SLIDE 1: Contexto e Métricas Globais
    # -------------------------------------------------------------
    pdf.add_page()
    pdf.draw_slide_header("Contexto Operacional e Métricas Globais", "Visão Consolidada do Marketplace Rentcars", 1)

    # Metric Cards
    cards = [
        ("Volume de Tráfego", "116.403 Sessões", "Após expurgo de 3.597 crawlers/bots"),
        ("Transacional Concluído", "18.004 Reservas", "Movimentando R$ 26,5M em GMV bruto"),
        ("Ticket Médio", "R$ 2.619,98", "Média ponderada por reserva concluída"),
        ("Eficiência de Conversão", "13,95% CvR Global", "Proporção de sessões que geram reservas"),
    ]

    for i, (title, val, desc) in enumerate(cards):
        x = 15 + i * 68
        y = 35
        pdf.set_fill_color(240, 244, 248)
        pdf.set_draw_color(207, 216, 220)
        pdf.rect(x, y, 64, 45, "FD")

        pdf.set_xy(x + 4, y + 5)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(55, 71, 79)
        pdf.cell(56, 5, title, ln=True)

        pdf.set_xy(x + 4, y + 14)
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(13, 71, 161)
        pdf.cell(56, 8, val, ln=True)

        pdf.set_xy(x + 4, y + 26)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(84, 110, 122)
        pdf.multi_cell(56, 4, desc)

    # Content Box
    pdf.set_fill_color(255, 255, 255)
    pdf.set_draw_color(176, 190, 197)
    pdf.rect(15, 90, 267, 95, "D")

    pdf.set_xy(20, 96)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(38, 50, 56)
    pdf.cell(200, 6, "Pilares Estruturais da Operação Avaliada:", ln=True)

    bullets = [
        "Escala Regional: Operação ativa em 7 países da América Latina e EUA, com concentração principal no Brasil (BR: 40% do tráfego).",
        "Multi-Moeda: Plataforma transaciona em BRL, USD, ARS, CLP e COP, exigindo governança analítica estrita nas agregações.",
        "Saúde do Funil: 48,6% dos visitantes demonstram intenção de busca, mas 82,9% dos buscadores desistem antes da reserva.",
        "Taxa de Cancelamento: 24,05% das reservas geradas são desfeitas antes ou durante o período de locação."
    ]

    for j, b in enumerate(bullets):
        pdf.set_xy(22, 110 + j * 18)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(55, 71, 79)
        pdf.multi_cell(250, 6, f"-  {b}")

    # -------------------------------------------------------------
    # SLIDE 2: Diagnóstico do Funil de Conversão
    # -------------------------------------------------------------
    pdf.add_page()
    pdf.draw_slide_header("Diagnóstico do Funil de Conversão", "Análise de Atrito entre Sessão, Busca e Reserva", 2)

    stages = [
        ("1. Sessões (Tráfego)", "116.403 (100%)", "Base total de usuários não-bot"),
        ("2. Buscas Realizadas", "56.574 (48,6%)", "Drop-off de 51,4% na entrada"),
        ("3. Reservas Confirmadas", "9.673 (8,31%)", "Drop-off crítico de 82,9% na conversão final")
    ]

    for i, (title, val, desc) in enumerate(stages):
        x = 20 + i * 88
        y = 35
        pdf.set_fill_color(227, 242, 253)
        pdf.set_draw_color(144, 202, 249)
        pdf.rect(x, y, 80, 42, "FD")

        pdf.set_xy(x + 4, y + 4)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(13, 71, 161)
        pdf.cell(72, 6, title, ln=True)

        pdf.set_xy(x + 4, y + 13)
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(33, 33, 33)
        pdf.cell(72, 7, val, ln=True)

        pdf.set_xy(x + 4, y + 24)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(69, 90, 100)
        pdf.multi_cell(72, 5, desc)

    pdf.set_fill_color(255, 255, 255)
    pdf.set_draw_color(176, 190, 197)
    pdf.rect(15, 88, 267, 98, "D")

    pdf.set_xy(20, 94)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(38, 50, 56)
    pdf.cell(200, 6, "Principais Achados e Comportamento por Dispositivo:", ln=True)

    findings = [
        "Maior Ponto de Fuga: A etapa Busca -> Reserva é o maior gargalo operacional, com perda de 8 a cada 10 usuários com intenção declarada.",
        "Mobile Supera Desktop em Conversão: Usuários mobile convertem a 14,20% vs. 13,80% no Desktop e 13,76% no Tablet.",
        "Maturidade Mobile: Ao contrário do e-commerce tradicional onde desktop lidera, no aluguel de carros a conveniência mobile é dominante.",
        "Ação Recomendada: Otimizar o checkout e simplificar a seleção de coberturas/seguros para reduzir abandono de busca."
    ]

    for j, f in enumerate(findings):
        pdf.set_xy(22, 108 + j * 18)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(55, 71, 79)
        pdf.multi_cell(250, 6, f"-  {f}")

    # -------------------------------------------------------------
    # SLIDE 3: Sazonalidade e Concentração de Supply
    # -------------------------------------------------------------
    pdf.add_page()
    pdf.draw_slide_header("Sazonalidade e Concentração de Supply", "Tendências de Faturamento e Liderança de Parceiros", 3)

    pdf.set_fill_color(240, 244, 248)
    pdf.set_draw_color(207, 216, 220)
    pdf.rect(15, 34, 267, 60, "FD")

    pdf.set_xy(20, 38)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(13, 71, 161)
    pdf.cell(200, 6, "Top 5 Locadoras por Receita (Últimos 90 Dias - Data Corte: 31/03/2025):", ln=True)

    p_lines = [
        "1. Enterprise (PRT0007 / Bronze / CL): R$ 827.467,44 em 255 reservas (Ticket Médio: R$ 3.244,97)",
        "2. Foco Rent a Car (PRT0016 / Gold / AR): R$ 733.729,01 em 250 reservas (Ticket Médio: R$ 2.934,92)",
        "3. EconoCar (PRT0019 / Bronze / CO): R$ 720.184,07 em 277 reservas (Ticket Médio: R$ 2.599,94)",
        "4. Sixt (PRT0014 / Bronze / US): R$ 714.882,14 em 239 reservas (Ticket Médio: R$ 2.991,14)",
        "5. Flexways (PRT0017 / Gold / AR): R$ 680.440,88 em 273 reservas (Ticket Médio: R$ 2.492,46)"
    ]

    for j, p in enumerate(p_lines):
        pdf.set_xy(24, 48 + j * 8)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(38, 50, 56)
        pdf.cell(240, 6, p, ln=True)

    pdf.set_fill_color(255, 255, 255)
    pdf.set_draw_color(176, 190, 197)
    pdf.rect(15, 102, 267, 85, "D")

    pdf.set_xy(20, 108)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(38, 50, 56)
    pdf.cell(200, 6, "Dinâmica de Sazonalidade e Comissões:", ln=True)

    season_bullets = [
        "Curva de Alta Temporada: Dezembro e Janeiro atingem o ápice de locações e GMV, impulsionados por turismo de lazer.",
        "Segundo Pico em Março: Recuperação impulsionada por retomada corporativa e eventos regionais.",
        "Equilíbrio de Tiers: Parceiros Bronze geram volume substancial com alto ticket médio, competindo diretamente com locadoras Gold.",
        "Risco Cambial: Forte presença de parceiros internacionais em AR e CL exige política de hedging ou liquidação em USD/BRL."
    ]

    for j, sb in enumerate(season_bullets):
        pdf.set_xy(22, 120 + j * 16)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(55, 71, 79)
        pdf.multi_cell(250, 6, f"-  {sb}")

    # -------------------------------------------------------------
    # SLIDE 4: Gestão de Risco Operacional e Cancelamentos
    # -------------------------------------------------------------
    pdf.add_page()
    pdf.draw_slide_header("Auditoria de Risco e Cancelamentos", "Identificação Estatística de Outliers e Anomalias de Timing", 4)

    # Box Outlier
    pdf.set_fill_color(255, 235, 238)
    pdf.set_draw_color(239, 154, 154)
    pdf.rect(15, 34, 267, 50, "FD")

    pdf.set_xy(20, 38)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(198, 40, 40)
    pdf.cell(200, 6, "ALERTA ESTATISTICO: Outlier Critico de Cancelamento (> 2 Sigma)", ln=True)

    pdf.set_xy(20, 48)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(38, 50, 56)
    pdf.multi_cell(250, 5, 
        "A locadora Hertz (PRT0004) registrou taxa de cancelamento de 27,02%, distanciando-se em 2,03 desvios-padrão (Z-Score = 2,03) "
        "da média do mercado (24,05% com desvio de 1,46%). O parceiro opera sem tier comercial classificado e gerou 241 cancelamentos "
        "para 892 reservas, sinalizando grave descompasso operacional entre anúncio e disponibilidade física de frota."
    )

    pdf.set_fill_color(255, 255, 255)
    pdf.set_draw_color(176, 190, 197)
    pdf.rect(15, 92, 267, 95, "D")

    pdf.set_xy(20, 98)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(38, 50, 56)
    pdf.cell(200, 6, "Principais Vetores de Cancelamento e Riscos de Reembolso:", ln=True)

    risk_bullets = [
        "Iniciador do Cancelamento: Clientes respondem por 58% dos cancelamentos; 22% iniciados diretamente por parceiros por falta de frota.",
        "Cancelamentos Tardios (Passivo de Risco): 87 eventos ocorreram após a data de retirada (days_before_pickup < 0), com passivo de reembolso gerado.",
        "Motivos Recorrentes: Desistência voluntária, cancelamentos de voos e queixa de preço compõem 68% do total.",
        "Ação Imediata: Revisão de contrato com a Hertz e trava automática de anúncios com confirmação não instantânea."
    ]

    for j, rb in enumerate(risk_bullets):
        pdf.set_xy(22, 112 + j * 18)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(55, 71, 79)
        pdf.multi_cell(250, 6, f"-  {rb}")

    # -------------------------------------------------------------
    # SLIDE 5: Insight Contraintuitivo e Recomendações
    # -------------------------------------------------------------
    pdf.add_page()
    pdf.draw_slide_header("Insight Contraintuitivo e Recomendações Estratégicas", "Decisões de Engenharia e Negócios Orientadas por Dados", 5)

    # Insight Box
    pdf.set_fill_color(254, 243, 199)
    pdf.set_draw_color(251, 191, 36)
    pdf.rect(15, 34, 267, 52, "FD")

    pdf.set_xy(20, 38)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(180, 83, 9)
    pdf.cell(200, 6, "INSIGHT CONTRAINTUITIVO: O Mito da Antecedência de Reserva", ln=True)

    pdf.set_xy(20, 48)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(38, 50, 56)
    pdf.multi_cell(250, 5, 
        "Hipotetizava-se que reservas com semanas de antecedência teriam maior churn por perda de interesse. "
        "A evidência empírica prova o inverso: reservas de última hora (< 7 dias de antecedência) sofrem o MAIOR cancelamento da plataforma (25,56%), "
        "contra 23,79% em reservas com 7 a 30 dias de lead time. A pressa do usuário gera erros cadastrais e as locadoras rejeitam reservas imediatas "
        "por escassez de frota no balcão ('parceiro_sem_veiculo'), gerando quebra no momento mais crítico."
    )

    pdf.set_fill_color(255, 255, 255)
    pdf.set_draw_color(176, 190, 197)
    pdf.rect(15, 94, 267, 93, "D")

    pdf.set_xy(20, 100)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(38, 50, 56)
    pdf.cell(200, 6, "Plano de Ação Estratégico (3 Recomendações Prioritárias):", ln=True)

    recs = [
        "1. Garantia de Frota Last-Minute: Instituir protocolo de 'Confirmação Instantânea Obrigatória' para locações com retirada em até 7 dias, aplicando penalidade financeira a parceiros que cancelarem por falta de veículo.",
        "2. Intervenção Operacional e Renegociação com Hertz (PRT0004): Notificar a parceira com auditoria dos dados de outlier (27,02% churn), atrelando comissões a metas de confirmação efetiva.",
        "3. Sistema Ativo de Bloqueio de Scrapers (Mobile Bot Shield): Implementar barreira no backend para requisições que excedam 50 buscas em 5 minutos (caso detectado na Q4), blindando a API e evitando distorções analíticas."
    ]

    for j, r in enumerate(recs):
        pdf.set_xy(22, 114 + j * 24)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(55, 71, 79)
        pdf.multi_cell(250, 6, r)

    os.makedirs("dashboard/presentation", exist_ok=True)
    out_pdf = "dashboard/presentation/slides.pdf"
    pdf.output(out_pdf)
    print(f"Executive presentation generated at {out_pdf}")


if __name__ == "__main__":
    build_slides()
