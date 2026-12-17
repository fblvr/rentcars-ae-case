-- Q2: Top 10 parceiros por receita nos últimos 90 dias (data de corte: 31/03/2025)
-- Definição: Soma de total_amount para reservas com status confirmed ou completed nos últimos 90 dias (booked_at >= 2025-01-01)
-- Premissas/Limitações: Receita expressa na moeda contratual agregada; ausência de tabela cambial documentada; moedas detalhadas em currencies_included

WITH revenue_90d AS (
    SELECT
        fb.partner_id,
        dp.partner_name,
        dp.tier,
        dp.country AS partner_country,
        ROUND(SUM(fb.total_amount), 2) AS total_revenue,
        COUNT(fb.booking_id) AS total_bookings,
        ROUND(AVG(fb.total_amount), 2) AS avg_ticket,
        STRING_AGG(DISTINCT fb.currency, ', ' ORDER BY fb.currency) AS currencies_included
    FROM fct_bookings fb
    INNER JOIN dim_partners dp 
        ON fb.partner_id = dp.partner_id
    WHERE fb.booked_at >= CAST('2025-01-01 00:00:00' AS TIMESTAMP)
      AND fb.booking_status IN ('confirmed', 'completed')
      AND fb.total_amount IS NOT NULL
    GROUP BY fb.partner_id, dp.partner_name, dp.tier, dp.country
)
SELECT *
FROM revenue_90d
ORDER BY total_revenue DESC
LIMIT 10;
