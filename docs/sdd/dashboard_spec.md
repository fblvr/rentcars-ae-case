# Especificação Técnica SDD — Dashboard Executivo e Visualizações (Desafio 3)

## 1. Visão Geral
O dashboard analítico da Rentcars fornece aos tomadores de decisão visibilidade sobre os três pilares operacionais da plataforma: Aquisição/Conversão de tráfego, Faturamento/Sazonalidade e Qualidade de Parceiros/Cancelamentos.

A solução é construída com:
- **Engine Analítica:** DuckDB (`dbt/rentcars.duckdb`).
- **Framework de Aplicação:** Streamlit (`app.py`).
- **Biblioteca Gráfica:** Plotly Graph Objects e Plotly Express.
- **Exportação Estática:** Imagens PNG via `kaleido` consolidadas em PDF executivo via `fpdf2`.

---

## 2. Layout e Arquitetura da Interface

### 2.1 Sidebar de Filtros Globais
- **Filtro de Moeda (`currency`):** Seleção de moeda transacional (`Todas`, `BRL`, `USD`, `ARS`, `CLP`, `COP`).
- **Filtro de País (`country`):** Multiseleção de países de acesso (`AR`, `BR`, `CL`, `CO`, `MX`, `PE`, `US`).
- **Filtro de Dispositivo (`device`):** Multiseleção de dispositivos (`desktop`, `mobile`, `tablet`).

### 2.2 Cartões de KPIs no Topo (Scorecards)
- **Total de Reservas:** Contagem de reservas válidas nos filtros aplicados.
- **Receita Total (GMV):** Volume financeiro bruto acumulado (com nota de multi-moeda).
- **Taxa Média de Conversão (CvR):** Percentual de sessões convertidas em reservas confirmadas.
- **Taxa Global de Cancelamento:** Percentual de reservas que foram canceladas.

---

## 3. Catálogo das 6 Visualizações

### 3.1 Gráficos Obrigatórios

#### (a) Evolução Temporal de Reservas e Receita (`temporal_series.py`)
- **Tipo:** Gráfico dual-axis (barras para volume de reservas e linhas para receita total).
- **Eixo X:** Mês de competência (`2024-10` a `2025-03`).
- **Eixo Y1 (Esquerdo):** Contagem de reservas concluídas.
- **Eixo Y2 (Direito):** Soma de `total_amount` por mês.
- **Objetivo:** Identificar tendências mensais e sazonalidade de demanda.

#### (b) Funil de Conversão Global (`funnel.py`)
- **Tipo:** Funnel Chart interativo (`go.Funnel`).
- **Estágios:** 
  1. Sessões totais não-bot.
  2. Sessões com buscas realizadas.
  3. Sessões com reservas confirmadas ou concluídas.
- **Métricas Apresentadas:** Contagem absoluta e taxa de conversão percentual relativa ao passo anterior e ao topo do funil.
- **Objetivo:** Mapear o principal ponto de perda de intenção dos usuários.

#### (c) Análise de Cancelamentos e Timing (`cancellations.py`)
- **Composição em 2 gráficos:**
  1. **Treemap:** Distribuição de motivos declarados de cancelamento (`cancellation_reason`) agrupados pelo responsável (`cancelled_by`).
  2. **Histograma de Antecedência:** Frequência de `days_before_pickup`, com realce de alerta para cancelamentos tardios (`days_before_pickup < 0`).
- **Objetivo:** Revelar principais causas de atrito e risco financeiro de reembolsos de última hora.

### 3.2 Gráficos Complementares

#### (d) Matriz de Performance dos Parceiros (`partner_performance.py`)
- **Tipo:** Scatter plot (quadrante de risco).
- **Eixo X:** Total de reservas geradas pelo parceiro.
- **Eixo Y:** Taxa de cancelamento percentual.
- **Tamanho da Bolha:** Faturamento total gerado.
- **Cor:** Tier comercial (`gold`, `silver`, `bronze`).
- **Linha de Referência:** Linha vermelha pontilhada no limite de 2σ de desvio padrão (demarcando outliers estatísticos de cancelamento, ex: Hertz).

#### (e) Heatmap de LTV por Cohort (`cohort_heatmap.py`)
- **Tipo:** Heatmap matricial (`px.imshow`).
- **Eixo Y:** Mês da coorte de primeiro acesso (`2024-10` a `2025-03`).
- **Eixo X:** Meses de maturação transacional (Mês 0, Mês 1, etc.).
- **Escala de Cor:** Valor monetário médio gerado por usuário.
- **Objetivo:** Analisar retenção e recompra de usuários ao longo do ciclo de vida.

#### (f) Distribuição Geográfica e Eficiência de Conversão (`geo_distribution.py`)
- **Tipo:** Gráfico de barras horizontais com marcadores secundários.
- **Eixo Y:** País de origem.
- **Eixo X1 (Barra):** Volume de sessões navegadas.
- **Eixo X2 (Marcador):** Taxa de conversão efetiva (CvR %).
- **Objetivo:** Comparar mercados maduros (alto tráfego e conversão estável) vs. mercados emergentes com alta taxa de conversão.
