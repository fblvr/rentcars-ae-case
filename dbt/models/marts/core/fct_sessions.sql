{{ config(
    materialized = 'incremental',
    unique_key = 'session_id',
    incremental_strategy = 'delete+insert'
) }}

WITH sessions AS (
    SELECT * 
    FROM {{ ref('stg_rentcars__sessions') }}
    {% if is_incremental() %}
        WHERE started_at > (SELECT MAX(started_at) FROM {{ this }})
    {% endif %}
),
session_searches AS (
    SELECT
        session_id,
        COUNT(search_id) AS search_count
    FROM {{ ref('stg_rentcars__searches') }}
    WHERE session_id IN (SELECT session_id FROM sessions)
    GROUP BY session_id
),
session_bookings AS (
    SELECT
        session_id,
        COUNT(booking_id) AS booking_count
    FROM {{ ref('stg_rentcars__bookings') }}
    WHERE session_id IN (SELECT session_id FROM sessions)
    GROUP BY session_id
),
final AS (
    SELECT
        s.session_id,
        s.user_id,
        s.user_type,
        s.started_at,
        s.ended_at,
        s.session_duration_minutes,
        s.channel,
        s.device,
        s.country,
        s.page_views,
        s.utm_source,
        s.utm_campaign,
        s.is_bot,
        COALESCE(src.search_count, 0) AS search_count,
        COALESCE(bkg.booking_count, 0) AS booking_count,
        CASE WHEN COALESCE(src.search_count, 0) > 0 THEN TRUE ELSE FALSE END AS has_search,
        CASE WHEN COALESCE(bkg.booking_count, 0) > 0 THEN TRUE ELSE FALSE END AS has_booking
    FROM sessions s
    LEFT JOIN session_searches src ON s.session_id = src.session_id
    LEFT JOIN session_bookings bkg ON s.session_id = bkg.session_id
)
SELECT * FROM final
