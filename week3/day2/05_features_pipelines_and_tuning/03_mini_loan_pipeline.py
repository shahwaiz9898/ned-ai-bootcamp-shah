"""
Week 3, Day 2, Chapter 5 Mini Application: Messy Loan Pipeline & Tuner (CLI)
============================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run quick non-interactive demo:
  python week3/day2/05_features_pipelines_and_tuning/03_mini_loan_pipeline.py --demo

Run interactively (test any new loan applicant, even an unseen city like Quetta!):
  python week3/day2/05_features_pipelines_and_tuning/03_mini_loan_pipeline.py

WHAT WE ARE TRYING TO DO HERE:
- Load `data/loan_pipeline.csv` (20 messy applicants with missing credit scores & missing city).
- Build ONE leak-free ColumnTransformer + Pipeline (impute + scale numbers; impute + one-hot text).
- Compare LogisticRegression vs GridSearchCV-tuned DecisionTree using 4-fold StratifiedKFold CV.
- Score a brand-new applicant (including an unseen city `"Quetta"` to see `handle_unknown="ignore"`).
"""

import sys
from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

DATA_PATH = Path(__file__).parent / "data" / "loan_pipeline.csv"
NUM_COLS = ["income_k", "credit"]
CAT_COLS = ["city"]
TARGET = "approved"
RANDOM_STATE = 42


def make_preprocessor() -> ColumnTransformer:
    """Route numeric columns to median+scaler and text columns to most_frequent+one-hot."""
    num_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    cat_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("encode", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer([
        ("num", num_pipe, NUM_COLS),
        ("cat", cat_pipe, CAT_COLS),
    ])


def train_and_tune():
    """Load CSV, compare LogisticRegression vs GridSearchCV DecisionTree via 4-fold CV."""
    df = pd.read_csv(DATA_PATH)
    X = df[NUM_COLS + CAT_COLS]
    y = df[TARGET]
    cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=RANDOM_STATE)

    log_pipe = Pipeline([
        ("prep", make_preprocessor()),
        ("model", LogisticRegression(max_iter=1000)),
    ])
    log_cv_f1 = float(cross_val_score(log_pipe, X, y, cv=cv, scoring="f1").mean())
    log_pipe.fit(X, y)

    tree_pipe = Pipeline([
        ("prep", make_preprocessor()),
        ("model", DecisionTreeClassifier(random_state=RANDOM_STATE)),
    ])
    param_grid = {
        "model__max_depth": [1, 2, 3, None],
        "model__min_samples_leaf": [1, 2],
    }
    search = GridSearchCV(tree_pipe, param_grid=param_grid, cv=cv, scoring="f1")
    search.fit(X, y)

    return df, log_pipe, log_cv_f1, search


def run_demo() -> None:
    """Print 4-fold CV comparison and score a brand-new applicant from an unseen city."""
    df, log_pipe, log_cv_f1, search = train_and_tune()
    missing_cells = int(df.isna().sum().sum())

    print("=== Messy Loan Pipeline & Tuner (Chapter 5 Walkthrough) ===")
    print(f"1) Loaded {len(df)} applicants from data/loan_pipeline.csv ({missing_cells} missing cells handled inside Pipeline)")
    print(f"2) 4-Fold StratifiedKFold CV F1:")
    print(f"   - LogisticRegression Pipeline : {log_cv_f1:.2f}")
    print(f"   - Tuned DecisionTree Pipeline : {search.best_score_:.2f} (best_params_={search.best_params_})")

    new_applicant = pd.DataFrame([{"income_k": 95.0, "credit": 710.0, "city": "Quetta"}])
    prob = float(log_pipe.predict_proba(new_applicant)[0][1])
    decision = "APPROVED (1)" if prob >= 0.50 else "REJECTED (0)"
    print(f"\n3) New applicant (income=95k, credit=710, unseen city='Quetta'):")
    print(f"   Pipeline handled 'Quetta' without crashing -> P(approved)={prob:.1%} -> {decision}")


def main() -> None:
    if "--demo" in sys.argv:
        run_demo()
        return

    run_demo()
    _, log_pipe, _, _ = train_and_tune()
    print("\n--- Try Your Own Loan Applicant ---")
    income_k = float(input("  Monthly income in PKR thousands (e.g. 95): ").strip())
    credit_text = input("  Credit score (300-850, or press Enter to leave missing): ").strip()
    credit = float(credit_text) if credit_text else None
    city = input("  City (Karachi, Lahore, Islamabad, or any unseen city like Quetta): ").strip() or None

    row = pd.DataFrame([{"income_k": income_k, "credit": credit, "city": city}])
    prob = float(log_pipe.predict_proba(row)[0][1])
    decision = "APPROVED (1)" if prob >= 0.50 else "REJECTED (0)"
    print(f"\n  Pipeline prediction -> P(approved)={prob:.1%} -> {decision}")


if __name__ == "__main__":
    main()
