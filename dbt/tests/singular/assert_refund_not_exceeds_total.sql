{{ config(
    severity = 'warn'
) }}

-- Regra de negócio (C3): O valor de reembolso não deve ser superior ao valor total da reserva.
-- Retorna os casos onde refund_amount > total_amount para auditoria financeira.
SELECT 
    booking_id,
    total_amount,
    refund_amount,
    (refund_amount - total_amount) AS excess_refund
FROM {{ ref('fct_bookings') }}
WHERE is_cancelled = TRUE
  AND refund_amount > total_amount
