"""
Week 3, Day 2, Chapter 5: ColumnTransformer, Pipeline & GridSearchCV
====================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week3/day2/05_features_pipelines_and_tuning/02_pipeline_and_tuning.py

WHAT PROBLEM WE ARE SOLVING & WHAT WE ARE TRYING TO ACHIEVE:
- In `01_imputing_encoding_scaling.py`, we ran SimpleImputer, OneHotEncoder, and StandardScaler
  one by one by hand. On a real dataset with BOTH numbers and text, doing that manually is easy
  to mess up and causes data leakage!
- Scikit-learn gives us 3 tools to make this clean, safe, and automatic:
    1. ColumnTransformer -> a router that sends numeric columns down the numeric path and text
                            columns down the text path, then glues the results back together.
    2. Pipeline          -> chains preprocessing + model into ONE object so `.fit()` ALWAYS fits
                            preprocessing on training rows only (zero leakage!).
    3. GridSearchCV      -> an automatic `for` loop for testing model configs (e.g. trying
                            max_depth = [1, 2, 3, None] x min_samples_leaf = [1, 2] = 8 configs)
                            across 4 mini-exams (Cross-Validation) so you don't edit & re-run by hand!
- Simple one-liner to remember:
    * Cross-Validation = grade a model across 4 mini-exams instead of 1 lucky split.
    * GridSearchCV     = automatic `for` loop that tests every config on those 4 mini-exams and returns the winner.
- Demo 1: Chain `ColumnTransformer` + `LogisticRegression` in ONE `Pipeline` and score with 4-fold CV.
- Demo 2: Use `GridSearchCV` to test `max_depth` and `min_samples_leaf` automatically inside the Pipeline.
"""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

# 20 loan applicants with mixed numeric + text columns AND missing values:
#   - Features: income_k (number), credit (number), city (text)
#   - Target:   approved (1 = Approved, 0 = Rejected)
LOANS = pd.DataFrame([
    {"income_k": 45,  "credit": 540,  "city": "Karachi",   "approved": 0},
    {"income_k": 50,  "credit": None, "city": "Lahore",    "approved": 0},  # missing credit
    {"income_k": 55,  "credit": 570,  "city": "Karachi",   "approved": 0},
    {"income_k": 60,  "credit": 590,  "city": "Islamabad", "approved": 0},
    {"income_k": 65,  "credit": 600,  "city": "Lahore",    "approved": 0},
    {"income_k": 70,  "credit": 580,  "city": "Karachi",   "approved": 0},
    {"income_k": 75,  "credit": 610,  "city": "Lahore",    "approved": 0},
    {"income_k": 48,  "credit": 620,  "city": "Islamabad", "approved": 0},
    {"income_k": 82,  "credit": 595,  "city": "Karachi",   "approved": 0},
    {"income_k": 58,  "credit": 605,  "city": np.nan,      "approved": 0},  # missing city
    {"income_k": 85,  "credit": 680,  "city": "Karachi",   "approved": 1},
    {"income_k": 90,  "credit": 700,  "city": "Lahore",    "approved": 1},
    {"income_k": 95,  "credit": 710,  "city": "Islamabad", "approved": 1},
    {"income_k": 100, "credit": None, "city": "Karachi",   "approved": 1},  # missing credit
    {"income_k": 110, "credit": 730,  "city": "Lahore",    "approved": 1},
    {"income_k": 120, "credit": 750,  "city": "Islamabad", "approved": 1},
    {"income_k": 130, "credit": 770,  "city": "Karachi",   "approved": 1},
    {"income_k": 88,  "credit": 695,  "city": "Lahore",    "approved": 1},
    {"income_k": 105, "credit": 720,  "city": "Karachi",   "approved": 1},
    {"income_k": 115, "credit": 740,  "city": "Islamabad", "approved": 1},
])

NUM_COLS = ["income_k", "credit"]
CAT_COLS = ["city"]
TARGET = "approved"
RANDOM_STATE = 42


def make_preprocessor() -> ColumnTransformer:
    """Route numeric columns through median+scaling and text columns through most_frequent+one-hot."""
    # Path 1 (for numeric columns): each tuple is ("step_name", transformer_object).
    #   - ("impute", SimpleImputer(...)): fills blank numbers with the training median.
    #   - ("scale", StandardScaler()):    puts income_k (~50..130) and credit (~540..770) on the
    #                                     same 0-centered ruler so bigger numbers don't dominate!
    num_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    # Path 2 (for text columns): fill blanks with most common city, then turn cities into 0/1 columns.
    cat_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("encode", OneHotEncoder(handle_unknown="ignore")),
    ])
    # ColumnTransformer runs both paths in parallel and combines them into one clean numeric table:
    return ColumnTransformer([
        ("num", num_pipe, NUM_COLS),
        ("cat", cat_pipe, CAT_COLS),
    ])


