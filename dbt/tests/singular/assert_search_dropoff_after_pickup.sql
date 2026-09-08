{{ config(
    severity = 'warn'
) }}

-- Regra de negócio (SR1): Em buscas de veículos, a data de devolução (dropoff) deve ser igual ou posterior à retirada (pickup).
-- Retorna buscas com anomalia temporal detectada no dataset bruto.
SELECT 
    search_id,
    session_id,
    searched_at,
    pickup_date,
    dropoff_date
FROM {{ ref('stg_rentcars__searches') }}
WHERE dropoff_date < pickup_date
