"""Model loading and prediction interface."""

from pathlib import Path

import joblib
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "ml_model" / "model.pkl"

# Column definitions (must match train.py)
NUMERIC_COLS = [
    "age",
    "duration",
    "campaign",
    "pdays",
    "previous",
    "emp_var_rate",
    "cons_price_index",
    "cons_conf_index",
    "lending_rate3m",
    "nr_employed",
]

CATEGORICAL_COLS = [
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
    "contact",
    "month",
    "day_of_week",
    "poutcome",
]

FEATURE_COLS = NUMERIC_COLS + CATEGORICAL_COLS


def load_model(model_path: Path | None = None) -> dict | None:
    """Load the saved model bundle.

    Returns:
        dict with keys pipeline, label_encoder, model_name, feature_metadata,
        or None if model file is missing.
    """
    model_path = model_path or MODEL_PATH
    if not model_path.exists():
        return None
    return joblib.load(model_path)


def predict(features: dict, model_bundle: dict) -> dict:
    """Run a single prediction.

    Args:
        features: dict of {feature_name: value} for all FEATURE_COLS.
        model_bundle: output of load_model().

    Returns:
        dict with keys: prediction (0/1), label ("yes"/"no"),
                       confidence (float), model_name (str)
    """
    pipeline = model_bundle["pipeline"]
    label_enc = model_bundle["label_encoder"]

    # Build single-row DataFrame in correct column order
    row = pd.DataFrame([features])[FEATURE_COLS]

    pred = pipeline.predict(row)[0]
    proba = pipeline.predict_proba(row)[0]

    # proba[:, 0] = P(no), proba[:, 1] = P(yes)
    confidence = float(proba[1] if pred == 1 else proba[0])

    return {
        "prediction": int(pred),
        "label": str(label_enc.inverse_transform([pred])[0]),
        "confidence": round(confidence, 4),
        "model_name": model_bundle.get("model_name", "unknown"),
    }
