# Plano de Testes TDD — Dashboard e Visualizações

## 1. Visão Geral
Este documento define as suítes de testes automatizados com `pytest` para validação da camada de dados (`data_loader.py`) e da renderização dos componentes gráficos (`charts/`).

---

## 2. Testes de Carga de Dados (`tests/test_data_loader.py`)

1. **`test_connection`:**
   - Valida que a conexão com o banco DuckDB é estabelecida com sucesso em modo somente leitura.
2. **`test_load_temporal_data`:**
   - O DataFrame retornado não pode estar vazio.
   - Deve conter as colunas: `month`, `booking_count`, `total_revenue`, `currency`.
   - `booking_count` e `total_revenue` devem ser estritamente `>= 0`.
3. **`test_load_funnel_data`:**
   - O DataFrame deve conter colunas: `country`, `device`, `total_sessions`, `sessions_with_search`, `sessions_with_booking`.
   - Invariante do funil: `sessions_with_search <= total_sessions`.
4. **`test_load_cancellation_data`:**
   - Deve conter `cancellation_reason`, `cancelled_by`, `days_before_pickup`, `cancel_count`.
5. **`test_load_partner_performance`:**
   - Deve retornar parceiros com `total_bookings`, `total_revenue`, `cancellation_rate`, `z_score`, `outlier_flag`.
   - `cancellation_rate` contida no intervalo [0, 100].
6. **`test_load_cohort_data`:**
   - Deve conter `cohort_month`, `cohort_users`, `total_revenue`, `ltv_per_user`.

---

## 3. Testes dos Gráficos (`tests/test_charts.py`)

1. **`test_temporal_series_renders`:**
   - Retorna objeto `plotly.graph_objs.Figure`.
   - Contém no mínimo 2 traces (barras + linhas).
2. **`test_funnel_renders`:**
   - Retorna figura Plotly do tipo Funnel (`go.Funnel`).
3. **`test_cancellations_renders`:**
   - Retorna duas figuras válidas: Treemap e Histograma.
4. **`test_partner_performance_renders`:**
   - Retorna Scatter plot com linha de demarcação de 2σ.
5. **`test_cohort_heatmap_renders`:**
   - Retorna figura matricial Heatmap com escala contínua.
6. **`test_geo_distribution_renders`:**
   - Retorna gráfico horizontal com dois eixos de dados.
