"""Offline model training script.

Loads bank marketing data, preprocesses features, trains and compares
LogisticRegression vs RandomForest classifier, saves the best model.
"""

import logging
import time
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler

# ------------------------------------------------------------------
# Paths
# ------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "train.csv"
MODEL_PATH = PROJECT_ROOT / "ml_model" / "model.pkl"

# ------------------------------------------------------------------
# Column definitions
# ------------------------------------------------------------------
DROP_COLS = ["id"]
TARGET_COL = "subscribe"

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

# ------------------------------------------------------------------
# Logging setup
# ------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


# ------------------------------------------------------------------
# Data loading
# ------------------------------------------------------------------
def load_data(path: Path | None = None) -> pd.DataFrame:
    """Load training data and drop irrelevant columns."""
    path = path or DATA_PATH
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")
    df = pd.read_csv(path)
    cols_to_drop = [c for c in DROP_COLS if c in df.columns]
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop)
    log.info("Loaded %s rows, %s features", len(df), len(df.columns))
    return df


# ------------------------------------------------------------------
# Preprocessing
# ------------------------------------------------------------------
def build_preprocessor() -> ColumnTransformer:
    """Build a ColumnTransformer that scales numerics and one-hot encodes categoricals."""
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_COLS),
            ("cat", OneHotEncoder(drop="first", sparse_output=False), CATEGORICAL_COLS),
        ],
        verbose_feature_names_out=False,
    )


def prepare_data(df: pd.DataFrame):
    """Split features/target and encode target labels."""
    X = df.drop(columns=[TARGET_COL])
    y_raw = df[TARGET_COL]

    # Encode yes/no → 1/0
    label_enc = LabelEncoder()
    y = label_enc.fit_transform(y_raw)  # no=0, yes=1

    return X, y, label_enc


# ------------------------------------------------------------------
# Model candidates
# ------------------------------------------------------------------
def build_models(random_state: int = 42) -> dict:
    """Return a dict of {name: classifier_instance} to compare."""
    return {
        "LogisticRegression": LogisticRegression(
            max_iter=2000,
            random_state=random_state,
            class_weight="balanced",
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            random_state=random_state,
            class_weight="balanced",
            n_jobs=-1,
        ),
    }


# ------------------------------------------------------------------
# Evaluation
# ------------------------------------------------------------------
def evaluate(y_true, y_pred, y_proba) -> dict:
    """Compute classification metrics."""
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "auc": roc_auc_score(y_true, y_proba),
    }


def _build_feature_metadata(df: pd.DataFrame) -> dict:
    """Extract value ranges and options for building input forms."""
    numeric_meta = {}
    for col in NUMERIC_COLS:
        numeric_meta[col] = {
            "min": float(df[col].min()),
            "max": float(df[col].max()),
            "default": float(df[col].median()),
        }

    categorical_meta = {}
    for col in CATEGORICAL_COLS:
        categorical_meta[col] = sorted(df[col].unique().tolist())

    return {"numeric": numeric_meta, "categorical": categorical_meta}


def train(
    data_path: Path | None = None,
    model_path: Path | None = None,
    check_quality: bool = True,
) -> dict:
    """Run the full training pipeline and return summary dict.

    Args:
        data_path: Path to training CSV. Defaults to data/train.csv.
        model_path: Path to save model. Defaults to ml_model/model.pkl.
        check_quality: If True, raise ValueError when quality gates fail.

    Returns:
        dict with keys: best_model, metrics, elapsed_sec, model_path
    """
    start = time.time()
    data_path = data_path or DATA_PATH
    model_path = model_path or MODEL_PATH

    # 1. Load
    log.info("=" * 50)
    log.info("Step 1/5: Loading data")
    df = load_data(data_path)

    # 2. Prepare
    log.info("Step 2/5: Preparing features and target")
    X, y, label_enc = prepare_data(df)
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    log.info("Train: %s, Val: %s", X_train.shape, X_val.shape)

    # 3. Preprocess
    log.info("Step 3/5: Building preprocessing pipeline")
    preprocessor = build_preprocessor()

    # 4. Train & compare
    log.info("Step 4/5: Training and comparing models")
    models = build_models()
    best_name = None
    best_auc = -1.0
    best_pipeline = None
    results = {}

    for name, clf in models.items():
        t0 = time.time()
        pipe = Pipeline([("preprocessor", preprocessor), ("classifier", clf)])
        pipe.fit(X_train, y_train)

        y_pred = pipe.predict(X_val)
        y_proba = pipe.predict_proba(X_val)[:, 1]

        metrics = evaluate(y_val, y_pred, y_proba)
        elapsed = time.time() - t0
        results[name] = {**metrics, "train_sec": round(elapsed, 1)}

        log.info(
            "  %-20s  acc=%.4f  f1=%.4f  auc=%.4f  time=%.1fs",
            name,
            metrics["accuracy"],
            metrics["f1"],
            metrics["auc"],
            elapsed,
        )

        if metrics["auc"] > best_auc:
            best_auc = metrics["auc"]
            best_name = name
            best_pipeline = pipe

    # 5. Save best model
    log.info("Step 5/5: Saving best model → %s", model_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "pipeline": best_pipeline,
            "label_encoder": label_enc,
            "model_name": best_name,
            "feature_metadata": _build_feature_metadata(df),
        },
        model_path,
    )

    total_sec = round(time.time() - start, 1)
    log.info("=" * 50)
    log.info(
        "Training complete. Best: %s (auc=%.4f) in %.1fs",
        best_name,
        best_auc,
        total_sec,
    )

    # --- Quality gate ---
    if check_quality:
        best_metrics = results[best_name]
        _check_quality_gates(best_metrics)

    return {
        "best_model": best_name,
        "metrics": results,
        "elapsed_sec": total_sec,
        "model_path": str(model_path),
    }


def _check_quality_gates(metrics: dict):
    """Assert model quality thresholds. Raises ValueError if unmet."""
    gates = {
        "accuracy": 0.85,
        "auc": 0.87,
        "f1": 0.55,
    }
    failures = []
    for metric, threshold in gates.items():
        value = metrics.get(metric, 0)
        if value < threshold:
            failures.append(f"  {metric}: {value:.4f} < {threshold}")
    if failures:
        msg = "Quality gate FAILED:\n" + "\n".join(failures)
        log.error(msg)
        raise ValueError(msg)
    log.info(
        "Quality gate PASSED: accuracy=%.4f ≥ 0.85, auc=%.4f ≥ 0.87, f1=%.4f ≥ 0.55",
        metrics["accuracy"],
        metrics["auc"],
        metrics["f1"],
    )


# ------------------------------------------------------------------
# CLI entry point
# ------------------------------------------------------------------
if __name__ == "__main__":
    result = train()
    print("\nTraining result:", result)
