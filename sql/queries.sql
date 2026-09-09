-- =====================================================================================
-- RENTCARS ANALYTICS ENGINEER CASE — DESAFIO 2: SQL ANALÍTICO AVANÇADO
-- Banco de Dados: DuckDB
-- Data de Corte Fixa: 2025-03-31
-- =====================================================================================

-- -------------------------------------------------------------------------------------
-- Q1: Taxa de conversão por funil (sessão -> busca -> reserva), segmentada por país e dispositivo
-- -------------------------------------------------------------------------------------
-- Pergunta de Negócio: Qual a eficiência de conversão ao longo do funil para cada geografia e device?
-- Definição: Proporção de sessões que atingem busca e posterior reserva confirmada/concluída.
-- Premissas: Expurgo de crawlers/bots (is_bot = FALSE); reservas canceladas/pendentes não contam como conversão.
-- Saída: sql/q1_funnel_conversion.csv

WITH confirmed_bookings AS (
    SELECT DISTINCT session_id
    FROM fct_bookings
    WHERE booking_status IN ('confirmed', 'completed')
),
funnel AS (
    SELECT
        s.country,
        s.device,
        COUNT(DISTINCT s.session_id) AS total_sessions,
        COUNT(DISTINCT CASE WHEN s.has_search THEN s.session_id END) AS sessions_with_search,
        COUNT(DISTINCT cb.session_id) AS sessions_with_booking
    FROM fct_sessions s
    LEFT JOIN confirmed_bookings cb
        ON s.session_id = cb.session_id
    WHERE s.is_bot = FALSE
    GROUP BY s.country, s.device
)
SELECT
    country,
    device,
    total_sessions,
    sessions_with_search,
    sessions_with_booking,
    ROUND(sessions_with_search * 100.0 / NULLIF(total_sessions, 0), 2) AS pct_session_to_search,
    ROUND(sessions_with_booking * 100.0 / NULLIF(sessions_with_search, 0), 2) AS pct_search_to_booking,
    ROUND(sessions_with_booking * 100.0 / NULLIF(total_sessions, 0), 2) AS pct_session_to_booking
FROM funnel
ORDER BY country, device;


-- -------------------------------------------------------------------------------------
-- Q2: Top 10 parceiros por receita nos últimos 90 dias (01/01/2025 a 31/03/2025)
-- -------------------------------------------------------------------------------------
-- Pergunta de Negócio: Quais locadoras parceiras lideram o volume financeiro recente da plataforma?
-- Definição: Soma do valor bruto (total_amount) para reservas confirmadas ou concluídas no trimestre móvel.
-- Premissas/Limitações: Valores agregados na moeda original transacionada (multi-moeda). Moedas incluídas
-- reportadas para auditoria analítica transparente.
-- Saída: sql/q2_top_partners.csv

WITH revenue_90d AS (
    SELECT
        fb.partner_id,
        dp.partner_name,
        dp.tier,
        dp.country AS partner_country,
        ROUND(SUM(fb.total_amount), 2) AS total_revenue,
        COUNT(fb.booking_id) AS total_bookings,
        ROUND(AVG(fb.total_amount), 2) AS avg_ticket,
        STRING_AGG(DISTINCT fb.currency, ', ' ORDER BY fb.currency) AS currencies_included
    FROM fct_bookings fb
    INNER JOIN dim_partners dp 
        ON fb.partner_id = dp.partner_id
    WHERE fb.booked_at >= CAST('2025-01-01 00:00:00' AS TIMESTAMP)
      AND fb.booking_status IN ('confirmed', 'completed')
      AND fb.total_amount IS NOT NULL
    GROUP BY fb.partner_id, dp.partner_name, dp.tier, dp.country
)
SELECT *
FROM revenue_90d
ORDER BY total_revenue DESC
LIMIT 10;


-- -------------------------------------------------------------------------------------
-- Q3: LTV por cohort de primeiro acesso (mês da primeira sessão)
-- -------------------------------------------------------------------------------------
-- Pergunta de Negócio: Como evolui o valor de vida útil (LTV) e a propensão à conversão dos usuários ao longo do tempo?
-- Definição: LTV = receita total gerada pela coorte dividida pelo total de usuários da coorte.
-- Premissas: Coorte definida pelo mês do primeiro acesso (started_at); expurgo de tráfego robótico e usuários anônimos.
-- Saída: sql/q3_ltv_cohort.csv

WITH user_cohorts AS (
    SELECT
        user_id,
        DATE_TRUNC('month', MIN(started_at))::DATE AS cohort_month
    FROM fct_sessions
    WHERE user_type = 'registered'
      AND is_bot = FALSE
    GROUP BY user_id
),
user_revenue AS (
    SELECT
        user_id,
        ROUND(SUM(total_amount), 2) AS user_revenue,
        COUNT(booking_id) AS user_bookings
    FROM fct_bookings
    WHERE user_type = 'registered'
      AND booking_status IN ('confirmed', 'completed')
      AND total_amount IS NOT NULL
    GROUP BY user_id
)
SELECT
    uc.cohort_month,
    COUNT(DISTINCT uc.user_id) AS cohort_users,
    COUNT(DISTINCT ur.user_id) AS users_with_booking,
    COALESCE(ROUND(SUM(ur.user_revenue), 2), 0.0) AS total_revenue,
    COALESCE(SUM(ur.user_bookings), 0) AS total_bookings,
    ROUND(COALESCE(SUM(ur.user_revenue), 0) / NULLIF(COUNT(DISTINCT uc.user_id), 0), 2) AS ltv_per_user,
    ROUND(COALESCE(SUM(ur.user_revenue), 0) / NULLIF(COUNT(DISTINCT ur.user_id), 0), 2) AS ltv_per_converted_user,
    ROUND(COUNT(DISTINCT ur.user_id) * 100.0 / NULLIF(COUNT(DISTINCT uc.user_id), 0), 2) AS pct_converted
