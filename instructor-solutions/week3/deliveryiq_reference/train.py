"""
DeliveryIQ Instructor Reference (Class 5 TA Sprint) - File 2 of 4: train.py
===========================================================================
Run from repo root:
  python instructor-solutions/week3/deliveryiq_reference/train.py

Splits data cleanly (60/20/20 stratified), compares baseline + candidate models on
validation rows, saves the winning Pipeline to `artifacts/deliveryiq_v1.joblib`,
and opens the sealed test set once after the winner is locked.
"""

from pathlib import Path
import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from pipeline import MODEL_FEATURES, TARGET_COL, add_domain_features, build_pipeline

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "delivery_orders.csv"
ARTIFACT_PATH = ROOT / "artifacts" / "deliveryiq_v1.joblib"


def train_and_save() -> pd.DataFrame:
    """Compare baseline + candidate pipelines on validation and save the best model."""
    orders = add_domain_features(pd.read_csv(DATA_PATH))
    X = orders[MODEL_FEATURES]
    y = orders[TARGET_COL]

    # Stratified 60 / 20 / 20 split (test stays sealed until all choices are final).
    X_pool, X_test, y_pool, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_pool, y_pool, test_size=0.25, random_state=42, stratify=y_pool
    )

    candidates = [
        ("DummyClassifier", DummyClassifier(strategy="most_frequent")),
        ("LogisticRegression", LogisticRegression(max_iter=1000)),
        ("DecisionTree(depth=3)", DecisionTreeClassifier(max_depth=3, random_state=42)),
        ("DecisionTree(depth=5)", DecisionTreeClassifier(max_depth=5, random_state=42)),
        ("RandomForest(100, depth=4)", RandomForestClassifier(n_estimators=100, max_depth=4, random_state=42)),
    ]

    rows = []
    best_name = ""
    best_f1 = -1.0
    best_pipe = None

    for name, clf in candidates:
        pipe = build_pipeline(clf).fit(X_train, y_train)
        val_preds = pipe.predict(X_val)
        val_f1 = f1_score(y_val, val_preds, zero_division=0)
        rows.append({
            "Model": name,
            "Val Precision": round(precision_score(y_val, val_preds, zero_division=0), 2),
            "Val Recall": round(recall_score(y_val, val_preds, zero_division=0), 2),
            "Val F1": round(val_f1, 2),
        })
        if name != "DummyClassifier" and val_f1 > best_f1:
            best_f1 = val_f1
            best_name = name
            best_pipe = pipe

    assert best_pipe is not None
    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipe, ARTIFACT_PATH)

    # Open the sealed test set ONCE after all model choices are locked:
    test_preds = best_pipe.predict(X_test)
    test_f1 = f1_score(y_test, test_preds, zero_division=0)

    scoreboard = pd.DataFrame(rows)
    print("=== DeliveryIQ Reference Validation Scoreboard ===")
    print(scoreboard.to_string(index=False))
    print(f"\nSaved winner ({best_name}, val F1={best_f1:.2f}, sealed test F1={test_f1:.2f}) -> {ARTIFACT_PATH}")
    return scoreboard


if __name__ == "__main__":
    train_and_save()
