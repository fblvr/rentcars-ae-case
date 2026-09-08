"""Data loader module for Rentcars Analytics Dashboard."""

import os
from typing import Optional, List
import duckdb
import pandas as pd


def get_db_path() -> str:
    """Resolve database path relative to repo root."""
    curr = os.path.abspath(os.path.dirname(__file__))
    root = os.path.dirname(curr)
    candidate = os.path.join(root, "dbt", "rentcars.duckdb")
    if os.path.exists(candidate):
        return candidate
    local_candidate = os.path.join(root, "rentcars.duckdb")
    if os.path.exists(local_candidate):
        return local_candidate
    return candidate


def get_connection(db_path: Optional[str] = None) -> duckdb.DuckDBPyConnection:
    """Connect to DuckDB in read-only mode."""
    path = db_path or get_db_path()
    if not os.path.exists(path):
        raise FileNotFoundError(f"DuckDB database not found at {path}")
    return duckdb.connect(path, read_only=True)


def load_kpi_summary(con: duckdb.DuckDBPyConnection, currency: Optional[str] = None) -> dict:
    """Calculate high-level executive KPIs."""
    curr_filter = f"AND currency = '{currency}'" if currency and currency != "Todas" else ""
    
    # Bookings & GMV
    query_bkg = f"""
    SELECT 
        COUNT(*) AS total_bookings,
        ROUND(COALESCE(SUM(total_amount), 0), 2) AS total_gmv,
        ROUND(AVG(total_amount), 2) AS avg_ticket,
        ROUND(COUNT(CASE WHEN is_cancelled THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0), 2) AS cancellation_rate
    FROM fct_bookings
    WHERE booking_status IN ('confirmed', 'completed')
    {curr_filter};
    """
    bkg_res = con.execute(query_bkg).fetchone()
    
    # Conversion rate
    query_conv = """
    WITH valid_sessions AS (
        SELECT session_id, has_booking
        FROM fct_sessions
        WHERE is_bot = FALSE
    )
    SELECT 
        COUNT(*) AS total_sessions,
        ROUND(COUNT(CASE WHEN has_booking THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0), 2) AS conversion_rate
    FROM valid_sessions;
    """
    conv_res = con.execute(query_conv).fetchone()
    
    return {
        "total_bookings": bkg_res[0] or 0,
        "total_gmv": bkg_res[1] or 0.0,
        "avg_ticket": bkg_res[2] or 0.0,
        "cancellation_rate": bkg_res[3] or 0.0,
        "total_sessions": conv_res[0] or 0,
        "conversion_rate": conv_res[1] or 0.0,
    }


def load_temporal_data(con: duckdb.DuckDBPyConnection, currency: Optional[str] = None) -> pd.DataFrame:
    """Monthly bookings and revenue time-series."""
    curr_filter = f"AND currency = '{currency}'" if currency and currency != "Todas" else ""
    query = f"""
    SELECT 
        STRFTIME(booked_at, '%Y-%m') AS month,
        currency,
        COUNT(booking_id) AS booking_count,
        ROUND(SUM(total_amount), 2) AS total_revenue
    FROM fct_bookings
    WHERE booking_status IN ('confirmed', 'completed')
      AND total_amount IS NOT NULL
      {curr_filter}
    GROUP BY 1, 2
    ORDER BY 1 ASC, 2 ASC;
    """
    return con.execute(query).fetchdf()


def load_funnel_data(
    con: duckdb.DuckDBPyConnection, 
    countries: Optional[List[str]] = None, 
    devices: Optional[List[str]] = None
) -> pd.DataFrame:
    """Funnel conversion data aggregated across stages."""
    filters = ["s.is_bot = FALSE"]
    if countries:
        c_str = ", ".join(f"'{c}'" for c in countries)
        filters.append(f"s.country IN ({c_str})")
    if devices:
        d_str = ", ".join(f"'{d}'" for d in devices)
        filters.append(f"s.device IN ({d_str})")
    
    where_clause = "WHERE " + " AND ".join(filters) if filters else ""

    query = f"""
    WITH confirmed_bookings AS (
        SELECT DISTINCT session_id
        FROM fct_bookings
        WHERE booking_status IN ('confirmed', 'completed')
    )
    SELECT
        s.country,
        s.device,
        COUNT(DISTINCT s.session_id) AS total_sessions,
        COUNT(DISTINCT CASE WHEN s.has_search THEN s.session_id END) AS sessions_with_search,
        COUNT(DISTINCT cb.session_id) AS sessions_with_booking
    FROM fct_sessions s
    LEFT JOIN confirmed_bookings cb ON s.session_id = cb.session_id
    {where_clause}
    GROUP BY s.country, s.device
    ORDER BY s.country, s.device;
    """
    return con.execute(query).fetchdf()


