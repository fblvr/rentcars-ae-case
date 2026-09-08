WITH session_users AS (
    SELECT
        user_id,
        MIN(started_at) AS first_session_at,
        COUNT(DISTINCT session_id) AS total_sessions
    FROM {{ ref('stg_rentcars__sessions') }}
    WHERE user_id IS NOT NULL
    GROUP BY user_id
),
booking_users AS (
    SELECT
        user_id,
        MIN(booked_at) AS first_booking_at,
        COUNT(DISTINCT booking_id) AS total_bookings
    FROM {{ ref('stg_rentcars__bookings') }}
    WHERE user_id IS NOT NULL
    GROUP BY user_id
),
all_users AS (
    SELECT user_id FROM session_users
    UNION
    SELECT user_id FROM booking_users
),
final AS (
    SELECT
        u.user_id,
        s.first_session_at,
        b.first_booking_at,
        LEAST(
            COALESCE(s.first_session_at, b.first_booking_at),
            COALESCE(b.first_booking_at, s.first_session_at)
        ) AS first_seen_at,
        CAST(DATE_TRUNC('month', LEAST(
            COALESCE(s.first_session_at, b.first_booking_at),
            COALESCE(b.first_booking_at, s.first_session_at)
        )) AS DATE) AS cohort_month,
        COALESCE(s.total_sessions, 0) AS total_sessions,
        COALESCE(b.total_bookings, 0) AS total_bookings
    FROM all_users u
    LEFT JOIN session_users s ON u.user_id = s.user_id
    LEFT JOIN booking_users b ON u.user_id = b.user_id
)
SELECT * FROM final
