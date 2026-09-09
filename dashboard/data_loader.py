"""Data loader module for Rentcars Analytics Dashboard with dynamic cross-filtering and multi-currency support."""

import os
from typing import Optional, List, Tuple
import duckdb
import pandas as pd


EXCHANGE_RATES_TO_BRL = {
    "BRL": 1.0,
    "USD": 5.73,
    "ARS": 0.0053,
    "CLP": 0.0060,
    "COP": 0.0013,
}


def get_exchange_rate_sql(currency_col: str = "currency") -> str:
    """Generate SQL CASE statement to convert amount to BRL."""
    return f"""
    CASE {currency_col}
        WHEN 'BRL' THEN 1.0
        WHEN 'USD' THEN 5.73
        WHEN 'ARS' THEN 0.0053
        WHEN 'CLP' THEN 0.0060
        WHEN 'COP' THEN 0.0013
        ELSE 1.0
    END
    """


def get_amount_sql(currency: Optional[str], amount_col: str = "total_amount", curr_col: str = "currency") -> str:
    """Return SQL expression for amount: converted to BRL if multimonetary (Todas), else nominal."""
    if currency and currency != "Todas":
        return f"{amount_col}"
    rate_sql = get_exchange_rate_sql(curr_col)
    return f"({amount_col} * {rate_sql})"


def _build_session_filters(
    countries: Optional[List[str]] = None,
    devices: Optional[List[str]] = None,
    date_range: Optional[Tuple] = None,
    alias: str = "s"
) -> List[str]:
    """Build WHERE clauses for session filtering."""
    clauses = [f"{alias}.is_bot = FALSE"]
    if countries and len(countries) > 0 and len(countries) < 7:
        c_str = ", ".join(f"'{c}'" for c in countries)
        clauses.append(f"{alias}.country IN ({c_str})")
    if devices and len(devices) > 0 and len(devices) < 3:
        d_str = ", ".join(f"'{d}'" for d in devices)
        clauses.append(f"{alias}.device IN ({d_str})")
    if date_range and len(date_range) == 2 and date_range[0] and date_range[1]:
        d_start = str(date_range[0])
        d_end = str(date_range[1])
        clauses.append(f"{alias}.started_at >= '{d_start} 00:00:00'")
        clauses.append(f"{alias}.started_at <= '{d_end} 23:59:59'")
    return clauses


def _build_booking_filters(
    currency: Optional[str] = None,
    countries: Optional[List[str]] = None,
    devices: Optional[List[str]] = None,
    date_range: Optional[Tuple] = None,
    booking_alias: str = "fb",
    session_alias: str = "s"
) -> List[str]:
    """Build WHERE clauses for booking filtering."""
    clauses = []
    if currency and currency != "Todas":
        clauses.append(f"{booking_alias}.currency = '{currency}'")
    if countries and len(countries) > 0 and len(countries) < 7:
        c_str = ", ".join(f"'{c}'" for c in countries)
        clauses.append(f"{session_alias}.country IN ({c_str})")
    if devices and len(devices) > 0 and len(devices) < 3:
        d_str = ", ".join(f"'{d}'" for d in devices)
        clauses.append(f"{session_alias}.device IN ({d_str})")
    if date_range and len(date_range) == 2 and date_range[0] and date_range[1]:
        d_start = str(date_range[0])
        d_end = str(date_range[1])
        clauses.append(f"{booking_alias}.booked_at >= '{d_start} 00:00:00'")
        clauses.append(f"{booking_alias}.booked_at <= '{d_end} 23:59:59'")
    return clauses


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


