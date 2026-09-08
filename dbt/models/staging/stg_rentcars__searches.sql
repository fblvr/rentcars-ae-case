WITH source_searches AS (
    SELECT
        CAST(search_id AS VARCHAR) AS search_id,
        CAST(session_id AS VARCHAR) AS session_id,
        CAST(searched_at AS TIMESTAMP) AS searched_at,
        {{ clean_location('pickup_location') }} AS pickup_location,
        {{ clean_location('dropoff_location') }} AS dropoff_location,
        CAST(pickup_date AS DATE) AS pickup_date,
        CAST(dropoff_date AS DATE) AS dropoff_date,
        LOWER(TRIM(CAST(car_category AS VARCHAR))) AS car_category,
        CAST(num_results AS INTEGER) AS num_results,
        CAST(partner_id_clicked AS VARCHAR) AS partner_id_clicked,
        CAST(price_shown AS DOUBLE) AS price_shown,
        CASE 
            WHEN dropoff_location IS NOT NULL AND {{ clean_location('dropoff_location') }} != {{ clean_location('pickup_location') }} 
            THEN TRUE 
            ELSE FALSE 
        END AS is_one_way,
        DATE_DIFF('day', CAST(pickup_date AS DATE), CAST(dropoff_date AS DATE)) AS rental_days,
        CASE 
            WHEN CAST(dropoff_date AS DATE) < CAST(pickup_date AS DATE) THEN TRUE 
            ELSE FALSE 
        END AS is_invalid_date_range,
        ROW_NUMBER() OVER (
            PARTITION BY search_id
            ORDER BY CAST(searched_at AS TIMESTAMP) DESC
        ) AS row_num
    FROM {{ source('rentcars_raw', 'raw_searches') }}
),
deduplicated_searches AS (
    SELECT
        search_id,
        session_id,
        searched_at,
        pickup_location,
        dropoff_location,
        pickup_date,
        dropoff_date,
        car_category,
        num_results,
        partner_id_clicked,
        price_shown,
        is_one_way,
        rental_days,
        is_invalid_date_range
    FROM source_searches
    WHERE row_num = 1
)
SELECT * FROM deduplicated_searches
