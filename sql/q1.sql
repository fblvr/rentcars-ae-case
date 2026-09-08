-- Q1: Taxa de conversão por funil (sessão -> busca -> reserva), segmentada por país e dispositivo
-- Definição: Proporção de sessões que resultam em ao menos uma reserva confirmada/concluída
-- Premissas: Expurgo de crawlers/bots (is_bot = FALSE); reservas canceladas/pendentes não contam como conversão final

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
