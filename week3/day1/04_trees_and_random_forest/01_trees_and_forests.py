"""
Week 3, Day 1, Chapter 4: Decision Trees & Random Forests (Beginner Walkthrough)
==============================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week3/day1/04_trees_and_random_forest/01_trees_and_forests.py

WHAT PROBLEM WE ARE SOLVING & WHAT WE ARE TRYING TO ACHIEVE:
- Imagine a bank deciding whether to APPROVE (1) or REJECT (0) a loan based on 2 clues:
    Features (inputs we GIVE the model):
      - income_k     : monthly income in thousands (PKR)
      - credit_score : credit score (300 to 850; higher = better history)
    Target (Yes/No answer to predict):
      - approved     : 1 = Approved, 0 = Rejected

- Real pattern hidden inside our 16-row dataset:
    - Approved rows (1): income_k >= 65k  AND  credit_score >= 670
    - Rejected rows (0): below either minimum (e.g. income=50k with credit=680 is rejected!)
  The Decision Tree discovers its own split thresholds right in the gap between those groups
  (credit_score > 635 AND income_k > 57.5 on the 12 training rows).

- In Chapter 3 (Logistic Regression), the model learned weights + bias (a math formula).
- Here we learn TWO famous tree-based models that think like human flowcharts instead:
    1. Decision Tree  = ONE `if / else` flowchart that `.fit()` writes automatically from data.
    2. Random Forest  = A committee of MANY (e.g. 50) different Decision Trees that vote together.

- Demo 1: Train ONE Decision Tree on 16 loan applicants, print the exact `if / else` rules it
          learned (`export_text()`), and predict a brand-new applicant.
- Demo 2: Test different `max_depth` limits (`1`, `2`, `None`) and compare Train F1 vs Validation F1.
- Demo 3: Train a Random Forest (50 trees) and compare all 4 classifiers (Dummy, Logistic,
          Decision Tree, Random Forest) on the exact same train/validation split.
"""

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

# 16 past loan applicants you can read completely in one glance:
#   income_k = monthly income in thousands, credit_score = 300..850, approved = 1 (Yes) or 0 (No).
#   Rule in this data: income_k >= 65 AND credit_score >= 670 to get loan approval (1).
APPLICANTS = pd.DataFrame([
    {"income_k": 40,  "credit_score": 520, "approved": 0},
    {"income_k": 45,  "credit_score": 580, "approved": 0},
    {"income_k": 55,  "credit_score": 560, "approved": 0},
    {"income_k": 60,  "credit_score": 610, "approved": 0},
    {"income_k": 70,  "credit_score": 590, "approved": 0},
    {"income_k": 85,  "credit_score": 600, "approved": 0},
    {"income_k": 90,  "credit_score": 550, "approved": 0},
    {"income_k": 50,  "credit_score": 680, "approved": 0},  # high credit, but income too low -> rejected
    {"income_k": 75,  "credit_score": 670, "approved": 1},
    {"income_k": 80,  "credit_score": 700, "approved": 1},
    {"income_k": 95,  "credit_score": 690, "approved": 1},
    {"income_k": 110, "credit_score": 720, "approved": 1},
    {"income_k": 120, "credit_score": 740, "approved": 1},
    {"income_k": 130, "credit_score": 760, "approved": 1},
    {"income_k": 100, "credit_score": 710, "approved": 1},
    {"income_k": 65,  "credit_score": 730, "approved": 1},
])

# Column names and experiment settings kept together at the top:
FEATURES = ["income_k", "credit_score"]
TARGET = "approved"
TEST_SIZE = 0.25       # 25% of 16 rows = 4 held-out validation applicants, 12 training applicants
RANDOM_STATE = 42      # locks the random shuffle so every run picks the exact same split
APPROVAL_CUTOFF = 0.50 # Approval rule: if P(approved) >= 0.50 -> APPROVED (1), else REJECTED (0)