def load_kpi_summary(
    con: duckdb.DuckDBPyConnection,
    currency: Optional[str] = None,
    countries: Optional[List[str]] = None,
    devices: Optional[List[str]] = None,
    date_range: Optional[Tuple] = None,
) -> dict:
    """Calculate high-level executive KPIs reacting dynamically to all filters."""
    bkg_clauses = [
        "fb.booking_status IN ('confirmed', 'completed')",
        "s.is_bot = FALSE"
    ]
    bkg_clauses.extend(_build_booking_filters(currency, countries, devices, date_range, "fb", "s"))
    bkg_where = "WHERE " + " AND ".join(bkg_clauses)

    amount_calc = get_amount_sql(currency, "fb.total_amount", "fb.currency")

    # Bookings & GMV
    query_bkg = f"""
    SELECT 
        COUNT(fb.booking_id) AS total_bookings,
        ROUND(COALESCE(SUM({amount_calc}), 0), 2) AS total_gmv,
        ROUND(COALESCE(AVG({amount_calc}), 0), 2) AS avg_ticket,
        ROUND(COUNT(CASE WHEN fb.is_cancelled THEN 1 END) * 100.0 / NULLIF(COUNT(fb.booking_id), 0), 2) AS cancellation_rate
    FROM fct_bookings fb
    INNER JOIN fct_sessions s ON fb.session_id = s.session_id
    {bkg_where};
    """
    bkg_res = con.execute(query_bkg).fetchone()

    # Total Sessions (denominator of conversion rate, unaffected by currency)
    sess_clauses = _build_session_filters(countries, devices, date_range, "s")
    sess_where = "WHERE " + " AND ".join(sess_clauses)
    query_sess = f"""
    SELECT COUNT(DISTINCT s.session_id) AS total_sessions
    FROM fct_sessions s
    {sess_where};
    """
    total_sessions = con.execute(query_sess).fetchone()[0] or 0

    # Booked Sessions (numerator of conversion rate, affected by currency if specified)
    query_booked_sess = f"""
    SELECT COUNT(DISTINCT fb.session_id) AS booked_sessions
    FROM fct_bookings fb
    INNER JOIN fct_sessions s ON fb.session_id = s.session_id
    {bkg_where};
    """
    booked_sessions = con.execute(query_booked_sess).fetchone()[0] or 0

    conversion_rate = round((booked_sessions * 100.0 / total_sessions), 2) if total_sessions > 0 else 0.0
    curr_label = f"{currency}" if currency and currency != "Todas" else "R$ (Consolidado)"

    return {
        "total_bookings": bkg_res[0] or 0,
        "total_gmv": bkg_res[1] or 0.0,
        "avg_ticket": bkg_res[2] or 0.0,
        "cancellation_rate": bkg_res[3] or 0.0,
        "total_sessions": total_sessions,
        "conversion_rate": conversion_rate,
        "currency_label": curr_label,
    }


def load_temporal_data(
    con: duckdb.DuckDBPyConnection,
    currency: Optional[str] = None,
    countries: Optional[List[str]] = None,
    devices: Optional[List[str]] = None,
    date_range: Optional[Tuple] = None,
) -> pd.DataFrame:
    """Monthly bookings and revenue time-series reacting to all filters."""
    clauses = [
        "fb.booking_status IN ('confirmed', 'completed')",
        "fb.total_amount IS NOT NULL",
        "s.is_bot = FALSE"
    ]
    clauses.extend(_build_booking_filters(currency, countries, devices, date_range, "fb", "s"))
    where_clause = "WHERE " + " AND ".join(clauses)

    amount_calc = get_amount_sql(currency, "fb.total_amount", "fb.currency")
    curr_col_expr = f"'{currency}'" if currency and currency != "Todas" else "'BRL (Consolidado)'"

    query = f"""
    SELECT 
        STRFTIME(fb.booked_at, '%Y-%m') AS month,
        {curr_col_expr} AS currency,
        COUNT(fb.booking_id) AS booking_count,
        ROUND(SUM({amount_calc}), 2) AS total_revenue
    FROM fct_bookings fb
    INNER JOIN fct_sessions s ON fb.session_id = s.session_id
    {where_clause}
    GROUP BY 1, 2
    ORDER BY 1 ASC;
    """
    return con.execute(query).fetchdf()


def load_funnel_data(
    con: duckdb.DuckDBPyConnection,
    currency: Optional[str] = None,
    countries: Optional[List[str]] = None, 
    devices: Optional[List[str]] = None,
    date_range: Optional[Tuple] = None,
) -> pd.DataFrame:
    """Funnel conversion data aggregated across stages reacting to all filters."""
    bkg_clauses = ["fb.booking_status IN ('confirmed', 'completed')"]
    if currency and currency != "Todas":
        bkg_clauses.append(f"fb.currency = '{currency}'")
    if date_range and len(date_range) == 2 and date_range[0] and date_range[1]:
        d_start = str(date_range[0])
        d_end = str(date_range[1])
        bkg_clauses.append(f"fb.booked_at >= '{d_start} 00:00:00'")
        bkg_clauses.append(f"fb.booked_at <= '{d_end} 23:59:59'")
    bkg_where = "WHERE " + " AND ".join(bkg_clauses)

    sess_clauses = _build_session_filters(countries, devices, date_range, "s")
    sess_where = "WHERE " + " AND ".join(sess_clauses)

    query = f"""
    WITH confirmed_bookings AS (
        SELECT DISTINCT fb.session_id
        FROM fct_bookings fb
        {bkg_where}
    )
    SELECT
        s.country,
        s.device,
        COUNT(DISTINCT s.session_id) AS total_sessions,
        COUNT(DISTINCT CASE WHEN s.has_search THEN s.session_id END) AS sessions_with_search,
        COUNT(DISTINCT cb.session_id) AS sessions_with_booking
    FROM fct_sessions s
    LEFT JOIN confirmed_bookings cb ON s.session_id = cb.session_id
    {sess_where}
    GROUP BY s.country, s.device
    ORDER BY s.country, s.device;
    """
    return con.execute(query).fetchdf()