def load_cancellation_data(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Cancellation breakdown by reason, actor and timing."""
    query = """
    SELECT 
        COALESCE(cancellation_reason, 'nao_informado') AS reason,
        COALESCE(cancelled_by, 'desconhecido') AS cancelled_by,
        days_before_pickup,
        is_late_cancellation,
        COUNT(*) AS cancel_count,
        ROUND(COALESCE(SUM(refund_amount), 0), 2) AS total_refund_amount
    FROM fct_bookings
    WHERE is_cancelled = TRUE
    GROUP BY 1, 2, 3, 4;
    """
    return con.execute(query).fetchdf()


def load_partner_performance(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Partner operational performance, revenue and cancellation Z-Score."""
    query = """
    WITH partner_metrics AS (
        SELECT
            fb.partner_id,
            dp.partner_name,
            COALESCE(dp.tier, 'unranked') AS tier,
            COUNT(fb.booking_id) AS total_bookings,
            COUNT(CASE WHEN fb.is_cancelled THEN 1 END) AS cancelled_bookings,
            ROUND(SUM(fb.total_amount), 2) AS total_revenue,
            ROUND(
                COUNT(CASE WHEN fb.is_cancelled THEN 1 END) * 100.0
                / NULLIF(COUNT(fb.booking_id), 0)
            , 2) AS cancellation_rate
        FROM fct_bookings fb
        INNER JOIN dim_partners dp ON fb.partner_id = dp.partner_id
        GROUP BY fb.partner_id, dp.partner_name, dp.tier
        HAVING COUNT(fb.booking_id) >= 5
    ),
    stats AS (
        SELECT
            ROUND(AVG(cancellation_rate), 2) AS avg_cancellation_rate,
            ROUND(STDDEV_POP(cancellation_rate), 2) AS stddev_rate
        FROM partner_metrics
    )
    SELECT
        pm.*,
        s.avg_cancellation_rate,
        s.stddev_rate,
        ROUND((pm.cancellation_rate - s.avg_cancellation_rate) / NULLIF(s.stddev_rate, 0), 2) AS z_score,
        CASE 
            WHEN (pm.cancellation_rate - s.avg_cancellation_rate) / NULLIF(s.stddev_rate, 0) > 2.0 THEN 'OUTLIER'
            ELSE 'NORMAL'
        END AS outlier_flag
    FROM partner_metrics pm
    CROSS JOIN stats s
    ORDER BY total_revenue DESC;
    """
    return con.execute(query).fetchdf()


def load_cohort_data(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """LTV cohort acquisition analysis."""
    query = """
    WITH user_cohorts AS (
        SELECT
            user_id,
            DATE_TRUNC('month', MIN(started_at))::DATE AS cohort_month
        FROM fct_sessions
        WHERE user_id IS NOT NULL
          AND is_bot = FALSE
        GROUP BY user_id
    ),
    user_revenue AS (
        SELECT
            user_id,
            ROUND(SUM(total_amount), 2) AS user_revenue,
            COUNT(booking_id) AS user_bookings
        FROM fct_bookings
        WHERE user_id IS NOT NULL
          AND booking_status IN ('confirmed', 'completed')
          AND total_amount IS NOT NULL
        GROUP BY user_id
    )
    SELECT
        STRFTIME(uc.cohort_month, '%Y-%m') AS cohort_month,
        COUNT(DISTINCT uc.user_id) AS cohort_users,
        COUNT(DISTINCT ur.user_id) AS users_with_booking,
        COALESCE(ROUND(SUM(ur.user_revenue), 2), 0.0) AS total_revenue,
        ROUND(COALESCE(SUM(ur.user_revenue), 0) / NULLIF(COUNT(DISTINCT uc.user_id), 0), 2) AS ltv_per_user,
        ROUND(COUNT(DISTINCT ur.user_id) * 100.0 / NULLIF(COUNT(DISTINCT uc.user_id), 0), 2) AS pct_converted
    FROM user_cohorts uc
    LEFT JOIN user_revenue ur ON uc.user_id = ur.user_id
    GROUP BY uc.cohort_month
    ORDER BY uc.cohort_month;
    """
    return con.execute(query).fetchdf()


def load_geo_data(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Geographic breakdown of volume and conversion efficiency."""
    query = """
    WITH confirmed_bookings AS (
        SELECT DISTINCT session_id
        FROM fct_bookings
        WHERE booking_status IN ('confirmed', 'completed')
    )
    SELECT
        s.country,
        COUNT(DISTINCT s.session_id) AS total_sessions,
        COUNT(DISTINCT cb.session_id) AS total_bookings,
        ROUND(COUNT(DISTINCT cb.session_id) * 100.0 / NULLIF(COUNT(DISTINCT s.session_id), 0), 2) AS conversion_rate
    FROM fct_sessions s
    LEFT JOIN confirmed_bookings cb ON s.session_id = cb.session_id
    WHERE s.is_bot = FALSE
    GROUP BY s.country
    ORDER BY total_sessions DESC;
    """
    return con.execute(query).fetchdf()
