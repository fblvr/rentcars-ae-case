# Especificação Técnica SDD — Queries Analíticas (Desafio 2)

## 1. Visão Geral
Este documento especifica as 5 consultas analíticas desenvolvidas para responder a questões estratégicas do marketplace da Rentcars. Todas as queries são projetadas para execução no DuckDB sobre os modelos dimensionais e de staging criados no Desafio 1.

---

## 2. Especificação das Consultas

### 2.1 Q1: Taxa de Conversão por Funil (Sessão → Busca → Reserva)
- **Pergunta de Negócio:** Qual a taxa de conversão do funil de navegação, segmentada por país de origem e tipo de dispositivo?
- **Definição da Métrica:**
  - `total_sessions`: Sessões totais de navegação com `is_bot = FALSE`.
  - `sessions_with_search`: Sessões com pelo menos 1 busca registrada.
  - `sessions_with_booking`: Sessões com pelo menos 1 reserva com status `confirmed` ou `completed`.
  - `pct_session_to_search`: `(sessions_with_search / total_sessions) * 100`
  - `pct_search_to_booking`: `(sessions_with_booking / sessions_with_search) * 100`
  - `pct_session_to_booking`: `(sessions_with_booking / total_sessions) * 100`
- **Premissas:** Expurgo de crawlers (`is_bot = FALSE`). Reservas pendentes, canceladas ou no-show não computam como conversão efetiva.
- **Tabelas:** `fct_sessions`, `stg_rentcars__searches`, `fct_bookings`.

### 2.2 Q2: Top 10 Parceiros por Receita nos Últimos 90 Dias
- **Pergunta de Negócio:** Quais são as 10 locadoras parceiras líderes em receita nos últimos 90 dias a partir do encerramento dos dados (31/03/2025)?
- **Definição da Métrica:**
  - Janela temporal: `booked_at >= '2025-01-01'` (90 dias retroativos fixos até `2025-03-31`).
  - `total_revenue`: `SUM(total_amount)` para reservas com `booking_status IN ('confirmed', 'completed')`.
  - `total_bookings`: Contagem de reservas concluídas.
  - `avg_ticket`: `total_revenue / total_bookings`.
- **Premissas e Limitações:** Os valores transacionados refletem a moeda original de emissão (`currency`). Documentada a ausência de tabela de taxas de câmbio históricas, apresentando a lista de moedas contempladas via `currencies_included`.
- **Tabelas:** `fct_bookings`, `dim_partners`.

### 2.3 Q3: LTV por Cohort de Primeiro Acesso
- **Pergunta de Negócio:** Qual o valor do ciclo de vida (LTV) e a propensão de conversão dos usuários agrupados pelo mês de seu primeiro acesso?
- **Definição da Métrica:**
  - `cohort_month`: Mês/ano do primeiro contato (`MIN(started_at)` em sessões não-bot para `user_id IS NOT NULL`).
  - `cohort_users`: Total de usuários cadastrados/identificados na coorte.
  - `users_with_booking`: Usuários da coorte que realizaram ao menos 1 reserva válida.
  - `total_revenue`: Receita acumulada gerada pelos usuários da coorte.
  - `ltv_per_user`: Receita acumulada dividida pelo total de usuários da coorte (`total_revenue / cohort_users`).
  - `pct_converted`: Proporção de usuários da coorte que converteram em reservas.
- **Premissas:** Usuários anônimos são desconsiderados. Expurgo de bots. Receita calculada sobre reservas confirmadas/concluídas.
- **Tabelas:** `fct_sessions`, `fct_bookings`.

### 2.4 Q4: Detecção de Sessões Suspeitas de Bots (>50 buscas em 5 min)
- **Pergunta de Negócio:** Quais sessões apresentam comportamento anômalo e potencialmente automatizado (scrapers/bots não flagrados) com mais de 50 buscas em uma janela de 5 minutos?
- **Definição da Métrica:**
  - Janela temporal móvel calculada via window function:
    `COUNT(*) OVER (PARTITION BY session_id ORDER BY searched_at RANGE BETWEEN INTERVAL 5 MINUTE PRECEDING AND CURRENT ROW)`
  - Filtro: Sessões com pico de buscas na janela móvel `> 50`.
  - Cruzamento com `already_flagged_bot` (`is_bot`) para mapear falhas de rotulagem na captação original.
- **Premissas:** Avalia todas as buscas em `stg_rentcars__searches` sem filtro prévio de bot.
- **Tabelas:** `stg_rentcars__searches`, `fct_sessions`.

### 2.5 Q5: Taxa de Cancelamento por Parceiro e Detecção de Outliers (>2σ)
- **Pergunta de Negócio:** Quais locadoras parceiras apresentam taxas de cancelamento anômalas, superiores a 2 desvios-padrão da média da plataforma?
- **Definição da Métrica:**
  - `cancellation_rate`: `(cancelled_bookings / total_bookings) * 100`.
  - `global_avg_rate`: Média populacional da taxa de cancelamento entre os parceiros.
  - `global_stddev_rate`: Desvio padrão populacional (`STDDEV_POP`) da taxa de cancelamento.
  - `z_score`: `(cancellation_rate - global_avg_rate) / global_stddev_rate`.
  - `outlier_flag`: Classificado como `'OUTLIER'` se `z_score > 2.0`, caso contrário `'NORMAL'`.
- **Premissas:** Parceiros com menos de 5 reservas são excluídos (`HAVING COUNT(booking_id) >= 5`) para evitar distorções estatísticas decorrentes de pequenas amostras.
- **Tabelas:** `fct_bookings`, `dim_partners`.