FROM user_cohorts uc
LEFT JOIN user_revenue ur 
    ON uc.user_id = ur.user_id
GROUP BY uc.cohort_month
ORDER BY uc.cohort_month;


-- -------------------------------------------------------------------------------------
-- Q4: Detecção de sessões suspeitas de bot (>50 buscas em janela móvel de 5 minutos)
-- -------------------------------------------------------------------------------------
-- Pergunta de Negócio: Quais sessões executaram volume anômalo de consultas em curtos intervalos, indicando scrapers?
-- Definição: Sessões com pico de buscas superior a 50 em janela deslizante de 5 minutos via window function RANGE INTERVAL.
-- Premissas: Avaliação de todo o tráfego de buscas em staging sem exclusão de bots para identificar falhas de rotulagem prévia.
-- Saída: sql/q4_bot_sessions.csv

WITH search_windowed AS (
    SELECT
        search_id,
        session_id,
        searched_at,
        COUNT(*) OVER (
            PARTITION BY session_id
            ORDER BY searched_at
            RANGE BETWEEN INTERVAL 5 MINUTE PRECEDING AND CURRENT ROW
        ) AS searches_in_5min_window
    FROM stg_rentcars__searches
),
suspicious_sessions AS (
    SELECT 
        session_id,
        MAX(searches_in_5min_window) AS max_searches_in_5min,
        COUNT(DISTINCT search_id) AS total_searches_in_session
    FROM search_windowed
    GROUP BY session_id
    HAVING MAX(searches_in_5min_window) > 50
)
SELECT 
    ss.session_id,
    fs.user_id,
    fs.started_at,
    fs.device,
    fs.country,
    fs.is_bot AS already_flagged_bot,
    ss.max_searches_in_5min,
    ss.total_searches_in_session
FROM suspicious_sessions ss
LEFT JOIN fct_sessions fs 
    ON ss.session_id = fs.session_id
ORDER BY ss.max_searches_in_5min DESC;


-- -------------------------------------------------------------------------------------
-- Q5: Taxa de cancelamento por parceiro e detecção estatística de outliers (> 2σ)
-- -------------------------------------------------------------------------------------
-- Pergunta de Negócio: Quais parceiros apresentam taxas de cancelamento fora da normalidade operacional (>2 desvios padrão)?
-- Definição: cancellation_rate = cancelamentos / total de reservas. Detecção via Z-Score populacional (STDDEV_POP).
-- Premissas: Filtro defensivo de volume mínimo (>= 5 reservas) para confiabilidade estatística da amostra.
-- Saída: sql/q5_cancellation_outliers.csv

WITH partner_cancellation AS (
    SELECT
        fb.partner_id,
        dp.partner_name,
        dp.tier,
        COUNT(fb.booking_id) AS total_bookings,
        COUNT(CASE WHEN fb.is_cancelled THEN 1 END) AS cancelled_bookings,
        COUNT(CASE WHEN fb.booking_status IN ('confirmed', 'completed') AND NOT fb.is_cancelled THEN 1 END) AS active_confirmed_bookings,
        ROUND(
            COUNT(CASE WHEN fb.is_cancelled THEN 1 END) * 100.0
            / NULLIF(COUNT(fb.booking_id), 0)
        , 2) AS cancellation_rate
    FROM fct_bookings fb
    INNER JOIN dim_partners dp 
        ON fb.partner_id = dp.partner_id
    GROUP BY fb.partner_id, dp.partner_name, dp.tier
    HAVING COUNT(fb.booking_id) >= 5
),
stats AS (
    SELECT
        ROUND(AVG(cancellation_rate), 2) AS global_avg_rate,
        ROUND(STDDEV_POP(cancellation_rate), 2) AS global_stddev_rate
    FROM partner_cancellation
)
SELECT
    pc.partner_id,
    pc.partner_name,
    pc.tier,
    pc.total_bookings,
    pc.cancelled_bookings,
    pc.active_confirmed_bookings,
    pc.cancellation_rate,
    s.global_avg_rate,
    s.global_stddev_rate,
    ROUND((pc.cancellation_rate - s.global_avg_rate) / NULLIF(s.global_stddev_rate, 0), 2) AS z_score,
    CASE
        WHEN (pc.cancellation_rate - s.global_avg_rate) / NULLIF(s.global_stddev_rate, 0) > 2.0 THEN 'OUTLIER'
        ELSE 'NORMAL'
    END AS outlier_flag
FROM partner_cancellation pc
CROSS JOIN stats s
ORDER BY z_score DESC;
