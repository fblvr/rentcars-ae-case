{{ config(
    severity = 'warn'
) }}

-- Regra de negócio (X4): Reservas com registro na tabela de cancelamento devem apresentar status 'cancelled' na reserva.
-- Retorna divergências cadastrais entre status transacional e log de cancelamento.
SELECT 
    b.booking_id,
    b.booking_status,
    c.cancellation_id,
    c.cancelled_at
FROM {{ ref('stg_rentcars__bookings') }} b
INNER JOIN {{ ref('stg_rentcars__cancellations') }} c
    ON b.booking_id = c.booking_id
WHERE b.booking_status != 'cancelled'
