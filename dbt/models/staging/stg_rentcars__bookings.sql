WITH source_bookings AS (
    SELECT
        CAST(booking_id AS VARCHAR) AS booking_id,
        CAST(session_id AS VARCHAR) AS session_id,
        COALESCE(CAST(user_id AS VARCHAR), 'ANONYMOUS_VISITOR') AS user_id,
        CASE 
            WHEN user_id IS NULL OR TRIM(CAST(user_id AS VARCHAR)) = '' THEN 'visitor'
            ELSE 'registered'
        END AS user_type,
        CAST(partner_id AS VARCHAR) AS partner_id,
        CAST(booked_at AS TIMESTAMP) AS booked_at,
        CAST(pickup_date AS DATE) AS pickup_date,
        CAST(dropoff_date AS DATE) AS dropoff_date,
        {{ clean_location('pickup_location') }} AS pickup_location,
        LOWER(TRIM(CAST(car_category AS VARCHAR))) AS car_category,
        CAST(daily_rate AS DOUBLE) AS daily_rate,
        CAST(total_amount AS DOUBLE) AS total_amount,
        UPPER(TRIM(CAST(currency AS VARCHAR))) AS currency,
        LOWER(TRIM(CAST(status AS VARCHAR))) AS booking_status,
        LOWER(TRIM(CAST(payment_method AS VARCHAR))) AS payment_method,
        DATE_DIFF('day', CAST(pickup_date AS DATE), CAST(dropoff_date AS DATE)) AS rental_days,
        CASE 
            WHEN CAST(dropoff_date AS DATE) < CAST(pickup_date AS DATE) THEN TRUE 
            ELSE FALSE 
        END AS is_invalid_date_range,
        ROW_NUMBER() OVER (
            PARTITION BY booking_id
            ORDER BY CAST(booked_at AS TIMESTAMP) DESC
        ) AS row_num
    FROM {{ source('rentcars_raw', 'raw_bookings') }}
),
deduplicated_bookings AS (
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
        is_invalid_date_range
    FROM source_bookings
    WHERE row_num = 1
)
SELECT * FROM deduplicated_bookings
