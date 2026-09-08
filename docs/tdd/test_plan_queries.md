# Plano de Testes TDD — Validação de Queries Analíticas

## 1. Visão Geral
Este documento estabelece as regras de validação lógica e estatística que os outputs das queries analíticas Q1 a Q5 devem atender obrigatoriamente.

---

## 2. Asserções por Consulta

| Query | Arquivo | Asserção Lógica / Estatística | Método de Validação |
|---|---|---|---|
| **Q1** | `q1_funnel_conversion.csv` | Monotonicidade: `sessions_with_booking <= total_sessions` e taxas percentuais entre 0% e 100%. | Script Python (`export_results.py`) |
| **Q1** | `q1_funnel_conversion.csv` | Limite de volumetria: máx. 1.000 linhas (~21 linhas esperadas). | `len(df) <= 1000` |
| **Q2** | `q2_top_partners.csv` | Cardinalidade estrita: exatamente 10 linhas. | `len(df) == 10` |
| **Q2** | `q2_top_partners.csv` | Faturamento: `total_revenue > 0` e `avg_ticket > 0` para todos os parceiros do ranking. | `(df['total_revenue'] > 0).all()` |
| **Q3** | `q3_ltv_cohort.csv` | Coortes temporais: 6 meses (2024-10 a 2025-03) e `cohort_users > 0`. | `len(df) == 6` e `(df['ltv_per_user'] >= 0).all()` |
| **Q4** | `q4_bot_sessions.csv` | Limite de intensidade: todas as linhas possuem `max_searches_in_5min > 50`. | `(df['max_searches_in_5min'] > 50).all()` |
| **Q4** | `q4_bot_sessions.csv` | Limite de volumetria: máx. 1.000 linhas. | `len(df) <= 1000` |
| **Q5** | `q5_cancellation_outliers.csv` | Estatística: parceiros com `outlier_flag = 'OUTLIER'` possuem estritamente `z_score > 2.0`. | `(df[df['outlier_flag'] == 'OUTLIER']['z_score'] > 2.0).all()` |
| **Q5** | `q5_cancellation_outliers.csv` | Taxa válida: `cancellation_rate` contida no intervalo [0, 100]. | `df['cancellation_rate'].between(0, 100).all()` |
