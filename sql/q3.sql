-- Q3: LTV por cohort de primeiro acesso (visita)
-- Definição: LTV = receita total acumulada / total de usuários do cohort
-- Premissas: Cohort baseado no mês da primeira sessão do usuário (user_id IS NOT NULL, is_bot = FALSE); receita computa status confirmed ou completed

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
