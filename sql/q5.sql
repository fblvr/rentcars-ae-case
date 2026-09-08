-- Q5: Taxa de cancelamento por parceiro com detecção estatística de outliers (> 2 desvios padrão)
-- Definição: Taxa de cancelamento = reservas canceladas / total de reservas por locadora parceira
-- Premissas: Uso do desvio padrão populacional (STDDEV_POP); corte de outliers estatísticos em Z-Score > 2.0; mínimo de 5 reservas

WITH partner_cancellation AS (
    SELECT
        fb.partner_id,
        dp.partner_name,
        dp.tier,
        COUNT(fb.booking_id) AS total_bookings,
        COUNT(CASE WHEN fb.is_cancelled THEN 1 END) AS cancelled_bookings,
        COUNT(CASE WHEN fb.booking_status IN ('confirmed', 'completed') AND NOT fb.is_cancelled THEN 1 END) AS active_confirmed_bookings,
        ROUND(
            COUNT(CASE WHEN fb.is_cancelled THEN 1 END) * 100.0
            / NULLIF(COUNT(fb.booking_id), 0)
        , 2) AS cancellation_rate
    FROM fct_bookings fb
    INNER JOIN dim_partners dp 
        ON fb.partner_id = dp.partner_id
    GROUP BY fb.partner_id, dp.partner_name, dp.tier
    HAVING COUNT(fb.booking_id) >= 5
),
stats AS (
    SELECT
        ROUND(AVG(cancellation_rate), 2) AS global_avg_rate,
        ROUND(STDDEV_POP(cancellation_rate), 2) AS global_stddev_rate
    FROM partner_cancellation
)
SELECT
    pc.partner_id,
    pc.partner_name,
    pc.tier,
    pc.total_bookings,
    pc.cancelled_bookings,
    pc.active_confirmed_bookings,
    pc.cancellation_rate,
    s.global_avg_rate,
    s.global_stddev_rate,
    ROUND((pc.cancellation_rate - s.global_avg_rate) / NULLIF(s.global_stddev_rate, 0), 2) AS z_score,
    CASE
        WHEN (pc.cancellation_rate - s.global_avg_rate) / NULLIF(s.global_stddev_rate, 0) > 2.0 THEN 'OUTLIER'
        ELSE 'NORMAL'
    END AS outlier_flag
FROM partner_cancellation pc
CROSS JOIN stats s
ORDER BY z_score DESC;
