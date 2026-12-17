"""Unit tests for dashboard chart components."""

import pytest
import pandas as pd
import plotly.graph_objects as go
from dashboard.data_loader import (
    get_connection,
    load_temporal_data,
    load_funnel_data,
    load_cancellation_data,
    load_partner_performance,
    load_cohort_data,
    load_geo_data,
)
from dashboard.charts.temporal_series import create_temporal_chart
from dashboard.charts.funnel import create_funnel_chart
from dashboard.charts.cancellations import (
    create_cancellation_treemap,
    create_cancellation_timing_histogram,
)
from dashboard.charts.partner_performance import create_partner_scatter
from dashboard.charts.cohort_heatmap import create_cohort_chart
from dashboard.charts.geo_distribution import create_geo_chart


@pytest.fixture(scope="module")
def con():
    connection = get_connection()
    yield connection
    connection.close()


def test_temporal_series_renders(con):
    df = load_temporal_data(con)
    fig = create_temporal_chart(df)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) >= 2  # bar + line


def test_funnel_renders(con):
    df = load_funnel_data(con)
    fig = create_funnel_chart(df)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1
    assert fig.data[0].type == "funnel"


def test_cancellations_renders(con):
    df = load_cancellation_data(con)
    fig_treemap = create_cancellation_treemap(df)
    fig_hist = create_cancellation_timing_histogram(df)
    assert isinstance(fig_treemap, go.Figure)
    assert isinstance(fig_hist, go.Figure)
    assert len(fig_treemap.data) > 0
    assert len(fig_hist.data) > 0


def test_partner_performance_renders(con):
    df = load_partner_performance(con)
    fig = create_partner_scatter(df)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) > 0
    # Confirm scatter type
    assert any(trace.type == "scatter" for trace in fig.data)


def test_cohort_chart_renders(con):
    df = load_cohort_data(con)
    fig = create_cohort_chart(df)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) >= 2


def test_geo_distribution_renders(con):
    df = load_geo_data(con)
    fig = create_geo_chart(df)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) >= 2


def test_empty_dataframes_graceful_handling():
    """Verify that all chart functions handle empty DataFrames without exceptions."""
    empty_df = pd.DataFrame()
    fig1 = create_temporal_chart(empty_df)
    fig2 = create_funnel_chart(empty_df)
    fig3 = create_cancellation_treemap(empty_df)
    fig4 = create_cancellation_timing_histogram(empty_df)
    fig5 = create_partner_scatter(empty_df)
    fig6 = create_cohort_chart(empty_df)
    fig7 = create_geo_chart(empty_df)

    for fig in [fig1, fig2, fig3, fig4, fig5, fig6, fig7]:
        assert isinstance(fig, go.Figure)
