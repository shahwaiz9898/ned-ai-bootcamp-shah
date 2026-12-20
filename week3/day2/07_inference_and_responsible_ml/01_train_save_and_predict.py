"""
Week 3, Day 2, Chapter 7: Save/Load Pipelines (joblib) & Input Checks
=====================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run from repo root:
  python week3/day2/07_inference_and_responsible_ml/01_train_save_and_predict.py

WHAT WE ARE LEARNING & WHY WE NEED IT:
- Problem: Right now our scripts retrain `model.fit()` from scratch every time we run them.
  In a real web app or API, you CANNOT retrain on 100,000 rows every time a user clicks "Submit"!
- Solution (Model Persistence with `joblib`):
    1. Train ONCE offline and save the FULL fitted Pipeline (scaler + model together) to a `.joblib` file.
       Why save the full Pipeline instead of just the model? Because the scaler remembers the exact
       training mean and std; if you forgot to save the scaler, new user inputs would not match!
    2. In your web app or API, load that saved `.joblib` file with `joblib.load()` and call `.predict_proba()`
       instantly (zero retraining!).
- Input Validation (Why we check inputs BEFORE `.predict_proba()`):
    * ML models do NOT know business rules! If a user types `income_k = -20` or `credit_score = 9999`,
      scikit-learn will silently compute a garbage prediction instead of raising an error.
    * Putting a simple `is_valid_loan()` check in front of the model rejects bad inputs cleanly!
"""

from pathlib import Path
import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Where we save the trained Pipeline binary file.
# Note: `artifacts/` is in `.gitignore` so large binary `.joblib` files stay out of Git!
ARTIFACT_PATH = Path(__file__).parent / "artifacts" / "loan_pipeline.joblib"

# Small 12-row loan training table (0 = Rejected, 1 = Approved):
TRAIN_LOANS = pd.DataFrame([
    {"income_k": 40,  "credit_score": 540, "approved": 0},
    {"income_k": 50,  "credit_score": 570, "approved": 0},
    {"income_k": 60,  "credit_score": 590, "approved": 0},
    {"income_k": 70,  "credit_score": 600, "approved": 0},
    {"income_k": 55,  "credit_score": 610, "approved": 0},
    {"income_k": 65,  "credit_score": 580, "approved": 0},
    {"income_k": 85,  "credit_score": 690, "approved": 1},
    {"income_k": 95,  "credit_score": 710, "approved": 1},
    {"income_k": 105, "credit_score": 725, "approved": 1},
    {"income_k": 115, "credit_score": 740, "approved": 1},
    {"income_k": 125, "credit_score": 760, "approved": 1},
    {"income_k": 90,  "credit_score": 705, "approved": 1},
])

FEATURES = ["income_k", "credit_score"]
TARGET = "approved"


def is_valid_loan(row: dict) -> bool:
    """Simple input check BEFORE .predict(): income must be > 0 and credit_score in 300..850."""
    return row["income_k"] > 0 and 300 <= row["credit_score"] <= 850


def main() -> None:
    print("=== Step 1: Train Pipeline Once -> Save to Disk with joblib.dump() ===")

    # Step 1a: Separate features X (2D table) and target y (1D column).
    X_train = TRAIN_LOANS[FEATURES]
    y_train = TRAIN_LOANS[TARGET]

    # Step 1b: Chain StandardScaler + LogisticRegression into ONE Pipeline and fit on training rows.
    # Inside .fit():
    #   - StandardScaler learns training mean & std (`mean_`, `scale_`)
    #   - LogisticRegression learns weights & bias (`coef_`, `intercept_`)
    pipe = Pipeline([
        ("scale", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000)),
    ])
    pipe.fit(X_train, y_train)

    # Step 1c: Save the ENTIRE fitted Pipeline (both scaler AND model!) to disk in one file.
    # Note on "freezing" weights:
    #   - In scikit-learn (.joblib): saving stores a read-only snapshot for predictions.
    #     To update the model with new data later, you retrain and save a new version (e.g. v2).
    #   - In Deep Learning (Module 4+, PyTorch): you can freeze early layers with a boolean flag
    #     (`requires_grad = False`) and retrain only the last layers on your new dataset.
    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, ARTIFACT_PATH)
    print(f"Saved fitted Pipeline (scaler + model) -> {ARTIFACT_PATH}\n")

    print("=== Step 2: Reload Saved Pipeline -> Validate Inputs -> Predict ===")

    # Step 2a: Pretend we are in a brand-new web server or API process.
    # joblib.load() restores the exact scaler + learned weights instantly (NO .fit() needed!).
    reloaded_pipe = joblib.load(ARTIFACT_PATH)
    print(f"Reloaded Pipeline ready | classes_ = {reloaded_pipe.classes_.tolist()} (index 1 = Approved)")

    # Step 2b: Test 3 incoming loan requests (2 valid, 1 broken with negative income).
    incoming_rows = [
        {"income_k": 48,  "credit_score": 560},   # valid -> low income & credit -> expect low P(approved)
        {"income_k": 110, "credit_score": 735},   # valid -> high income & credit -> expect high P(approved)
        {"income_k": -20, "credit_score": 700},   # invalid: negative income! Must be rejected before ML!
    ]

    for idx, row in enumerate(incoming_rows, start=1):
        # Always validate BEFORE calling .predict_proba() so garbage never reaches the model:
        if not is_valid_loan(row):
            print(f"  Row {idx} REJECTED {row} -> failed input check (income must be > 0, credit 300..850)")
            continue

        # Convert 1 dict to a 1-row DataFrame matching the training column names:
        row_df = pd.DataFrame([row])
        # predict_proba() returns [[P(rejected), P(approved)]]; [0][1] grabs P(approved) for this row:
        approve_prob = float(reloaded_pipe.predict_proba(row_df)[0][1])
        decision = "APPROVED (1)" if approve_prob >= 0.50 else "REJECTED (0)"
        print(f"  Row {idx} VALID    {row} -> P(approved) = {approve_prob:.1%} -> {decision}")


if __name__ == "__main__":
    main()