def print_pretty_tree(raw_rules: str) -> None:
    """Turn sklearn's export_text() output into a clean Unicode if/else tree for the console."""
    lines = [line for line in raw_rules.strip().splitlines() if line.strip()]
    depths = [line.count("|   ") for line in lines]

    def has_sibling_below(idx: int, depth: int) -> bool:
        for later_depth in depths[idx + 1:]:
            if later_depth < depth:
                return False
            if later_depth == depth:
                return True
        return False

    print("[Start: Loan Application]")
    open_pipes: list[bool] = []
    for idx, line in enumerate(lines):
        depth = depths[idx]
        text = line.split("|--- ", 1)[1]
        label = ("Decision: " + text[7:]) if text.startswith("class: ") else ("if " + text)

        more_siblings = has_sibling_below(idx, depth)
        prefix = "".join("│   " if is_open else "    " for is_open in open_pipes[:depth])
        branch = "├── " if more_siblings else "└── "
        print(f"{prefix}{branch}{label}")

        open_pipes = open_pipes[:depth] + [more_siblings]


def demo_1_decision_tree_flowchart() -> None:
    """Learn an automatic if/else flowchart, inspect max_depth, and predict a new applicant."""
    print("=== Demo 1: Decision Tree (Automatic if/else Flowchart) ===")

    # Step 1: Separate 2D feature table X (inputs) and 1D target column y (answer).
    X = APPLICANTS[FEATURES]
    y = APPLICANTS[TARGET]

    # Step 2: Stratified split keeps the same Approved/Rejected ratio in train and validation.
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )
    print(f"Stratified split -> {len(X_train)} train applicants / {len(X_val)} validation applicants\n")

    # Step 3: Create and fit ONE Decision Tree.
    # max_depth=2 is a HYPERPARAMETER (we choose it BEFORE .fit()):
    #   It tells the tree: "You may ask at most 2 nested if/else questions."
    # Inside .fit(): the tree searches training rows to discover the exact cutoff numbers
    #   (those cutoff numbers are the LEARNED PARAMETERS!).
    tree = DecisionTreeClassifier(max_depth=2, random_state=RANDOM_STATE)
    tree.fit(X_train, y_train)

    # export_text() extracts the exact if/else rules the tree invented from training data.
    # Passing class_names replaces raw 0/1 with plain-English labels (REJECTED / APPROVED):
    approved_train = APPLICANTS[APPLICANTS[TARGET] == 1]
    min_income = int(approved_train["income_k"].min())
    min_credit = int(approved_train["credit_score"].min())
    print(f"Observed approval criteria in data: income_k >= {min_income}k AND credit_score >= {min_credit}")
    print("Flowchart rules learned automatically by DecisionTree(max_depth=2):")
    raw_rules = export_text(tree, feature_names=FEATURES, class_names=["REJECTED (0)", "APPROVED (1)"])
    print_pretty_tree(raw_rules)

    # Predict for a BRAND-NEW applicant walking into the bank.
    # Approval rule:
    #   - If the tree puts the applicant in an APPROVED leaf (or P(approved) >= APPROVAL_CUTOFF) -> APPROVED (1)
    #   - Otherwise -> REJECTED (0)
    new_applicant = pd.DataFrame([{"income_k": 85, "credit_score": 710}])
    tree_approve_prob = float(tree.predict_proba(new_applicant)[0][1])
    decision = "APPROVED (1)" if tree_approve_prob >= APPROVAL_CUTOFF else "REJECTED (0)"
    print(f"\nApproval rule: P(approved) >= {APPROVAL_CUTOFF:.0%} -> APPROVED (1), else REJECTED (0)")
    print(f"New applicant (income=85k, credit=710) -> P(approved)={tree_approve_prob:.0%} -> DecisionTree says: {decision}")


