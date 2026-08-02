"""Tests for the data analysis page."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
import plotly.graph_objects as go
import pytest

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.analysis_page import (
    CATEGORICAL_COLS,
    NUMERIC_COLS,
    TARGET_COL,
    build_categorical_bar,
    build_correlation_heatmap,
    build_numeric_histogram,
    build_subscribe_distribution,
    load_data,
    render,
)

# ------------------------------------------------------------------
# Sample fixture
# ------------------------------------------------------------------
SAMPLE_ROWS = 10


def _make_sample_df() -> pd.DataFrame:
    """Build a minimal realistic DataFrame for testing."""
    return pd.DataFrame(
        {
            "age": [30, 45, 28, 52, 38, 41, 33, 49, 27, 55],
            "job": [
                "admin.",
                "services",
                "blue-collar",
                "management",
                "technician",
                "admin.",
                "services",
                "management",
                "blue-collar",
                "technician",
            ],
            "marital": [
                "married",
                "single",
                "divorced",
                "married",
                "single",
                "married",
                "divorced",
                "single",
                "married",
                "divorced",
            ],
            "education": [
                "university.degree",
                "high.school",
                "basic.9y",
                "professional.course",
                "university.degree",
                "high.school",
                "basic.9y",
                "university.degree",
                "professional.course",
                "high.school",
            ],
            "default": ["no"] * SAMPLE_ROWS,
            "housing": [
                "yes",
                "no",
                "yes",
                "no",
                "yes",
                "no",
                "yes",
                "no",
                "yes",
                "yes",
            ],
            "loan": ["no", "yes", "no", "no", "yes", "no", "yes", "no", "no", "yes"],
            "contact": [
                "cellular",
                "telephone",
                "cellular",
                "cellular",
                "telephone",
                "cellular",
                "cellular",
                "telephone",
                "cellular",
                "cellular",
            ],
            "month": [
                "may",
                "jun",
                "jul",
                "aug",
                "sep",
                "oct",
                "nov",
                "dec",
                "mar",
                "apr",
            ],
            "day_of_week": [
                "mon",
                "tue",
                "wed",
                "thu",
                "fri",
                "mon",
                "tue",
                "wed",
                "thu",
                "fri",
            ],
            "duration": [120, 300, 450, 89, 210, 180, 560, 340, 90, 275],
            "campaign": [1, 3, 2, 5, 1, 4, 2, 6, 1, 3],
            "pdays": [999, 3, 999, 10, 999, 7, 999, 12, 999, 5],
            "previous": [0, 1, 0, 2, 0, 3, 0, 1, 0, 2],
            "poutcome": [
                "nonexistent",
                "success",
                "nonexistent",
                "failure",
                "nonexistent",
                "success",
                "nonexistent",
                "failure",
                "nonexistent",
                "success",
            ],
            "emp_var_rate": [-1.8, 1.1, -0.2, 1.4, -2.9, 3.0, -1.1, 0.5, -0.5, 2.0],
            "cons_price_index": [
                92.2,
                94.5,
                93.1,
                93.8,
                91.0,
                94.0,
                93.4,
                93.7,
                92.8,
                94.2,
            ],
            "cons_conf_index": [
                -42.0,
                -36.4,
                -40.1,
                -35.5,
                -46.2,
                -33.0,
                -38.3,
                -41.2,
                -39.0,
                -34.8,
            ],
            "lending_rate3m": [3.5, 1.2, 4.0, 0.8, 5.0, 0.5, 2.3, 1.8, 3.0, 1.0],
            "nr_employed": [5000, 5100, 4900, 5200, 4800, 5300, 4950, 5100, 5000, 5150],
            "subscribe": [
                "no",
                "yes",
                "no",
                "yes",
                "no",
                "yes",
                "no",
                "no",
                "yes",
                "no",
            ],
        }
    )


# ------------------------------------------------------------------
# Data loading tests
# ------------------------------------------------------------------
def test_load_data_returns_dataframe():
    """load_data should return a DataFrame with expected columns."""
    df = load_data()
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0
    assert TARGET_COL in df.columns
    for col in NUMERIC_COLS:
        assert col in df.columns


def test_load_data_file_not_found():
    """load_data should raise FileNotFoundError for missing file."""
    with pytest.raises(FileNotFoundError):
        load_data(Path("/nonexistent/path.csv"))


# ------------------------------------------------------------------
# Chart builder tests
# ------------------------------------------------------------------
@pytest.fixture
def df():
    return _make_sample_df()


def test_build_subscribe_distribution(df):
    fig = build_subscribe_distribution(df)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1  # one pie trace


def test_build_numeric_histogram(df):
    fig = build_numeric_histogram(df, "age")
    assert isinstance(fig, go.Figure)
    # histogram with color grouping produces 2 traces (yes / no)
    assert len(fig.data) >= 1


def test_build_numeric_histogram_all_features(df):
    """Every numeric feature should produce a valid figure."""
    for col in NUMERIC_COLS:
        fig = build_numeric_histogram(df, col)
        assert isinstance(fig, go.Figure), f"Failed for {col}"


def test_build_categorical_bar(df):
    fig = build_categorical_bar(df, "education")
    assert isinstance(fig, go.Figure)


def test_build_categorical_bar_all_features(df):
    """Every categorical feature should produce a valid figure."""
    for col in CATEGORICAL_COLS:
        fig = build_categorical_bar(df, col)
        assert isinstance(fig, go.Figure), f"Failed for {col}"


def test_build_correlation_heatmap(df):
    fig = build_correlation_heatmap(df)
    assert isinstance(fig, go.Figure)


# ------------------------------------------------------------------
# Page render tests
# ------------------------------------------------------------------
def test_render_runs_without_error():
    """render() should not throw when streamlit is mocked."""
    with (
        patch("streamlit.header"),
        patch("streamlit.subheader"),
        patch("streamlit.caption"),
        patch("streamlit.error"),
        patch("streamlit.selectbox", return_value="age"),
        patch("streamlit.plotly_chart"),
        patch("streamlit.columns", return_value=[MagicMock(), MagicMock()]),
        patch("streamlit.metric"),
        patch("streamlit.markdown"),
        patch("streamlit.spinner"),
    ):
        try:
            render()
        except Exception as exc:  # pragma: no cover
            raise AssertionError(
                f"render() should not raise, but got {type(exc).__name__}: {exc}"
            ) from exc
