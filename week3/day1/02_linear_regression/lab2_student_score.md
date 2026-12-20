# Lab 2: Student Exam Score Predictor (Class 2A)

## Problem Statement
> A teacher wants to predict a student's final exam score (out of 100) from their study hours, attendance, and previous score using `data/student_performance_messy.csv`.

**Goal:** Combine Week 2 Pandas cleaning with Week 3 Linear Regression, zero-leakage median imputation, and MAE / RMSE / R² evaluation.
**Time Box:** 20 minutes.
**Starting Point:** Run `01_linear_regression_basics.py` and `02_regression_metrics_and_errors.py` (one demo at a time) first.

---

## Step-by-Step Tasks

1. Open `week3/day1/02_linear_regression/data/student_performance_messy.csv` and spot all 4 messy data issues by eye (1 duplicate, text formats `'hrs'`/`'%'`/`'/100'`/`'eighty'`, impossible values `27 hrs`/`145%`/`130`, and missing cells).
2. Run `python week3/day1/02_linear_regression/03_mini_student_score.py --demo` and verify:
   - 20 raw rows clean down to **16 valid rows**.
   - Missing input cells are filled using `X_train.median()` **after** the 80/20 split.
   - `LinearRegression` beats `DummyRegressor (median)` on MAE, RMSE, and R².
3. Launch the Streamlit app (`streamlit run week3/day1/02_linear_regression/web/app.py`) and test two students:
   - Student A: `2 hrs` study, `55%` attendance, `50` prev score, `6 hrs` sleep.
   - Student B: `8 hrs` study, `95%` attendance, `85` prev score, `8 hrs` sleep.
4. **Experiment:** Copy `03_mini_student_score.py` to `my_labs/lab2_student_score.py` and remove `sleep_hours` from `FEATURES`. Does Test MAE get better or worse?
