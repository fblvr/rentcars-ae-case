WITH partners AS (
    SELECT * FROM {{ ref('stg_rentcars__partners') }}
),
transformed AS (
    SELECT
        partner_id,
        partner_name,
        country,
        tier,
        status,
        commission_rate,
        CASE 
            WHEN status = 'active' THEN TRUE 
            ELSE FALSE 
        END AS is_active,
        created_at,
        updated_at
    FROM partners
)
SELECT * FROM transformed
