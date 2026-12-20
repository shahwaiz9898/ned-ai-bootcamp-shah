"""
Week 3, Day 1, Chapter 1: Splits (80/20 & 60/20/20), Baselines & Leakage
========================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week3/day1/01_ml_foundations/02_splits_baselines_and_leakage.py

WHAT WE ARE TRYING TO DO HERE:
- Use a tiny, readable 10-student exam table so you can SEE every single row in your terminal!
- Demo 1: Compare an 80/20 train/test split (8 train / 2 test) vs a 60/20/20 split (6 / 2 / 2).
- Demo 2: Beat a simple DummyRegressor(median) baseline with LinearRegression.
- Demo 3: Catch DATA LEAKAGE when a post-exam column (`passed_exam`) sneaks into X.
"""

import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

# Real-world scenario: A teacher wants to predict each student's final exam score (out of 100)
# BEFORE exam day to spot who needs extra help early.
# - hours_studied:  total hours studied before the exam (known before exam -> safe feature)
# - practice_tests: number of mock tests completed before the exam (known before exam -> safe feature)
# - exam_score:     actual final exam marks out of 100 (this is target y)
# - passed_exam:    1 if exam_score >= 60 (passing marks = 60), else 0 (only known AFTER grading -> DATA LEAKAGE!)
STUDENTS = pd.DataFrame([
    {"student_id": 1,  "hours_studied": 1, "practice_tests": 0, "passed_exam": 0, "exam_score": 42},
    {"student_id": 2,  "hours_studied": 2, "practice_tests": 1, "passed_exam": 0, "exam_score": 50},
    {"student_id": 3,  "hours_studied": 3, "practice_tests": 1, "passed_exam": 0, "exam_score": 56},
    {"student_id": 4,  "hours_studied": 4, "practice_tests": 2, "passed_exam": 1, "exam_score": 65},
    {"student_id": 5,  "hours_studied": 5, "practice_tests": 2, "passed_exam": 1, "exam_score": 71},
    {"student_id": 6,  "hours_studied": 6, "practice_tests": 3, "passed_exam": 1, "exam_score": 78},
    {"student_id": 7,  "hours_studied": 7, "practice_tests": 3, "passed_exam": 1, "exam_score": 83},
    {"student_id": 8,  "hours_studied": 8, "practice_tests": 4, "passed_exam": 1, "exam_score": 89},
    {"student_id": 9,  "hours_studied": 9, "practice_tests": 4, "passed_exam": 1, "exam_score": 93},
    {"student_id": 10, "hours_studied": 5, "practice_tests": 1, "passed_exam": 1, "exam_score": 66},
])
SAFE_FEATURES = ["hours_studied", "practice_tests"]
TARGET_COL = "exam_score"


def demo_1_80_20_and_60_20_20_splits() -> None:
    """Show which exact students land in Train, Validation (mock exam), and Test (final exam)."""
    print("=== Demo 1: 80/20 Split vs 60/20/20 Split (10 Students) ===")
    # How train_test_split works (think of shuffling a deck of 10 playing cards):
    # - test_size=0.20 deals 20% (2 rows) randomly into test; the remaining 80% (8 rows) go into train.
    # - random_state=42 picks a fixed "shuffle recipe" (valid range: 0 to 4,294,967,295; default None = new shuffle each run).
    # - Why lock the shuffle? So every run (and every model you compare) gets graded on the EXACT same rows!
    train_80_df, test_20_df = train_test_split(STUDENTS, test_size=0.20, random_state=42)
    print(f"80/20 split   -> train={len(train_80_df)} rows, test={len(test_20_df)} rows (use when testing 1 model, no tuning)")

    # 60/20/20 split (both validation and test check unseen rows, but have different jobs):
    #   - Train (6 rows):      practice sheet that teaches the model.
    #   - Validation (2 rows): mock exam used to compare models & pick the winner.
    #   - Test (2 rows):       final exam kept "sealed" (untouched) until ALL choices are final, opened ONCE.
    # scikit-learn's train_test_split can only cut a table into 2 pieces at a time.
    # To make 3 slices (Train / Validation / Test), we make 2 cuts:
    #   Cut 1 (test_size=0.20): 20% of 10 = 2 students -> Test (leaves 8 in `remaining`).
    #   Cut 2 (test_size=0.25): 25% of those 8 = 2 students -> Validation (leaves 6 in `train`).
    remaining_df, test_df = train_test_split(STUDENTS, test_size=0.20, random_state=42)
    train_df, val_df = train_test_split(remaining_df, test_size=0.25, random_state=42)
    print(f"60/20/20 split -> train={len(train_df)}, validation={len(val_df)}, sealed test={len(test_df)}")

    cols = ["student_id", "hours_studied", "practice_tests", "exam_score"]
    # index=False hides Pandas' left-side row numbers so you only see the real columns.
    print("\n1) TRAIN (6 students -> model learns from these):")
    print(train_df[cols].to_string(index=False))
    print("\n2) VALIDATION (2 students -> mock exam to compare models):")
    print(val_df[cols].to_string(index=False))
    print("\n3) SEALED TEST (2 students -> final exam, opened ONCE at the very end):")
    print(test_df[cols].to_string(index=False))


