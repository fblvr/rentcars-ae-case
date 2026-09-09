WITH source_sessions AS (
    SELECT
        CAST(session_id AS VARCHAR) AS session_id,
        COALESCE(CAST(user_id AS VARCHAR), 'ANONYMOUS_VISITOR') AS user_id,
        CASE 
            WHEN user_id IS NULL OR TRIM(CAST(user_id AS VARCHAR)) = '' THEN 'visitor'
            ELSE 'registered'
        END AS user_type,
        CAST(started_at AS TIMESTAMP) AS started_at,
        CAST(ended_at AS TIMESTAMP) AS ended_at,
        LOWER(TRIM(CAST(channel AS VARCHAR))) AS channel,
        LOWER(TRIM(CAST(device AS VARCHAR))) AS device,
        UPPER(TRIM(CAST(country AS VARCHAR))) AS country,
        CAST(page_views AS INTEGER) AS page_views,
        LOWER(TRIM(CAST(utm_source AS VARCHAR))) AS utm_source,
        LOWER(TRIM(CAST(utm_campaign AS VARCHAR))) AS utm_campaign,
        COALESCE(CAST(is_bot AS BOOLEAN), FALSE) AS is_bot,
        DATE_DIFF('minute', CAST(started_at AS TIMESTAMP), CAST(ended_at AS TIMESTAMP)) AS session_duration_minutes,
        CASE 
            WHEN CAST(ended_at AS TIMESTAMP) < CAST(started_at AS TIMESTAMP) THEN TRUE 
            ELSE FALSE 
        END AS is_invalid_time_range,
        ROW_NUMBER() OVER (
            PARTITION BY session_id
            ORDER BY CAST(started_at AS TIMESTAMP) DESC
        ) AS row_num
    FROM {{ source('rentcars_raw', 'raw_sessions') }}
),
deduplicated_sessions AS (
    SELECT
        session_id,
        user_id,
        user_type,
        started_at,
        ended_at,
        channel,
        device,
        country,
        page_views,
        utm_source,
        utm_campaign,
        is_bot,
        session_duration_minutes,
        is_invalid_time_range
    FROM source_sessions
    WHERE row_num = 1
)
SELECT * FROM deduplicated_sessions
