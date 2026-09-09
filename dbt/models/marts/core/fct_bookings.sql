{{ config(
    materialized = 'incremental',
    unique_key = 'booking_id',
    incremental_strategy = 'delete+insert'
) }}

WITH bookings_enriched AS (
    SELECT * 
    FROM {{ ref('int_bookings_with_cancellations') }}
    {% if is_incremental() %}
        WHERE booked_at > (SELECT MAX(booked_at) FROM {{ this }})
           OR cancelled_at > (SELECT MAX(cancelled_at) FROM {{ this }})
    {% endif %}
),
final AS (
    SELECT
        booking_id,
        session_id,
        user_id,
        user_type,
        partner_id,
        booked_at,
        pickup_date,
        dropoff_date,
        pickup_location,
        car_category,
        daily_rate,
        total_amount,
        currency,
        booking_status,
        payment_method,
        rental_days,
        is_invalid_date_range,
        is_cancelled,
        cancellation_id,
        cancelled_at,
        cancellation_reason,
        cancelled_by,
        refund_amount,
        refund_status,
        days_before_pickup,
        is_late_cancellation
    FROM bookings_enriched
)
SELECT * FROM final
