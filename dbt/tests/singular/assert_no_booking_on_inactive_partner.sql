{{ config(
    severity = 'warn'
) }}

-- Regra de negócio: Apenas parceiros com status = 'active' devem receber reservas.
-- Retorna registros de reservas confirmadas ou concluídas vinculadas a parceiros inativos.
SELECT 
    b.booking_id,
    b.partner_id,
    b.booked_at,
    b.booking_status,
    p.status AS partner_status
FROM {{ ref('fct_bookings') }} b
JOIN {{ ref('dim_partners') }} p 
    ON b.partner_id = p.partner_id
WHERE p.is_active = FALSE
  AND b.booking_status IN ('confirmed', 'completed')