def demo_2_baseline_vs_linear() -> None:
    """Compare a no-features median baseline against LinearRegression on the same 2 unseen students."""
    print("=== Demo 2: Why We Need a Baseline (DummyRegressor vs LinearRegression) ===")
    # Split 80/20 (8 training students, 2 unseen test students).
    train_df, test_df = train_test_split(STUDENTS, test_size=0.20, random_state=42)
    X_train, y_train = train_df[SAFE_FEATURES], train_df[TARGET_COL]
    X_test, y_test = test_df[SAFE_FEATURES], test_df[TARGET_COL]

    # Why DummyRegressor? Before trusting LinearRegression, we need a simple benchmark to beat!
    # DummyRegressor(strategy="median") ignores hours_studied and practice_tests completely
    # and guesses the exact same middle training score for EVERY student.
    baseline = DummyRegressor(strategy="median").fit(X_train, y_train)
    base_preds = baseline.predict(X_test)
    base_mae = mean_absolute_error(y_test, base_preds)

    # Candidate: LinearRegression actually uses hours_studied and practice_tests to predict each student.
    model = LinearRegression().fit(X_train, y_train)
    lin_preds = model.predict(X_test)
    lin_mae = mean_absolute_error(y_test, lin_preds)

    # Print each unseen student side-by-side so you can SEE why LinearRegression wins:
    comparison = test_df[["student_id", "hours_studied", "practice_tests", "exam_score"]].copy()
    comparison["dummy_guess"] = base_preds.round(1)
    comparison["linear_guess"] = lin_preds.round(1)
    print(comparison.to_string(index=False))

    print(f"\nMedian baseline MAE:   {base_mae:.2f} points (ignores all features -> off by ~21.5 marks!)")
    print(f"LinearRegression MAE:  {lin_mae:.2f} points (uses study hours & mock tests -> off by ~2 marks!)")


def demo_3_leakage_trap() -> None:
    """Show why `passed_exam` (known only AFTER grading) is future leakage."""
    print("=== Demo 3: Data Leakage (`passed_exam` Peeks at the Future) ===")
    y = STUDENTS[TARGET_COL]
    honest_X = STUDENTS[SAFE_FEATURES]
    leaky_X = STUDENTS[SAFE_FEATURES + ["passed_exam"]]

    Xh_tr, Xh_val, y_tr, y_val = train_test_split(honest_X, y, test_size=0.20, random_state=42)
    Xl_tr, Xl_val, _, _ = train_test_split(leaky_X, y, test_size=0.20, random_state=42)

    honest_mae = mean_absolute_error(y_val, LinearRegression().fit(Xh_tr, y_tr).predict(Xh_val))
    leaky_mae = mean_absolute_error(y_val, LinearRegression().fit(Xl_tr, y_tr).predict(Xl_val))

    print(f"Honest model MAE (before exam):   {honest_mae:.2f} points")
    print(f"Leaky model MAE  (+passed_exam):  {leaky_mae:.2f} points (cheating with a future column!)")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_80_20_and_60_20_20_splits()
    # demo_2_baseline_vs_linear()
    demo_3_leakage_trap()


if __name__ == "__main__":
    main()
