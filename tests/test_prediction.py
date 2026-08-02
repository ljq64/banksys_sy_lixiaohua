"""Tests for prediction module and page."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ml_model.predict import (
    CATEGORICAL_COLS,
    NUMERIC_COLS,
    load_model,
    predict,
)


# ------------------------------------------------------------
# Model loading
# ------------------------------------------------------------
def test_load_model_returns_dict(model_bundle):
    """Should load model.pkl and return a dict with expected keys."""
    assert model_bundle is not None
    assert "pipeline" in model_bundle
    assert "label_encoder" in model_bundle
    assert "feature_metadata" in model_bundle


def test_load_model_missing():
    """Should return None when file doesn't exist."""
    result = load_model(Path("/nonexistent/model.pkl"))
    assert result is None


# ------------------------------------------------------------
# Prediction (uses real data, train on the fly so CI works)
# ------------------------------------------------------------
@pytest.fixture
def model_bundle(tmp_path):
    """Train a model in a temp dir and return the loaded bundle."""
    from ml_model.train import train as train_model

    model_path = tmp_path / "model.pkl"
    train_model(model_path=model_path)
    return load_model(model_path)


def test_predict_returns_result(model_bundle):
    """Should return a valid prediction dict."""
    metadata = model_bundle["feature_metadata"]

    # Build features from median/default values
    features = {}
    for col in NUMERIC_COLS:
        features[col] = metadata["numeric"][col]["default"]
    for col in CATEGORICAL_COLS:
        features[col] = metadata["categorical"][col][0]

    result = predict(features, model_bundle)

    assert "prediction" in result
    assert result["prediction"] in (0, 1)
    assert result["label"] in ("yes", "no")
    assert 0 <= result["confidence"] <= 1
    assert result["model_name"] in ("LogisticRegression", "RandomForest")


def test_predict_yes_case(model_bundle):
    """Predict on a high-likelihood yes case (long duration)."""
    metadata = model_bundle["feature_metadata"]
    features = {}
    for col in NUMERIC_COLS:
        features[col] = metadata["numeric"][col]["default"]
    for col in CATEGORICAL_COLS:
        features[col] = metadata["categorical"][col][0]

    # Long duration + previous success = higher chance of yes
    features["duration"] = 800
    features["previous"] = 3
    features["pdays"] = 5
    features["poutcome"] = "success"

    result = predict(features, model_bundle)
    assert "label" in result


def test_confidence_range(model_bundle):
    """Confidence should be in [0, 1] for many random-ish inputs."""
    metadata = model_bundle["feature_metadata"]
    for _ in range(10):
        features = {}
        for col in NUMERIC_COLS:
            info = metadata["numeric"][col]
            features[col] = (info["min"] + info["max"]) / 2
        for col in CATEGORICAL_COLS:
            opts = metadata["categorical"][col]
            features[col] = opts[len(opts) // 2]
        result = predict(features, model_bundle)
        assert 0 <= result["confidence"] <= 1


# ------------------------------------------------------------
# Prediction page render
# ------------------------------------------------------------
def test_prediction_page_render_with_model():
    """Should render prediction form when model exists."""
    from app.prediction_page import render

    with (
        patch("streamlit.header"),
        patch("streamlit.caption"),
        patch("streamlit.warning"),
        patch("streamlit.markdown"),
        patch("streamlit.form"),
        patch("streamlit.columns", return_value=[MagicMock(), MagicMock()]),
        patch("streamlit.number_input", return_value=0),
        patch("streamlit.selectbox", return_value="admin."),
        patch("streamlit.radio", return_value="no"),
        patch("streamlit.form_submit_button", return_value=False),
        patch("streamlit.spinner"),
    ):
        try:
            render()
        except Exception as exc:  # pragma: no cover
            raise AssertionError(
                f"render() raised {type(exc).__name__}: {exc}"
            ) from exc


def test_prediction_page_no_model():
    """Should show warning when model file is missing."""
    from app.prediction_page import render

    with (
        patch("streamlit.header"),
        patch("streamlit.warning"),
        patch("app.prediction_page.load_model", return_value=None),
    ):
        try:
            render()
        except Exception as exc:  # pragma: no cover
            raise AssertionError(
                f"render() raised {type(exc).__name__}: {exc}"
            ) from exc
