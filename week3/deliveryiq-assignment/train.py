"""
DeliveryIQ - File 2 of 4: train.py
==================================
Run:
  python train.py

1. Splits data cleanly (60/20/20 stratified, random_state=42).
2. Compares a baseline vs several candidate models on the SAME validation rows.
3. Picks the best model by validation F1 and checks warning cutoffs on validation.
4. Shows the confusion matrix and one false alarm + one missed late order.
5. Opens the sealed test set ONCE for the final score, then saves the winner.

TODO 2 (done): added more hyperparameter candidates (tree depth, forest depth).
"""

from pathlib import Path
import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from pipeline import MODEL_FEATURES, TARGET_COL, add_domain_features, build_pipeline

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "delivery_orders.csv"
ARTIFACT_PATH = ROOT / "artifacts" / "deliveryiq_v1.joblib"

RANDOM_STATE = 42
CUTOFFS_TO_TRY = [0.20, 0.25, 0.30, 0.35, 0.40, 0.50]
CHOSEN_CUTOFF = 0.35  # see MODEL_CARD.md for why


def get_candidates() -> list:
    """Baseline + candidate models. TODO 2: several settings for each model family."""
    return [
        ("DummyClassifier", DummyClassifier(strategy="most_frequent")),
        ("LogisticRegression", LogisticRegression(max_iter=1000)),
        ("DecisionTree(depth=2)", DecisionTreeClassifier(max_depth=2, random_state=RANDOM_STATE)),
        ("DecisionTree(depth=3)", DecisionTreeClassifier(max_depth=3, random_state=RANDOM_STATE)),
        ("DecisionTree(depth=5)", DecisionTreeClassifier(max_depth=5, random_state=RANDOM_STATE)),
        ("RandomForest(depth=3)", RandomForestClassifier(n_estimators=100, max_depth=3, random_state=RANDOM_STATE)),
        ("RandomForest(depth=5)", RandomForestClassifier(n_estimators=100, max_depth=5, random_state=RANDOM_STATE)),
        ("RandomForest(no limit)", RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE)),
    ]


def scores(y_true, y_pred) -> dict:
    """Precision, recall and F1 for the 'late' class."""
    return {
        "Precision": round(precision_score(y_true, y_pred, zero_division=0), 2),
        "Recall": round(recall_score(y_true, y_pred, zero_division=0), 2),
        "F1": round(f1_score(y_true, y_pred, zero_division=0), 2),
    }


def train_and_save() -> pd.DataFrame:
    """Compare baseline + candidate pipelines on validation and save the best model."""
    orders = add_domain_features(pd.read_csv(DATA_PATH))
    X = orders[MODEL_FEATURES]
    y = orders[TARGET_COL]

    # Stratified 60 / 20 / 20 split. The test set stays sealed until all decisions are made.
    X_pool, X_test, y_pool, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE, stratify=y
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_pool, y_pool, test_size=0.25, random_state=RANDOM_STATE, stratify=y_pool
    )
    print(f"Rows -> train {len(X_train)}, validation {len(X_val)}, sealed test {len(X_test)}")
    print(f"Late orders in validation: {int(y_val.sum())} of {len(y_val)}\n")

    # --- Step 1: compare every candidate on the SAME validation rows ---
    rows = []
    best_name, best_f1, best_pipe = "", -1.0, None
    for name, clf in get_candidates():
        pipe = build_pipeline(clf).fit(X_train, y_train)
        val_scores = scores(y_val, pipe.predict(X_val))
        rows.append({"Model": name, **{f"Val {k}": v for k, v in val_scores.items()}})
        if name != "DummyClassifier" and val_scores["F1"] > best_f1:
            best_name, best_f1, best_pipe = name, val_scores["F1"], pipe

    assert best_pipe is not None
    scoreboard = pd.DataFrame(rows)
    print("=== Validation Scoreboard (cutoff 0.50) ===")
    print(scoreboard.to_string(index=False))
    print(f"\nWinner: {best_name} (val F1 = {best_f1:.2f})")

    # --- Step 2: try different warning cutoffs for the winner (validation only) ---
    val_prob = best_pipe.predict_proba(X_val)[:, 1]
    cutoff_rows = []
    for cutoff in CUTOFFS_TO_TRY:
        val_pred = (val_prob >= cutoff).astype(int)
        cutoff_rows.append({"Cutoff": cutoff, "Warnings": int(val_pred.sum()), **scores(y_val, val_pred)})
    print("\n=== Warning Cutoffs on Validation ===")
    print(pd.DataFrame(cutoff_rows).to_string(index=False))
    print(f"Chosen cutoff: {CHOSEN_CUTOFF}")

    # --- Step 3: confusion matrix + error analysis at the chosen cutoff ---
    val_pred = (val_prob >= CHOSEN_CUTOFF).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_val, val_pred, labels=[0, 1]).ravel()
    print(f"\n=== Validation Confusion Matrix (cutoff {CHOSEN_CUTOFF}) ===")
    print(f"TN={tn} (on time, no warning)   FP={fp} (false alarm)")
    print(f"FN={fn} (missed late order)     TP={tp} (late, warned)")

    errors = X_val.assign(actual_late=y_val.values, prob_late=val_prob.round(2), warned=val_pred)
    false_alarms = errors[(errors["warned"] == 1) & (errors["actual_late"] == 0)]
    misses = errors[(errors["warned"] == 0) & (errors["actual_late"] == 1)]
    print("\nExample false alarm (FP):")
    print(false_alarms.head(1).to_string(index=False) if len(false_alarms) else "  none")
    print("\nExample missed late order (FN):")
    print(misses.head(1).to_string(index=False) if len(misses) else "  none")

    # --- Step 4: open the sealed test set ONCE with the locked model + cutoff ---
    test_pred = (best_pipe.predict_proba(X_test)[:, 1] >= CHOSEN_CUTOFF).astype(int)
    print(f"\n=== Sealed Test Score (cutoff {CHOSEN_CUTOFF}) ===")
    print(scores(y_test, test_pred))

    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipe, ARTIFACT_PATH)
    print(f"\nSaved winner ({best_name}) -> {ARTIFACT_PATH}")
    return scoreboard


if __name__ == "__main__":
    train_and_save()
