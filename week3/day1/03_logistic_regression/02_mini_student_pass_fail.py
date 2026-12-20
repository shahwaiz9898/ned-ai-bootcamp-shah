"""
Week 3, Day 1, Chapter 3 Mini Application: Student Pass/Fail Predictor
======================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run quick non-interactive demo:
  python week3/day1/03_logistic_regression/02_mini_student_pass_fail.py --demo

Run interactively (enter any student's stats + cutoff):
  python week3/day1/03_logistic_regression/02_mini_student_pass_fail.py

WHAT WE ARE TRYING TO DO HERE (CHAPTER 2 -> CHAPTER 3 BRIDGE):
- In Chapter 2, we predicted an exam SCORE (a number out of 100) using LinearRegression.
- Here in Chapter 3, we predict a YES / NO outcome (Pass = 1, Fail = 0) using LogisticRegression.
- Step 1: Load the 16-row CSV (`data/student_pass_fail.csv`) and inspect Pass vs Fail counts.
- Step 2: Stratified split (12 train / 4 validation) so both slices keep the same Pass/Fail ratio.
- Step 3: Compare DummyClassifier (baseline) vs LogisticRegression using Accuracy, Precision, Recall, and F1.
- Step 4: Check `model.classes_`, inspect learned weights + bias, and compare cutoffs (0.50 vs 0.20)
          with the full Confusion Matrix (TN, FP, FN, TP) without retraining.
- Step 5: Predict a brand-new student's chance of passing (`row[1]`) and PASS/FAIL decision.
"""

import sys
from pathlib import Path
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

DATA_PATH = Path(__file__).parent / "data" / "student_pass_fail.csv"
FEATURES = ["hours", "attendance"]
TARGET = "passed"
TEST_SIZE = 0.25       # 25% of 16 students = 4 held-out validation students, 12 training students
RANDOM_STATE = 42      # locks the random shuffle so every run picks the exact same split
CUTOFFS_TO_TEST = [0.50, 0.20]


def get_pass_probabilities(model: LogisticRegression, X_data: pd.DataFrame) -> list[float]:
    """Return P(pass) = row[1] for each student (assumes model.classes_ is [0, 1])."""
    all_probs = model.predict_proba(X_data)
    pass_probs = []
    for row in all_probs:
        pass_probs.append(float(row[1]))
    return pass_probs


def apply_cutoff(pass_probs: list[float], cutoff: float) -> list[int]:
    """Turn probabilities into 1 (PASS) or 0 (FAIL) using one cutoff rule."""
    preds = []
    for prob in pass_probs:
        if prob >= cutoff:
            preds.append(1)
        else:
            preds.append(0)
    return preds


def train_and_compare():
    """Load CSV, run stratified split, fit DummyClassifier vs LogisticRegression, and score both."""
    df = pd.read_csv(DATA_PATH)
    X = df[FEATURES]
    y = df[TARGET]

    # Stratified split keeps the same Pass/Fail ratio in train (12 rows) and validation (4 rows).
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    dummy = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
    logistic = LogisticRegression(max_iter=1000).fit(X_train, y_train)

    models = {
        "DummyClassifier (always majority)": dummy,
        "LogisticRegression (cutoff 0.50)": logistic,
    }

    rows = []
    for name, model in models.items():
        preds = model.predict(X_val)
        rows.append({
            "Model": name,
            "Accuracy": round(accuracy_score(y_val, preds), 2),
            "Precision": round(precision_score(y_val, preds, zero_division=0), 2),
            "Recall": round(recall_score(y_val, preds, zero_division=0), 2),
            "F1": round(f1_score(y_val, preds, zero_division=0), 2),
        })

    return df, pd.DataFrame(rows), logistic, X_val, y_val, (len(X_train), len(X_val))


def run_demo() -> None:
    """Run the full end-to-end Pass/Fail walkthrough and predict one brand-new student."""
    df, scoreboard, logistic, X_val, y_val, (n_train, n_val) = train_and_compare()

    pass_count = int((df[TARGET] == 1).sum())
    fail_count = int((df[TARGET] == 0).sum())

    print("=== Student Pass/Fail Predictor (Logistic Regression Walkthrough) ===")
    print(f"1) Loaded CSV:       {len(df)} students ({pass_count} passed, {fail_count} failed)")
    print(f"2) Stratified split: {n_train} train / {n_val} validation | model.classes_ = {logistic.classes_.tolist()}\n")

    print("3) Baseline vs LogisticRegression (4 Held-Out Validation Students):")
    print(scoreboard.to_string(index=False))

    print("\n4) Learned Parameters (2 weights + 1 bias = 3 parameters):")
    for col, weight in zip(FEATURES, logistic.coef_[0]):
        print(f"   {col:<14}: {weight:+.3f}")
    print(f"   {'bias':<14}: {logistic.intercept_[0]:+.3f}")

    # Compare two cutoff rules on the exact same probabilities (no retraining needed):
    val_probs = get_pass_probabilities(logistic, X_val)
    print("\n5) Cutoff Comparison on Validation Students (without retraining):")
    for cutoff in CUTOFFS_TO_TEST:
        preds = apply_cutoff(val_probs, cutoff)
        tn, fp, fn, tp = confusion_matrix(y_val, preds, labels=[0, 1]).ravel()
        print(
            f"   Cutoff {cutoff:.2f} -> TN={tn}, FP={fp}, FN={fn}, TP={tp} | "
            f"Precision={precision_score(y_val, preds, zero_division=0):.2f}, "
            f"Recall={recall_score(y_val, preds, zero_division=0):.2f}, "
            f"F1={f1_score(y_val, preds, zero_division=0):.2f}"
        )

    # Predict a brand-new student:
    new_student = pd.DataFrame([{"hours": 5.0, "attendance": 78.0}])
    raw_row = logistic.predict_proba(new_student)[0]  # [P(fail), P(pass)]
    pass_prob = float(raw_row[1])
    decision = "PASS (1)" if pass_prob >= 0.50 else "FAIL (0)"
    print("\n6) New student (5.0 study hrs, 78% attendance):")
    print(f"   Raw row: [P(fail)={raw_row[0]:.1%}, P(pass)={pass_prob:.1%}] -> {decision} (at cutoff 0.50)")


def main() -> None:
    if "--demo" in sys.argv:
        run_demo()
        return

    run_demo()
    _, _, logistic, _, _, _ = train_and_compare()
    print("\n--- Try Your Own Student ---")
    hours = float(input("  Study hours per day (e.g. 5): ").strip())
    attendance = float(input("  Attendance % (e.g. 78): ").strip())
    cutoff = float(input("  Decision cutoff between 0.10 and 0.90 (e.g. 0.50): ").strip())

    row = pd.DataFrame([{"hours": hours, "attendance": attendance}])
    raw_row = logistic.predict_proba(row)[0]
    pass_prob = float(raw_row[1])
    decision = "PASS (1)" if pass_prob >= cutoff else "FAIL (0)"
    print(
        f"\n  Chance of Fail (row[0]): {raw_row[0]:.1%}\n"
        f"  Chance of Pass (row[1]): {pass_prob:.1%}\n"
        f"  Decision (at cutoff {cutoff:.2f}): {decision}"
    )


if __name__ == "__main__":
    main()
