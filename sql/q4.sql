-- Q4: Detecção de sessões suspeitas de bot (>50 buscas em janela de 5 minutos)
-- Definição: Sessões com pico de mais de 50 buscas em janela móvel de 5 minutos (via RANGE BETWEEN INTERVAL 5 MINUTE)
-- Premissas: Avalia buscas em stg_rentcars__searches sem filtro prévio de bot para revelar scrapers/crawlers não identificados pela flag is_bot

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
