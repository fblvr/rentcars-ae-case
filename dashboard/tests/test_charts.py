"""Unit tests for dashboard chart components and theme factory."""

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
from dashboard.charts.theme import get_theme_config, LIGHT_TOKENS, DARK_TOKENS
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


def test_theme_factory_tokens():
    """Verify theme factory produces valid tokens and CSS for Light and Dark modes."""
    light_cfg = get_theme_config(is_dark=False)
    assert light_cfg["is_dark"] is False
    assert light_cfg["plotly_template"] == "plotly_white"
    assert light_cfg["text"] == LIGHT_TOKENS["text"]
    assert light_cfg["bg_main"] == LIGHT_TOKENS["bg_main"]
    assert "<style>" in light_cfg["css"]
    assert LIGHT_TOKENS["bg_main"] in light_cfg["css"]

    dark_cfg = get_theme_config(is_dark=True)
    assert dark_cfg["is_dark"] is True
    assert dark_cfg["plotly_template"] == "plotly_dark"
    assert dark_cfg["text"] == DARK_TOKENS["text"]
    assert dark_cfg["bg_main"] == DARK_TOKENS["bg_main"]
    assert "<style>" in dark_cfg["css"]
    assert DARK_TOKENS["bg_main"] in dark_cfg["css"]


@pytest.mark.parametrize("is_dark", [False, True])
def test_temporal_series_renders(con, is_dark):
    df = load_temporal_data(con)
    fig = create_temporal_chart(df, is_dark=is_dark)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) >= 2  # bar + line
    expected_color = DARK_TOKENS["text"] if is_dark else LIGHT_TOKENS["text"]
    assert fig.layout.font.color == expected_color


@pytest.mark.parametrize("is_dark", [False, True])
def test_funnel_renders(con, is_dark):
    df = load_funnel_data(con)
    fig = create_funnel_chart(df, is_dark=is_dark)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1
    assert fig.data[0].type == "funnel"
    expected_color = DARK_TOKENS["text"] if is_dark else LIGHT_TOKENS["text"]
    assert fig.layout.font.color == expected_color


@pytest.mark.parametrize("is_dark", [False, True])
def test_cancellations_renders(con, is_dark):
    df = load_cancellation_data(con)
    fig_treemap = create_cancellation_treemap(df, is_dark=is_dark)
    fig_hist = create_cancellation_timing_histogram(df, is_dark=is_dark)
    assert isinstance(fig_treemap, go.Figure)
    assert isinstance(fig_hist, go.Figure)
    assert len(fig_treemap.data) > 0
    assert len(fig_hist.data) > 0
    expected_color = DARK_TOKENS["text"] if is_dark else LIGHT_TOKENS["text"]
    assert fig_treemap.layout.font.color == expected_color
    assert fig_hist.layout.font.color == expected_color


@pytest.mark.parametrize("is_dark", [False, True])
def test_partner_performance_renders(con, is_dark):
    df = load_partner_performance(con)
    fig = create_partner_scatter(df, is_dark=is_dark)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) > 0
    assert any(trace.type == "scatter" for trace in fig.data)
    expected_color = DARK_TOKENS["text"] if is_dark else LIGHT_TOKENS["text"]
    assert fig.layout.font.color == expected_color


@pytest.mark.parametrize("is_dark", [False, True])
def test_cohort_chart_renders(con, is_dark):
    df = load_cohort_data(con)
    fig = create_cohort_chart(df, is_dark=is_dark)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) >= 2
    expected_color = DARK_TOKENS["text"] if is_dark else LIGHT_TOKENS["text"]
    assert fig.layout.font.color == expected_color


@pytest.mark.parametrize("is_dark", [False, True])
def test_geo_distribution_renders(con, is_dark):
    df = load_geo_data(con)
    fig = create_geo_chart(df, is_dark=is_dark)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) >= 2
    expected_color = DARK_TOKENS["text"] if is_dark else LIGHT_TOKENS["text"]
    assert fig.layout.font.color == expected_color


@pytest.mark.parametrize("is_dark", [False, True])
def test_empty_dataframes_graceful_handling(is_dark):
    """Verify that all chart functions handle empty DataFrames without exceptions in both modes."""
    empty_df = pd.DataFrame()
    fig1 = create_temporal_chart(empty_df, is_dark=is_dark)
    fig2 = create_funnel_chart(empty_df, is_dark=is_dark)
    fig3 = create_cancellation_treemap(empty_df, is_dark=is_dark)
    fig4 = create_cancellation_timing_histogram(empty_df, is_dark=is_dark)
    fig5 = create_partner_scatter(empty_df, is_dark=is_dark)
    fig6 = create_cohort_chart(empty_df, is_dark=is_dark)
    fig7 = create_geo_chart(empty_df, is_dark=is_dark)

    expected_color = DARK_TOKENS["text"] if is_dark else LIGHT_TOKENS["text"]
    for fig in [fig1, fig2, fig3, fig4, fig5, fig6, fig7]:
        assert isinstance(fig, go.Figure)
        assert fig.layout.font.color == expected_color
