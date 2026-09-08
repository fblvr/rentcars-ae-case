WITH source_partners AS (
    SELECT
        CAST(partner_id AS VARCHAR) AS partner_id,
        TRIM(CAST(partner_name AS VARCHAR)) AS partner_name,
        UPPER(TRIM(CAST(country AS VARCHAR))) AS country,
        LOWER(TRIM(CAST(tier AS VARCHAR))) AS tier,
        LOWER(TRIM(CAST(status AS VARCHAR))) AS status,
        CAST(commission_rate AS DOUBLE) AS commission_rate,
        CAST(created_at AS TIMESTAMP) AS created_at,
        CAST(updated_at AS TIMESTAMP) AS updated_at,
        {{ hash_email('contact_email') }} AS contact_email_hash,
        ROW_NUMBER() OVER (
            PARTITION BY partner_id
            ORDER BY CAST(updated_at AS TIMESTAMP) DESC NULLS LAST, CAST(created_at AS TIMESTAMP) DESC
        ) AS row_num
    FROM {{ source('rentcars_raw', 'raw_partners') }}
),
deduplicated_partners AS (
    SELECT
        partner_id,
        partner_name,
        country,
        tier,
        status,
        commission_rate,
        created_at,
        updated_at,
        contact_email_hash
    FROM source_partners
    WHERE row_num = 1
)
SELECT * FROM deduplicated_partners
