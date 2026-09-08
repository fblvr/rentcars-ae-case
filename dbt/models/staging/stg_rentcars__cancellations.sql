WITH source_cancellations AS (
    SELECT
        CAST(cancellation_id AS VARCHAR) AS cancellation_id,
        CAST(booking_id AS VARCHAR) AS booking_id,
        CAST(cancelled_at AS TIMESTAMP) AS cancelled_at,
        LOWER(TRIM(CAST(reason AS VARCHAR))) AS cancellation_reason,
        LOWER(TRIM(CAST(cancelled_by AS VARCHAR))) AS cancelled_by,
        CAST(refund_amount AS DOUBLE) AS refund_amount,
        LOWER(TRIM(CAST(refund_status AS VARCHAR))) AS refund_status,
        CAST(days_before_pickup AS INTEGER) AS days_before_pickup,
        CASE 
            WHEN CAST(days_before_pickup AS INTEGER) < 0 THEN TRUE 
            ELSE FALSE 
        END AS is_late_cancellation,
        ROW_NUMBER() OVER (
            PARTITION BY cancellation_id
            ORDER BY CAST(cancelled_at AS TIMESTAMP) DESC
        ) AS row_num
    FROM {{ source('rentcars_raw', 'raw_cancellations') }}
),
deduplicated_cancellations AS (
    SELECT
        cancellation_id,
        booking_id,
        cancelled_at,
        cancellation_reason,
        cancelled_by,
        refund_amount,
        refund_status,
        days_before_pickup,
        is_late_cancellation
    FROM source_cancellations
    WHERE row_num = 1
)
SELECT * FROM deduplicated_cancellations
