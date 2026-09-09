"""Unit tests for dashboard data loader module."""

import pytest
import duckdb
import pandas as pd
from dashboard.data_loader import (
    get_connection,
    load_kpi_summary,
    load_temporal_data,
    load_funnel_data,
    load_cancellation_data,
    load_partner_performance,
    load_cohort_data,
    load_geo_data,
)


@pytest.fixture(scope="module")
def con():
    """DuckDB connection fixture."""
    connection = get_connection()
    yield connection
    connection.close()


def test_connection(con):
    """Validate database connection is established."""
    assert con is not None
    res = con.execute("SELECT 1").fetchone()
    assert res[0] == 1


def test_load_kpi_summary(con):
    """Validate KPI calculation output schema and basic ranges."""
    kpis = load_kpi_summary(con)
    assert isinstance(kpis, dict)
    assert kpis["total_bookings"] > 0
    assert kpis["total_gmv"] > 0
    assert 0.0 <= kpis["conversion_rate"] <= 100.0
    assert 0.0 <= kpis["cancellation_rate"] <= 100.0


def test_load_temporal_data(con):
    """Validate temporal series DataFrame."""
    df = load_temporal_data(con)
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    expected_cols = {"month", "currency", "booking_count", "total_revenue"}
    assert expected_cols.issubset(set(df.columns))
    assert (df["booking_count"] >= 0).all()
    assert (df["total_revenue"] >= 0).all()


def test_load_funnel_data(con):
    """Validate funnel conversion data and stage invariants."""
    df = load_funnel_data(con)
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    expected_cols = {"country", "device", "total_sessions", "sessions_with_search", "sessions_with_booking"}
    assert expected_cols.issubset(set(df.columns))
    # Invariant: searches <= total sessions
    assert (df["sessions_with_search"] <= df["total_sessions"]).all()


def test_load_cancellation_data(con):
    """Validate cancellation breakdown dimensions."""
    df = load_cancellation_data(con)
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    expected_cols = {"reason", "cancelled_by", "days_before_pickup", "cancel_count", "total_refund_amount"}
    assert expected_cols.issubset(set(df.columns))
    assert (df["cancel_count"] >= 0).all()


def test_load_partner_performance(con):
    """Validate partner performance, revenue and outlier flag."""
    df = load_partner_performance(con)
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    expected_cols = {"partner_id", "partner_name", "total_bookings", "total_revenue", "cancellation_rate", "z_score", "outlier_flag"}
    assert expected_cols.issubset(set(df.columns))
    assert (df["cancellation_rate"] >= 0).all()
    assert (df["cancellation_rate"] <= 100).all()
    # Confirm presence of outlier
    outliers = df[df["outlier_flag"] == "OUTLIER"]
    assert not outliers.empty
    assert "PRT0004" in outliers["partner_id"].values


def test_load_cohort_data(con):
    """Validate cohort LTV data."""
    df = load_cohort_data(con)
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    expected_cols = {"cohort_month", "cohort_users", "total_revenue", "ltv_per_user"}
    assert expected_cols.issubset(set(df.columns))
    assert (df["cohort_users"] > 0).all()
    assert (df["ltv_per_user"] >= 0).all()


def test_load_geo_data(con):
    """Validate geographic access data."""
    df = load_geo_data(con)
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    expected_cols = {"country", "total_sessions", "total_bookings", "conversion_rate"}
    assert expected_cols.issubset(set(df.columns))


def test_kpi_currency_conversion(con):
    """Validate that 'Todas' applies BRL exchange rate conversion and single currency uses nominal."""
    kpi_all = load_kpi_summary(con, currency="Todas")
    kpi_usd = load_kpi_summary(con, currency="USD")
    kpi_brl = load_kpi_summary(con, currency="BRL")

    assert kpi_all["currency_label"] == "R$ (Consolidado)"
    assert kpi_usd["currency_label"] == "USD"
    assert kpi_brl["currency_label"] == "BRL"

    # Converted all GMV must be higher than single BRL GMV
    assert kpi_all["total_gmv"] > kpi_brl["total_gmv"]
    # Total bookings for 'Todas' should equal sum or exceed single currency
    assert kpi_all["total_bookings"] > kpi_usd["total_bookings"]


def test_cross_filtering_propagation(con):
    """Validate that country, device, and date_range filters propagate across data loaders."""
    kpi_full = load_kpi_summary(con)
    kpi_filtered = load_kpi_summary(
        con,
        countries=["BR"],
        devices=["mobile"],
        date_range=("2024-11-01", "2024-12-31")
    )

    # Filtered volume must be strictly smaller than full volume
    assert 0 < kpi_filtered["total_bookings"] < kpi_full["total_bookings"]
    assert 0 < kpi_filtered["total_sessions"] < kpi_full["total_sessions"]

    # Funnel reacts to date_range and country
    df_funnel = load_funnel_data(con, countries=["BR"], date_range=("2024-11-01", "2024-12-31"))
    assert not df_funnel.empty
    assert (df_funnel["country"] == "BR").all()

    # Temporal reacts to country filter
    df_temp = load_temporal_data(con, countries=["US"])
    assert not df_temp.empty


def test_empty_list_filters_treated_as_all(con):
    """Validate that passing empty list [] for countries/devices is treated as 'all' (not none)."""
    kpi_default = load_kpi_summary(con)
    kpi_empty_list = load_kpi_summary(con, countries=[], devices=[])

    assert kpi_default["total_bookings"] == kpi_empty_list["total_bookings"]
    assert kpi_default["total_sessions"] == kpi_empty_list["total_sessions"]


def test_anonymous_visitor_tagging(con):
    """Validate user tagging and ANONYMOUS_VISITOR semantic entity."""
    # Check dim_users
    anon = con.execute("SELECT user_id, user_type, total_sessions, total_bookings FROM dim_users WHERE user_id = 'ANONYMOUS_VISITOR'").fetchone()
    assert anon is not None
    assert anon[1] == 'visitor'
    assert anon[2] > 0
    assert anon[3] > 0

    # Check that fct_sessions has no null user_id and contains both user_types
    sess_types = set(con.execute("SELECT DISTINCT user_type FROM fct_sessions").fetchall())
    assert {('visitor',), ('registered',)}.issubset(sess_types)
    null_sess_users = con.execute("SELECT COUNT(*) FROM fct_sessions WHERE user_id IS NULL").fetchone()[0]
    assert null_sess_users == 0

    # Check that fct_bookings has no null user_id and contains both user_types
    bkg_types = set(con.execute("SELECT DISTINCT user_type FROM fct_bookings").fetchall())
    assert {('visitor',), ('registered',)}.issubset(bkg_types)
    null_bkg_users = con.execute("SELECT COUNT(*) FROM fct_bookings WHERE user_id IS NULL").fetchone()[0]
    assert null_bkg_users == 0


def test_cohort_registered_users_only(con):
    """Validate that cohort analysis isolates registered users and does not aggregate ANONYMOUS_VISITOR."""
    df_cohort = load_cohort_data(con)
    assert not df_cohort.empty
    # Cohort users across all months must match total registered users with sessions
    total_cohort_users = df_cohort["cohort_users"].sum()
    reg_session_users = con.execute(
        "SELECT COUNT(DISTINCT user_id) FROM fct_sessions WHERE user_type = 'registered' AND is_bot = FALSE"
    ).fetchone()[0]
    assert total_cohort_users == reg_session_users