def demo_2_max_depth_check() -> None:
    """Compare max_depth = 1, 2, None to see how tree depth affects Train vs Validation F1."""
    print("=== Demo 2: Comparing max_depth (Number of Nested if/else Levels) ===")

    X = APPLICANTS[FEATURES]
    y = APPLICANTS[TARGET]
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    # Always check BOTH Train F1 and Validation F1!
    #   - Both low                -> Underfitting (too simple)
    #   - Train 1.00, Val drops   -> Overfitting  (memorized training rows)
    for depth in [1, 2, None]:
        tree = DecisionTreeClassifier(max_depth=depth, random_state=RANDOM_STATE)
        tree.fit(X_train, y_train)
        train_f1 = f1_score(y_train, tree.predict(X_train), zero_division=0)
        val_f1 = f1_score(y_val, tree.predict(X_val), zero_division=0)
        print(f"  max_depth={str(depth):<4} -> Train F1={train_f1:.2f} | Validation F1={val_f1:.2f}")


def demo_3_random_forest_and_model_comparison() -> None:
    """Compare Dummy, LogisticRegression, DecisionTree (1 tree), and RandomForest (50 trees)."""
    print("=== Demo 3: Random Forest (Committee of 50 Trees) & Fair Comparison ===")

    X = APPLICANTS[FEATURES]
    y = APPLICANTS[TARGET]
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    # IMPORTANT NOTE:
    # Because this 16-row table is tiny (only 4 validation rows) and completely clean,
    # LogisticRegression, DecisionTree, and RandomForest will ALL tie at 1.00 here.
    # The goal of this demo is NOT to compare which algorithm is "best"; it is to show
    # that scikit-learn lets you swap 4 completely different models using the EXACT same
    # .fit(X_train, y_train) and .predict(X_val) pattern!
    #   - DummyClassifier:    lazy baseline (always predicts the most common class)
    #   - LogisticRegression: math formula (weights + bias + S-curve)
    #   - DecisionTree:       1 if/else flowchart (easy to read, can overfit if too deep)
    #   - RandomForest:       50 different trees trained on random slices -> averages their votes
    models = [
        ("DummyClassifier (baseline)", DummyClassifier(strategy="most_frequent")),
        ("LogisticRegression", LogisticRegression(max_iter=1000)),
        ("DecisionTree (1 tree)", DecisionTreeClassifier(max_depth=2, random_state=RANDOM_STATE)),
        ("RandomForest (50 trees)", RandomForestClassifier(n_estimators=50, random_state=RANDOM_STATE)),
    ]

    print("Note: All 3 real models tie at 1.00 due to our small, clean 16-row dataset.")
    print("Goal here is to see the shared .fit()/.predict() API, not to crown a winner.\n")
    print(f"{'Model':<28} | {'Train F1':>8} | {'Val F1':>6}")
    print("-" * 50)
    for name, model in models:
        model.fit(X_train, y_train)
        train_f1 = f1_score(y_train, model.predict(X_train), zero_division=0)
        val_f1 = f1_score(y_val, model.predict(X_val), zero_division=0)
        print(f"{name:<28} | {train_f1:>8.2f} | {val_f1:>6.2f}")

    # Test our Random Forest (50 trees voting together) on a brand-new applicant.
    # Approval rule: if the average vote P(approved) >= APPROVAL_CUTOFF -> APPROVED (1), else REJECTED (0).
    forest = models[-1][1]
    new_applicant = pd.DataFrame([{"income_k": 85, "credit_score": 710}])
    raw_row = forest.predict_proba(new_applicant)[0]  # [P(rejected), P(approved)]
    approve_prob = float(raw_row[1])
    decision = "APPROVED (1)" if approve_prob >= APPROVAL_CUTOFF else "REJECTED (0)"
    print(f"\nApproval rule: average vote P(approved) >= {APPROVAL_CUTOFF:.0%} -> APPROVED (1), else REJECTED (0)")
    print(f"New applicant (income=85k, credit=710) -> 50-tree RandomForest vote: {approve_prob:.0%} Approve -> {decision}")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    demo_1_decision_tree_flowchart()
    # demo_2_max_depth_check()
    # demo_3_random_forest_and_model_comparison()


if __name__ == "__main__":
    main()
