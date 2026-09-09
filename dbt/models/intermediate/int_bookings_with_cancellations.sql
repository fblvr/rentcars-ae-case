WITH bookings AS (
    SELECT * FROM {{ ref('stg_rentcars__bookings') }}
),
cancellations AS (
    SELECT
        cancellation_id,
        booking_id,
        cancelled_at,
        cancellation_reason,
        cancelled_by,
        refund_amount,
        refund_status,
        days_before_pickup,
        is_late_cancellation,
        ROW_NUMBER() OVER (
            PARTITION BY booking_id
            ORDER BY cancelled_at DESC
        ) AS rn
    FROM {{ ref('stg_rentcars__cancellations') }}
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
    FROM cancellations
    WHERE rn = 1
),
joined AS (
    SELECT
        b.booking_id,
        b.session_id,
        b.user_id,
        b.user_type,
        b.partner_id,
        b.booked_at,
        b.pickup_date,
        b.dropoff_date,
        b.pickup_location,
        b.car_category,
        b.daily_rate,
        b.total_amount,
        b.currency,
        b.booking_status,
        b.payment_method,
        b.rental_days,
        b.is_invalid_date_range,
        c.cancellation_id,
        c.cancelled_at,
        c.cancellation_reason,
        c.cancelled_by,
        c.refund_amount,
        c.refund_status,
        c.days_before_pickup,
        c.is_late_cancellation,
        CASE 
            WHEN c.cancellation_id IS NOT NULL OR b.booking_status = 'cancelled' THEN TRUE 
            ELSE FALSE 
        END AS is_cancelled
    FROM bookings b
    LEFT JOIN deduplicated_cancellations c
        ON b.booking_id = c.booking_id
)
SELECT * FROM joined
