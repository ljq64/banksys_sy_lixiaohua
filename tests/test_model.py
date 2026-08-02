"""Tests for the model training module."""

import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ml_model.train import (
    TARGET_COL,
    _check_quality_gates,
    build_preprocessor,
    evaluate,
    load_data,
    prepare_data,
    train,
)

# ------------------------------------------------------------
# Sample DataFrame for unit tests
# ------------------------------------------------------------
SAMPLE_ROWS = 50


@pytest.fixture
def sample_df() -> pd.DataFrame:
    """Build a small realistic DataFrame covering both classes."""
    rng = np.random.default_rng(42)
    n = SAMPLE_ROWS
    return pd.DataFrame(
        {
            "age": rng.integers(20, 65, n),
            "job": rng.choice(["admin.", "blue-collar", "technician", "services"], n),
            "marital": rng.choice(["married", "single", "divorced"], n),
            "education": rng.choice(
                ["university.degree", "high.school", "basic.9y"], n
            ),
            "default": rng.choice(["no", "yes"], n, p=[0.8, 0.2]),
            "housing": rng.choice(["yes", "no"], n),
            "loan": rng.choice(["no", "yes"], n),
            "contact": rng.choice(["cellular", "telephone"], n),
            "month": rng.choice(["may", "jun", "jul", "aug"], n),
            "day_of_week": rng.choice(["mon", "tue", "wed", "thu", "fri"], n),
            "duration": rng.integers(50, 800, n).astype(float),
            "campaign": rng.integers(1, 10, n).astype(float),
            "pdays": rng.integers(0, 999, n).astype(float),
            "previous": rng.integers(0, 5, n).astype(float),
            "poutcome": rng.choice(
                ["nonexistent", "success", "failure"], n, p=[0.8, 0.1, 0.1]
            ),
            "emp_var_rate": rng.uniform(-3, 3, n),
            "cons_price_index": rng.uniform(90, 98, n),
            "cons_conf_index": rng.uniform(-50, -30, n),
            "lending_rate3m": rng.uniform(0.5, 5.0, n),
            "nr_employed": rng.uniform(4800, 5300, n),
            "subscribe": rng.choice(["no", "yes"], n, p=[0.7, 0.3]),
        }
    )


# ------------------------------------------------------------
# Data loading
# ------------------------------------------------------------
def test_load_data_returns_dataframe():
    """Should load the real train.csv successfully."""
    df = load_data()
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 1000
    assert TARGET_COL in df.columns
    assert "id" not in df.columns


def test_load_data_file_not_found():
    """Should raise FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_data(Path("/nonexistent/data.csv"))


# ------------------------------------------------------------
# Preprocessing
# ------------------------------------------------------------
def test_build_preprocessor():
    preprocessor = build_preprocessor()
    assert preprocessor is not None


def test_prepare_data(sample_df):
    X, y, label_enc = prepare_data(sample_df)
    assert len(X) == SAMPLE_ROWS
    assert len(y) == SAMPLE_ROWS
    assert set(y).issubset({0, 1})
    assert label_enc.inverse_transform([0, 1]).tolist() == ["no", "yes"]


def test_pipeline_fit_predict(sample_df):
    """End-to-end: preprocessor + classifier should work on sample data."""
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.pipeline import Pipeline

    X, y, _ = prepare_data(sample_df)
    pipe = Pipeline(
        [
            ("preprocessor", build_preprocessor()),
            ("clf", RandomForestClassifier(n_estimators=10)),
        ]
    )
    pipe.fit(X, y)
    y_pred = pipe.predict(X)
    y_proba = pipe.predict_proba(X)[:, 1]
    assert len(y_pred) == len(y)
    assert (y_proba >= 0).all() and (y_proba <= 1).all()


# ------------------------------------------------------------
# Evaluation
# ------------------------------------------------------------
def test_evaluate():
    y_true = np.array([0, 1, 0, 1, 1, 0, 0, 1])
    y_pred = np.array([0, 1, 0, 0, 1, 0, 1, 1])
    y_proba = np.array([0.2, 0.8, 0.1, 0.4, 0.9, 0.3, 0.6, 0.7])
    metrics = evaluate(y_true, y_pred, y_proba)
    assert 0 <= metrics["accuracy"] <= 1
    assert 0 <= metrics["f1"] <= 1
    assert 0 <= metrics["auc"] <= 1


# ------------------------------------------------------------
# Quality gate
# ------------------------------------------------------------
def test_quality_gate_passes():
    """Should not raise when all metrics exceed thresholds."""
    _check_quality_gates({"accuracy": 0.90, "auc": 0.92, "f1": 0.85})


def test_quality_gate_fails():
    """Should raise ValueError when a metric is below threshold."""
    with pytest.raises(ValueError, match="Quality gate FAILED"):
        _check_quality_gates({"accuracy": 0.80, "auc": 0.85, "f1": 0.75})


# ------------------------------------------------------------
# Full training
# ------------------------------------------------------------
def test_train_on_sample(sample_df, tmp_path):
    """Train on a small sample DataFrame and verify output."""
    csv_path = tmp_path / "sample.csv"
    sample_df.to_csv(csv_path, index=False)

    model_path = tmp_path / "model.pkl"

    result = train(data_path=csv_path, model_path=model_path, check_quality=False)

    assert result["best_model"] in ("LogisticRegression", "RandomForest")
    assert model_path.exists()
    loaded = joblib.load(model_path)
    assert "pipeline" in loaded
    assert "label_encoder" in loaded


def test_full_train_saves_model(tmp_path):
    """Full training on real data should produce model.pkl and meet quality gates."""
    model_path = tmp_path / "model.pkl"
    result = train(model_path=model_path)

    assert model_path.exists()
    metrics = result["metrics"][result["best_model"]]
    assert metrics["accuracy"] >= 0.85
    assert metrics["auc"] >= 0.87
    assert metrics["f1"] >= 0.55
    assert result["elapsed_sec"] > 0
