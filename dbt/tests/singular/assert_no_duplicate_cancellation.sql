{{ config(
    severity = 'error'
) }}

-- Regra de negócio (C4): Não deve haver mais de 1 cancelamento associado à mesma reserva na camada fato.
-- Previne duplicações e fan-outs analíticos.
SELECT 
    booking_id,
    COUNT(*) AS total_records
FROM {{ ref('fct_bookings') }}
WHERE is_cancelled = TRUE
GROUP BY booking_id
HAVING COUNT(*) > 1
