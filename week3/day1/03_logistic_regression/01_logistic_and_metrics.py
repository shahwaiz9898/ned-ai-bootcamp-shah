"""
Week 3, Day 1, Chapter 3: Logistic Regression, Probabilities & Confusion Matrix
===============================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week3/day1/03_logistic_regression/01_logistic_and_metrics.py

WHAT PROBLEM WE ARE SOLVING & WHAT WE ARE TRYING TO ACHIEVE:
- In Chapter 2 (Linear Regression), we predicted a continuous NUMBER (exam score out of 100).
- Here (Logistic Regression), we switch to CLASSIFICATION: predicting a YES / NO outcome
  and a probability between 0% and 100%.
    Features (clues we GIVE the model): hours (study hours), attendance (attendance %)
    Target   (Yes/No answer to predict): passed (1 = passed, 0 = failed)
- Demo 1: Fit LogisticRegression on 16 students, inspect its learned weights & bias,
          verify `model.classes_`, read pass probabilities from `predict_proba()`,
          and see how changing the cutoff (0.50 vs 0.20) flips a borderline Yes/No decision without retraining.
- Demo 2: Expose the Accuracy Trap on 10 emails (8 normal, 2 spam) and compute the
          Confusion Matrix (TN, FP, FN, TP), Precision, Recall, and F1.
"""

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

# 16 clean student records you can read completely in one glance (passed: 1 = Yes, 0 = No):
STUDENTS = pd.DataFrame([
    {"hours": 1, "attendance": 50, "passed": 0},
    {"hours": 2, "attendance": 55, "passed": 0},
    {"hours": 2, "attendance": 65, "passed": 0},
    {"hours": 3, "attendance": 60, "passed": 0},
    {"hours": 3, "attendance": 70, "passed": 0},
    {"hours": 4, "attendance": 65, "passed": 0},
    {"hours": 4, "attendance": 75, "passed": 1},
    {"hours": 5, "attendance": 70, "passed": 0},
    {"hours": 5, "attendance": 80, "passed": 1},
    {"hours": 6, "attendance": 75, "passed": 1},
    {"hours": 6, "attendance": 85, "passed": 1},
    {"hours": 7, "attendance": 80, "passed": 1},
    {"hours": 7, "attendance": 90, "passed": 1},
    {"hours": 8, "attendance": 85, "passed": 1},
    {"hours": 8, "attendance": 95, "passed": 1},
    {"hours": 9, "attendance": 95, "passed": 1},
])

# Column names and experiment settings kept together at the top so they are easy to read and change:
FEATURES = ["hours", "attendance"]
TARGET = "passed"
TEST_SIZE = 0.25       # 25% of 16 rows = 4 validation students, 12 training students
RANDOM_STATE = 42      # locks the random shuffle so every run picks the exact same split
# Two DIFFERENT cutoff rules to test one by one in a loop (NOT [Yes, No]!):
#   - Rule 1 (cutoff = 0.50): if P(passed) >= 50% -> predict 1 (Yes), else 0 (No)  [default]
#   - Rule 2 (cutoff = 0.20): if P(passed) >= 20% -> predict 1 (Yes), else 0 (No)  [lower bar -> flips the 0.21 student to Yes]
CUTOFFS_TO_TEST = [0.50, 0.20]