def load_cancellation_data(
    con: duckdb.DuckDBPyConnection,
    currency: Optional[str] = None,
    countries: Optional[List[str]] = None,
    devices: Optional[List[str]] = None,
    date_range: Optional[Tuple] = None,
) -> pd.DataFrame:
    """Cancellation breakdown by reason, actor and timing reacting to all filters."""
    clauses = ["fb.is_cancelled = TRUE", "s.is_bot = FALSE"]
    clauses.extend(_build_booking_filters(currency, countries, devices, date_range, "fb", "s"))
    where_clause = "WHERE " + " AND ".join(clauses)

    refund_calc = get_amount_sql(currency, "fb.refund_amount", "fb.currency")

    query = f"""
    SELECT 
        COALESCE(fb.cancellation_reason, 'nao_informado') AS reason,
        COALESCE(fb.cancelled_by, 'desconhecido') AS cancelled_by,
        fb.days_before_pickup,
        fb.is_late_cancellation,
        COUNT(*) AS cancel_count,
        ROUND(COALESCE(SUM({refund_calc}), 0), 2) AS total_refund_amount
    FROM fct_bookings fb
    INNER JOIN fct_sessions s ON fb.session_id = s.session_id
    {where_clause}
    GROUP BY 1, 2, 3, 4;
    """
    return con.execute(query).fetchdf()


def load_partner_performance(
    con: duckdb.DuckDBPyConnection,
    currency: Optional[str] = None,
    countries: Optional[List[str]] = None,
    devices: Optional[List[str]] = None,
    date_range: Optional[Tuple] = None,
) -> pd.DataFrame:
    """Partner operational performance, revenue and cancellation Z-Score reacting to filters."""
    has_session_filters = (
        (countries and len(countries) > 0 and len(countries) < 7) or
        (devices and len(devices) > 0 and len(devices) < 3)
    )

    bkg_clauses = []
    if currency and currency != "Todas":
        bkg_clauses.append(f"fb.currency = '{currency}'")
    if date_range and len(date_range) == 2 and date_range[0] and date_range[1]:
        d_start = str(date_range[0])
        d_end = str(date_range[1])
        bkg_clauses.append(f"fb.booked_at >= '{d_start} 00:00:00'")
        bkg_clauses.append(f"fb.booked_at <= '{d_end} 23:59:59'")

    if has_session_filters:
        bkg_clauses.append("s.is_bot = FALSE")
        if countries and len(countries) > 0 and len(countries) < 7:
            c_str = ", ".join(f"'{c}'" for c in countries)
            bkg_clauses.append(f"s.country IN ({c_str})")
        if devices and len(devices) > 0 and len(devices) < 3:
            d_str = ", ".join(f"'{d}'" for d in devices)
            bkg_clauses.append(f"s.device IN ({d_str})")
        session_join = "INNER JOIN fct_sessions s ON fb.session_id = s.session_id"
    else:
        session_join = ""

    where_clause = "WHERE " + " AND ".join(bkg_clauses) if bkg_clauses else ""
    amount_calc = get_amount_sql(currency, "fb.total_amount", "fb.currency")

    query = f"""
    WITH partner_metrics AS (
        SELECT
            fb.partner_id,
            dp.partner_name,
            COALESCE(dp.tier, 'unranked') AS tier,
            COUNT(fb.booking_id) AS total_bookings,
            COUNT(CASE WHEN fb.is_cancelled THEN 1 END) AS cancelled_bookings,
            ROUND(COALESCE(SUM({amount_calc}), 0), 2) AS total_revenue,
            ROUND(
                COUNT(CASE WHEN fb.is_cancelled THEN 1 END) * 100.0
                / NULLIF(COUNT(fb.booking_id), 0)
            , 2) AS cancellation_rate
        FROM fct_bookings fb
        INNER JOIN dim_partners dp ON fb.partner_id = dp.partner_id
        {session_join}
        {where_clause}
        GROUP BY fb.partner_id, dp.partner_name, dp.tier
        HAVING COUNT(fb.booking_id) >= 1
    ),
    stats AS (
        SELECT
            ROUND(COALESCE(AVG(cancellation_rate), 0), 2) AS avg_cancellation_rate,
            ROUND(COALESCE(STDDEV_POP(cancellation_rate), 0), 2) AS stddev_rate
        FROM partner_metrics
    )
    SELECT
        pm.*,
        s.avg_cancellation_rate,
        s.stddev_rate,
        ROUND((pm.cancellation_rate - s.avg_cancellation_rate) / NULLIF(s.stddev_rate, 0), 2) AS z_score,
        CASE 
            WHEN (pm.cancellation_rate - s.avg_cancellation_rate) / NULLIF(s.stddev_rate, 0) >= 2.0 THEN 'OUTLIER'
            ELSE 'NORMAL'
        END AS outlier_flag
    FROM partner_metrics pm
    CROSS JOIN stats s
    ORDER BY total_revenue DESC;
    """
    return con.execute(query).fetchdf()


