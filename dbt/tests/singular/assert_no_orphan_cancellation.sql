{{ config(
    severity = 'error'
) }}

-- Regra de negócio (C1): Todo cancelamento deve referenciar uma reserva existente.
-- Não devem existir cancelamentos órfãos.
SELECT 
    c.cancellation_id,
    c.booking_id,
    c.cancelled_at
FROM {{ ref('stg_rentcars__cancellations') }} c
LEFT JOIN {{ ref('stg_rentcars__bookings') }} b 
    ON c.booking_id = b.booking_id
WHERE b.booking_id IS NULL