def demo_1_logistic_and_thresholds() -> None:
    """Fit LogisticRegression, inspect weights & classes_, and compare cutoffs 0.50 vs 0.20."""
    print("=== Demo 1: LogisticRegression, Learned Weights, classes_ & Cutoffs ===")

    # Separate 2D feature table X (2 columns) and 1D binary target Series y (0 or 1).
    X = STUDENTS[FEATURES]
    y = STUDENTS[TARGET]

    # Stratified split: stratify=y keeps the same pass/fail ratio in both train and validation.
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )
    print(f"Stratified split -> {y_train} train students - {y_val} validation students")

    # Create and fit LogisticRegression on TRAINING rows only.
    # Inside .fit(): learns 2 weights + 1 bias (just like Linear Regression), then passes
    # the score (w1*hours + w2*attendance + bias) through the sigmoid curve to output 0..1 probabilities.
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)

    # Trailing underscores (_) mark learned parameters stored inside the fitted model:
    print("\nLearned parameters (2 weights + 1 bias = 3 total):")
    for feature_name, weight in zip(FEATURES, model.coef_[0]):
        print(f"  Weight for {feature_name:<12}: {weight:+.3f}")
    print(f"  Bias (intercept_)    : {model.intercept_[0]:+.3f}")

    # predict_proba() returns plain arrays like [0.79, 0.21] with NO column names.
    # model.classes_ is the column header telling us which index belongs to which label!
    # (scikit-learn sorts labels alphabetically/numerically, so e.g. ["late", "on_time"] puts "late" at row[0], not row[1]!)
    print("\nmodel.classes_ (column order):", model.classes_.tolist())

    # predict_proba(X_val) returns 2 numbers per student that add up to 1.0 (100%):
    # Because model.classes_ is [0, 1]:
    #   row[0] = probability of class 0 (fail)
    #   row[1] = probability of class 1 (pass)
    all_probs = model.predict_proba(X_val)
    print(f"Example row (Student 3): [{all_probs[2][0]:.2f}, {all_probs[2][1]:.2f}] -> row[0]=P(fail), row[1]=P(pass)")

    # Pull out only row[1] (the pass probability) for each validation student.
    # (Shortcut you may see in tutorials: model.predict_proba(X_val)[:, 1])
    pass_probs = []
    for row in all_probs:
        pass_probs.append(round(float(row[1]), 2))

    # Test each cutoff rule separately on the EXACT SAME probabilities (no retraining needed!):
    for cutoff in CUTOFFS_TO_TEST:
        preds = []
        for prob in pass_probs:
            # If the student's pass probability meets the cutoff -> 1 (Yes), else 0 (No):
            if prob >= cutoff:
                preds.append(1)
            else:
                preds.append(0)
        print(f"  Cutoff {cutoff:.2f} -> probs={pass_probs} -> preds={preds} | actual={y_val.tolist()}")

    # Predict for a BRAND-NEW student the model has never seen before:
    new_student = pd.DataFrame([{"hours": 5, "attendance": 78}])
    new_row = model.predict_proba(new_student)[0]  # [P(fail), P(pass)]
    new_pass_prob = float(new_row[1])
    decision = "PASS (1)" if new_pass_prob >= 0.50 else "FAIL (0)"
    print(f"\nNew student (hours=5, attendance=78) -> P(pass)={new_pass_prob:.1%} -> {decision} (at cutoff 0.50)")


def demo_2_accuracy_trap_and_confusion_matrix() -> None:
    """Show the Accuracy Trap on 10 emails (2 spam) and compute Precision, Recall, and F1."""
    print("=== Demo 2: Accuracy Trap & Confusion Matrix (10 Emails, 2 Spam) ===")
    actual = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1]  # 8 normal emails (0), 2 spam emails (1)

    # A lazy model that predicts "normal" (0) for every email gets 80% accuracy but catches 0 spam!
    lazy_preds = [0] * 10
    print(
        f"Lazy 'always normal' model -> accuracy={accuracy_score(actual, lazy_preds):.0%}, "
        f"recall={recall_score(actual, lazy_preds, zero_division=0):.2f} (caught 0 spam!)"
    )

    # Now compare a real spam filter using the 4 cells of the Confusion Matrix:
    #   TN = True Negative  -> normal email left in inbox (correct)
    #   FP = False Positive -> normal email wrongly sent to Spam (false alarm)
    #   FN = False Negative -> spam email left in inbox (missed spam)
    #   TP = True Positive  -> spam email caught and sent to Spam (good catch)
    filter_preds = [0, 0, 0, 0, 0, 0, 0, 1, 1, 0]
    tn, fp, fn, tp = confusion_matrix(actual, filter_preds, labels=[0, 1]).ravel()
    print("\nReal filter confusion matrix:")
    print(f"  TN (True Negative  - normal kept in inbox) : {tn}")
    print(f"  FP (False Positive - normal false alarm)   : {fp}")
    print(f"  FN (False Negative - missed spam)          : {fn}")
    print(f"  TP (True Positive  - caught spam)          : {tp}")
    # How to read these 3 scores (each is 0.00 = worst to 1.00 = perfect):
    #   Precision = TP / (TP + FP) = 1 / 2 = 0.50 -> of the 2 emails flagged as spam, only half were real spam
    #   Recall    = TP / (TP + FN) = 1 / 2 = 0.50 -> of the 2 real spam emails, it only caught half
    #   F1        = 2 * (P * R) / (P + R)  = 0.50 -> combined score; only high if BOTH Precision & Recall are high
    print(
        f"Precision={precision_score(actual, filter_preds):.2f} | "
        f"Recall={recall_score(actual, filter_preds):.2f} | "
        f"F1={f1_score(actual, filter_preds):.2f}"
    )


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_logistic_and_thresholds()
    demo_2_accuracy_trap_and_confusion_matrix()


if __name__ == "__main__":
    main()