def load_cohort_data(
    con: duckdb.DuckDBPyConnection,
    currency: Optional[str] = None,
    countries: Optional[List[str]] = None,
    devices: Optional[List[str]] = None,
    date_range: Optional[Tuple] = None,
) -> pd.DataFrame:
    """LTV cohort acquisition analysis reacting to all filters."""
    sess_clauses = _build_session_filters(countries, devices, date_range, "s")
    sess_where = "WHERE " + " AND ".join(sess_clauses)

    bkg_clauses = [
        "fb.user_type = 'registered'",
        "fb.booking_status IN ('confirmed', 'completed')",
        "fb.total_amount IS NOT NULL"
    ]
    if currency and currency != "Todas":
        bkg_clauses.append(f"fb.currency = '{currency}'")
    bkg_where = "WHERE " + " AND ".join(bkg_clauses)

    amount_calc = get_amount_sql(currency, "fb.total_amount", "fb.currency")

    query = f"""
    WITH user_cohorts AS (
        SELECT
            s.user_id,
            DATE_TRUNC('month', MIN(s.started_at))::DATE AS cohort_month
        FROM fct_sessions s
        {sess_where}
          AND s.user_type = 'registered'
        GROUP BY s.user_id
    ),
    user_revenue AS (
        SELECT
            fb.user_id,
            ROUND(SUM({amount_calc}), 2) AS user_revenue,
            COUNT(fb.booking_id) AS user_bookings
        FROM fct_bookings fb
        {bkg_where}
        GROUP BY fb.user_id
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


def load_geo_data(
    con: duckdb.DuckDBPyConnection,
    currency: Optional[str] = None,
    countries: Optional[List[str]] = None,
    devices: Optional[List[str]] = None,
    date_range: Optional[Tuple] = None,
) -> pd.DataFrame:
    """Geographic breakdown of volume and conversion efficiency reacting to all filters."""
    bkg_clauses = ["fb.booking_status IN ('confirmed', 'completed')"]
    if currency and currency != "Todas":
        bkg_clauses.append(f"fb.currency = '{currency}'")
    if date_range and len(date_range) == 2 and date_range[0] and date_range[1]:
        d_start = str(date_range[0])
        d_end = str(date_range[1])
        bkg_clauses.append(f"fb.booked_at >= '{d_start} 00:00:00'")
        bkg_clauses.append(f"fb.booked_at <= '{d_end} 23:59:59'")
    bkg_where = "WHERE " + " AND ".join(bkg_clauses)

    sess_clauses = _build_session_filters(countries, devices, date_range, "s")
    sess_where = "WHERE " + " AND ".join(sess_clauses)

    query = f"""
    WITH confirmed_bookings AS (
        SELECT DISTINCT fb.session_id
        FROM fct_bookings fb
        {bkg_where}
    )
    SELECT
        s.country,
        COUNT(DISTINCT s.session_id) AS total_sessions,
        COUNT(DISTINCT cb.session_id) AS total_bookings,
        ROUND(COUNT(DISTINCT cb.session_id) * 100.0 / NULLIF(COUNT(DISTINCT s.session_id), 0), 2) AS conversion_rate
    FROM fct_sessions s
    LEFT JOIN confirmed_bookings cb ON s.session_id = cb.session_id
    {sess_where}
    GROUP BY s.country
    ORDER BY total_sessions DESC;
    """
    return con.execute(query).fetchdf()
