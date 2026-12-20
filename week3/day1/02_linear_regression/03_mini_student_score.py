"""
Week 3, Day 1, Chapter 2 Mini Application: Student Exam Score Predictor
=======================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run quick non-interactive demo:
  python week3/day1/02_linear_regression/03_mini_student_score.py --demo

Run interactively (enter any student's stats):
  python week3/day1/02_linear_regression/03_mini_student_score.py

WHAT WE ARE TRYING TO DO HERE (WEEK 2 -> WEEK 3 BRIDGE):
- Start with a small 20-row messy CSV (`data/student_performance_messy.csv`) you can open and read completely.
- Step 1: Load & inspect (spot 1 duplicate, text formats like '6 hrs'/'90%'/'75/100'/'eighty',
          impossible values like 27 hrs / 145% / 130 score, and missing cells).
- Step 2: Clean the messy rows (using Week 2 Pandas skills) -> 16 clean students remain.
- Step 3: Split 80/20 BEFORE filling missing inputs with the TRAINING median only (zero leakage!).
- Step 4: Compare DummyRegressor (baseline) vs LinearRegression using MAE, RMSE, and R^2,
          and inspect each learned weight (`coef_`) and bias (`intercept_`).
- Step 5: Predict a new student's exam score (6 study hrs, 90% attendance, 75 previous score, 8 hrs sleep).
"""

import sys
from pathlib import Path
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split

DATA_PATH = Path(__file__).parent / "data" / "student_performance_messy.csv"
FEATURES = ["study_hours", "attendance", "previous_score"]
TARGET = "exam_score"


def clean_student_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Drop duplicates, fix messy text formats, remove impossible values, and drop missing targets."""
    df = raw_df.drop_duplicates().copy()

    # Strip text suffixes ('hrs', '%', '/100') and fix the word 'eighty' -> '80'.
    df["study_hours"] = df["study_hours"].astype(str).str.replace("hrs", "", regex=False).str.strip()
    df["attendance"] = df["attendance"].astype(str).str.replace("%", "", regex=False).str.strip()
    df["previous_score"] = (
        df["previous_score"]
        .astype(str)
        .str.replace("/100", "", regex=False)
        .str.replace("eighty", "80", case=False, regex=False)
        .str.strip()
    )

    # Convert all numeric columns to real numbers (blank/bad strings become NaN).
    for col in FEATURES + [TARGET]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop rows missing the target answer (exam_score) because we cannot learn from or grade them.
    df = df.dropna(subset=[TARGET])

    # Remove impossible out-of-range values (keep NaN inputs so we can impute them AFTER splitting!).
    valid_hours = df["study_hours"].isna() | df["study_hours"].between(0, 24)
    valid_att = df["attendance"].isna() | df["attendance"].between(0, 100)
    valid_prev = df["previous_score"].isna() | df["previous_score"].between(0, 100)
    valid_score = df[TARGET].between(0, 100)

    return df[valid_hours & valid_att & valid_prev & valid_score].reset_index(drop=True)


def train_and_compare():
    """Clean data, split 80/20, impute with training medians only, and compare 3 models."""
    raw_df = pd.read_csv(DATA_PATH)
    clean_df = clean_student_data(raw_df)

    X = clean_df[FEATURES]
    y = clean_df[TARGET]

    # Split 80/20 BEFORE computing medians so test rows never leak into preprocessing!
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)

    # Fill missing input cells using TRAINING medians only, then apply those exact medians to test.
    train_medians = X_train.median()
    X_train = X_train.fillna(train_medians)
    X_test = X_test.fillna(train_medians)

    models = {
        "DummyRegressor (median)": DummyRegressor(strategy="median"),
        "LinearRegression": LinearRegression(),
    }

    rows = []
    for name, model in models.items():
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        rows.append({
            "Model": name,
            "Test MAE (marks)": round(mean_absolute_error(y_test, preds), 2),
            "Test RMSE (marks)": round(root_mean_squared_error(y_test, preds), 2),
            "Test R^2": round(r2_score(y_test, preds), 2),
        })

    return raw_df, clean_df, pd.DataFrame(rows), models, (len(X_train), len(X_test))


def run_demo() -> None:
    """Run the full end-to-end walkthrough and predict one new student's exam score."""
    raw_df, clean_df, scoreboard, models, (n_train, n_test) = train_and_compare()

    print("=== Student Exam Score Predictor (Linear Regression Walkthrough) ===")
    print(f"1) Raw CSV rows:   {len(raw_df)} (duplicates={int(raw_df.duplicated().sum())}, missing cells={int(raw_df.isna().sum().sum())})")
    print(f"2) Clean rows:     {len(clean_df)} (after dedupe, format fix, range checks & dropping missing targets)")
    print(f"3) 80/20 split:    {n_train} train / {n_test} test (missing inputs filled using training medians only)\n")
    print("4) Model Comparison (MAE & RMSE in marks; lower is better | R^2 closer to 1.0 is better):")
    print(scoreboard.to_string(index=False))

    lin_model = models["LinearRegression"]
    print("\n5) Learned Parameters (3 weights + 1 bias = 4 parameters):")
    for col, weight in zip(FEATURES, lin_model.coef_):
        print(f"   {col:<16}: {weight:+.2f} marks per unit")
    print(f"   {'bias':<16}: {lin_model.intercept_:+.2f} marks")

    new_student = pd.DataFrame([{
        "study_hours": 6.0,
        "attendance": 90.0,
        "previous_score": 75.0,
    }])
    lin_pred = lin_model.predict(new_student)[0]
    print("\n6) New student (6 study hrs, 90% attendance, 75 previous score):")
    print(f"   LinearRegression predicts: {lin_pred:.1f} / 100")


def main() -> None:
    if "--demo" in sys.argv:
        run_demo()
        return

    run_demo()
    _, _, _, models, _ = train_and_compare()
    print("\n--- Try Your Own Student ---")
    study_hours = float(input("  Study hours per day (e.g. 6): ").strip())
    attendance = float(input("  Attendance % (e.g. 90): ").strip())
    previous_score = float(input("  Previous exam score out of 100 (e.g. 75): ").strip())

    row = pd.DataFrame([{
        "study_hours": study_hours,
        "attendance": attendance,
        "previous_score": previous_score,
    }])
    print(f"\n  LinearRegression predicts: {models['LinearRegression'].predict(row)[0]:.1f} / 100")


if __name__ == "__main__":
    main()