def demo_1_columntransformer_and_pipeline() -> None:
    """Compare ONE 80/20 split vs 4-fold StratifiedKFold CV on the same leak-free Pipeline."""
    print("=== Demo 1: Single 80/20 Split vs 4-Fold Cross-Validation (Leak-Free Pipeline) ===")
    X = LOANS[NUM_COLS + CAT_COLS]
    y = LOANS[TARGET]

    # Wrap preprocessing ("prep") + classifier ("model") into ONE Pipeline object:
    pipe = Pipeline([
        ("prep", make_preprocessor()),
        ("model", LogisticRegression(max_iter=1000)),
    ])

    # STEP A: Single 80/20 split (16 train / only 4 validation rows -> easy to get lucky!):
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE, stratify=y
    )
    pipe.fit(X_train, y_train)
    single_split_f1 = f1_score(y_val, pipe.predict(X_val), zero_division=0)
    print(f"1) Single 80/20 split ({len(X_train)} train / {len(X_val)} val rows):")
    print(f"   Validation F1 = {single_split_f1:.2f}  (graded on ONLY 4 rows -> could be lucky!)")

    # STEP B: WHY DO WE NEED CROSS-VALIDATION (StratifiedKFold)?
    #   4-Fold Cross-Validation cuts all 20 rows into 4 equal chunks of 5 rows (A, B, C, D)
    #   and runs 4 separate rounds so EVERY single row gets graded once:
    #     Round 1: Train on B+C+D (15 rows) -> Grade on A (5 rows) -> Score 1
    #     Round 2: Train on A+C+D (15 rows) -> Grade on B (5 rows) -> Score 2
    #     Round 3: Train on A+B+D (15 rows) -> Grade on C (5 rows) -> Score 3
    #     Round 4: Train on A+B+C (15 rows) -> Grade on D (5 rows) -> Score 4
    #   Final score = average of all 4 rounds!
    #
    #   Arguments explained:
    #     - n_splits=4   : cut the 20 rows into 4 equal folds (5 rows each = 4 rounds).
    #     - shuffle=True : mix the rows before cutting (our table lists all 0s first, then all 1s!).
    #     - random_state : locks the shuffle so every run creates the exact same 4 folds.
    #     - "Stratified" : keeps the same Approved/Rejected ratio inside every single fold.
    #   Because `pipe` holds the preprocessing, medians/scales are learned fresh on the 15 training rows
    #   inside EVERY round (zero data leakage!).
    cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=RANDOM_STATE)
    scores = cross_val_score(pipe, X, y, cv=cv, scoring="f1")

    print("\n2) 4-Fold Cross-Validation (every one of the 20 rows graded once, 5 per round):")
    for round_num, score in enumerate(scores, start=1):
        print(f"   Round {round_num} (15 train / 5 val) -> F1 = {score:.2f}")
    print(f"   Average 4-fold CV F1 = {scores.mean():.2f}")

    print("\nHow to read F1 (0.00 = worst, 1.00 = perfect balance of Precision & Recall on Approved loans):")
    print("  - Here F1 = 1.00 means the Pipeline predicted every validation applicant right in all 4 rounds.")
    print("  - Caution: 1.00 happens here because this 20-row teaching dataset is small and clean;")
    print("    on real-world bank data, expect lower scores (e.g. 0.75-0.90) and verify on a sealed test set.")


def demo_2_gridsearch_tuning() -> None:
    """Automatically test multiple DecisionTree settings inside a Pipeline using GridSearchCV."""
    print("=== Demo 2: GridSearchCV (Automatic Hyperparameter Loop) ===")
    X = LOANS[NUM_COLS + CAT_COLS]
    y = LOANS[TARGET]

    pipe = Pipeline([
        ("prep", make_preprocessor()),
        ("model", DecisionTreeClassifier(random_state=RANDOM_STATE)),
    ])

    # Double underscore syntax: "<step_name>__<hyperparameter_name>".
    # Here "model__max_depth" tells GridSearchCV: "reach into the 'model' step and change max_depth".
    param_grid = {
        "model__max_depth": [1, 2, 3, None],   # 4 depth options
        "model__min_samples_leaf": [1, 2],     # x 2 leaf options = 8 total combos
    }

    # One-liner: Cross-Validation grades a model across 4 mini-exams instead of 1 lucky split.
    # GridSearchCV is just an automatic `for` loop that tests every setting combo on those
    # 4 mini-exams and hands you the winner.
    #
    # WHY DO WE NEED GridSearchCV?
    #   Instead of manually writing nested `for` loops to test max_depth and min_samples_leaf one by one,
    #   GridSearchCV automates the entire experiment and picks the winning combination fairly!
    #   Arguments explained:
    #     - pipe        : the full Pipeline (prep + model) to test on every fold.
    #     - param_grid  : dictionary of settings to try (4 depths x 2 leaf sizes = 8 combinations).
    #     - cv=cv       : use our exact 4-fold StratifiedKFold splitter (8 combos x 4 folds = 32 fits).
    #     - scoring="f1": grade every combination by its average Validation F1 score across all 4 folds.
    cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=RANDOM_STATE)
    search = GridSearchCV(pipe, param_grid=param_grid, cv=cv, scoring="f1")

    # search.fit(X, y):
    #   1. Runs all 32 fits (8 combos x 4 folds) and computes each combo's average CV F1.
    #   2. Picks the winning combo (`search.best_params_`) with the highest score (`search.best_score_`).
    #   3. Automatically retrains ONE final Pipeline on all of X, y using those winning settings!
    search.fit(X, y)

    combo_count = len(search.cv_results_["params"])
    print(f"Total combinations tested: {combo_count} (x 4 folds = {combo_count * 4} fits)")
    print("Winning settings (best_params_):", search.best_params_)
    print("Best average CV F1 (best_score_):", round(search.best_score_, 2))
    print("\nTip: When you have hundreds of combos, use RandomizedSearchCV(n_iter=10) to sample 10 random combos.")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_columntransformer_and_pipeline()
    demo_2_gridsearch_tuning()


if __name__ == "__main__":
    main()
