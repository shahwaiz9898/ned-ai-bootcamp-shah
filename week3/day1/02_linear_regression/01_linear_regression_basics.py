"""
Week 3, Day 1, Chapter 2: Multi-Feature Linear Regression (Student Exam Scores)
===============================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week3/day1/02_linear_regression/01_linear_regression_basics.py

WHAT WE ARE TRYING TO DO HERE:
- Scale Linear Regression from 1 feature (2 parameters) to 3 features (4 parameters):
    Features (columns we GIVE the model): study_hours, attendance, previous_score
    Target   (answer we want to predict): exam_score (out of 100)
- Remember the difference:
    * Feature   = a column in the table (3 features here)
    * Parameter = a number `.fit()` learns from training rows (3 weights + 1 bias = 4 parameters)
"""

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

# 12 clean student records you can read completely in one glance:
STUDENTS = pd.DataFrame([
    {"study_hours": 1.5, "attendance": 50, "previous_score": 45, "exam_score": 46},
    {"study_hours": 2.0, "attendance": 55, "previous_score": 48, "exam_score": 50},
    {"study_hours": 3.0, "attendance": 62, "previous_score": 55, "exam_score": 58},
    {"study_hours": 3.5, "attendance": 68, "previous_score": 58, "exam_score": 62},
    {"study_hours": 4.0, "attendance": 70, "previous_score": 60, "exam_score": 65},
    {"study_hours": 5.0, "attendance": 78, "previous_score": 68, "exam_score": 73},
    {"study_hours": 5.5, "attendance": 82, "previous_score": 72, "exam_score": 78},
    {"study_hours": 6.0, "attendance": 85, "previous_score": 74, "exam_score": 81},
    {"study_hours": 7.0, "attendance": 90, "previous_score": 80, "exam_score": 86},
    {"study_hours": 7.5, "attendance": 92, "previous_score": 84, "exam_score": 89},
    {"study_hours": 8.0, "attendance": 94, "previous_score": 86, "exam_score": 91},
    {"study_hours": 8.5, "attendance": 96, "previous_score": 90, "exam_score": 94},
])
FEATURES = ["study_hours", "attendance", "previous_score"]
TARGET = "exam_score"


def demo_1_fit_and_inspect_weights() -> None:
    """Split 12 students (80/20), fit LinearRegression, and read all 4 learned parameters."""
    print("=== Demo 1: Multi-Feature Linear Regression (3 Weights + 1 Bias = 4 Parameters) ===")

    # 80/20 split: test_size=0.20 holds out 20% of 12 rows (rounds up to 3 test students, 9 train students).
    # random_state=42 locks the random shuffle so every run picks the exact same train & test rows.
    train_df, test_df = train_test_split(STUDENTS, test_size=0.20, random_state=42)
    print(f"80/20 split -> {len(train_df)} train students / {len(test_df)} test students")

    # Separate 2D feature table X (3 columns) and 1D target Series y (exam_score) from TRAINING rows only.
    X_train = train_df[FEATURES]
    y_train = train_df[TARGET]

    # Create an untrained LinearRegression model and call .fit(X_train, y_train).
    # Inside .fit(): scikit-learn uses Ordinary Least Squares (direct math formula) to find
    # the 3 weights and 1 bias that minimize MSE (squared error) on the 9 training students.
    model = LinearRegression()
    model.fit(X_train, y_train)

    # Trailing underscores (_) mark learned parameters stored inside the fitted model:
    # - model.coef_ holds 3 learned weights (one per feature, in the exact order of FEATURES).
    # - model.intercept_ holds the 1 learned bias (shifts the prediction so it passes through the averages).
    print("\nLearned parameters (3 weights + 1 bias = 4 total):")
    for feature_name, weight in zip(FEATURES, model.coef_):
        print(f"  Weight for {feature_name:<15}: {weight:+.3f} marks per unit")
    print(f"  Bias (model.intercept_)    : {model.intercept_:+.2f} marks")


def demo_2_predict_new_student() -> None:
    """Predict the exam score for one brand-new student using a 1-row DataFrame."""
    print("=== Demo 2: Predict a New Student's Exam Score ===")

    # Fit on the 12-student table so the model learns all 4 parameters.
    model = LinearRegression()
    model.fit(STUDENTS[FEATURES], STUDENTS[TARGET])

    # Wrap one new student's inputs in a 1-row DataFrame so column names match what .fit() saw.
    new_student = pd.DataFrame([{
        "study_hours": 6.0,
        "attendance": 90.0,
        "previous_score": 75.0,
    }])

    # .predict() returns a 1D array of predictions (one per row); [0] grabs the single score.
    # Behind the scenes it computes: w1*6.0 + w2*90.0 + w3*75.0 + bias.
    score = model.predict(new_student)[0]
    print(f"New student (6 hrs study, 90% attendance, 75 prev) -> {score:.1f} / 100")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_fit_and_inspect_weights()
    demo_2_predict_new_student()


if __name__ == "__main__":
    main()
