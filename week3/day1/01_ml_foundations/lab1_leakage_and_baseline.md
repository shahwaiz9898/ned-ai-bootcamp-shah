# Lab 1: Leakage Detective & Your First Baseline (Class 1)

## Problem Statement
> QuickBite wants a realistic wait-time estimate (in minutes) at the exact moment a customer clicks **Place Order**. Your job is to inspect `delivery_late.csv`, reject future-leaking columns, split the dataset cleanly, beat a median baseline, and explain one large prediction miss.

**Goal:** Practice the Universal 5-Step ML Template (inspect -> split -> baseline -> fit -> validate) and prove why future leakage and record IDs must stay out of `X`.
**Time Box:** 30 minutes.
**Starting Point:** Run `01_first_model_and_parameters.py` (all 3 demos one at a time) and `02_splits_baselines_and_leakage.py` (all 4 demos one at a time) first.

---

## Step-by-Step Tasks

1. Create a fresh file `my_labs/lab1_leakage_detective.py` (create `my_labs/` if needed) or copy `03_mini_leakage_detective.py`.
2. **Write the framing header (top comment):**
   - State the prediction moment (**immediately at checkout**).
   - List the target (`delivery_mins`) and its unit (minutes).
   - Name **two rejected columns** (`actual_prep_mins` and `is_late`, plus `order_id`) and write one sentence explaining why each must be excluded.
3. **Inspect before splitting:**
   - Load `week3/day1/01_ml_foundations/data/delivery_late.csv`.
   - Print `shape`, exact duplicate count (`duplicated().sum()`), and missing values per column (`isna().sum()`).
4. **Split once and never peek at test:**
   - Split into 180 train, 60 validation, and 60 sealed test rows using `random_state=42`.
5. **Compare baseline vs LinearRegression on validation:**
   - Fit `DummyRegressor(strategy="median")` on training rows and print its validation MAE in minutes.
   - Fit `LinearRegression()` on the 5 safe checkout columns and print its validation MAE in minutes.
   - Print each learned weight (`coef_`) beside its feature name and print `intercept_`.
6. **Inspect one large miss:**
   - Find the validation order with the largest absolute error using `(y_val - predictions).abs().idxmax()`.
   - Print its checkout clues, predicted wait, actual wait, and explain in plain English why the model missed.
7. **Experiment (Optional Stretch):**
   - What happens to validation MAE if you remove `is_rainy` from `SAFE_FEATURES`? Does error go up or down?

---

## Check Your Work
- Does your median baseline score **5.37 min** validation MAE and your honest 5-feature linear model score **3.67 min** validation MAE?
- Did you leave all 60 test rows completely untouched?
- Can you explain in one sentence why `actual_prep_mins` gives a lower validation MAE while breaking live checkout predictions?
