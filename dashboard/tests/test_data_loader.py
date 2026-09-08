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
