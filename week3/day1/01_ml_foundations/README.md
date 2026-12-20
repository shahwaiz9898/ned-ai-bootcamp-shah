# Section 01: ML Foundations, Parameters, Splits & Leakage

**Domain:** QuickBite (Karachi food delivery)
**Mini-Project:** Leakage Detective

## Learning Objectives
1. Explain the difference between a human-written rule (`PKR 50/km`) and a learned model (`y_hat = w * x + b`).
2. Define **feature**, **input (`x`)**, **parameter (`w`, `b`)**, **prediction (`y_hat`)**, and **target value (`y`)**.
3. Fit your first `LinearRegression` model in Python and inspect `.coef_` and `.intercept_`.
4. Follow the Universal 5-Step ML Template (inspect -> split -> baseline -> fit -> validate) and catch checkout data leakage.

## Files in This Folder
- `01_first_model_and_parameters.py` fits the [three quiet orders and five noisy orders](../../../playground/ml/delivery.html) in two demos.
- `02_splits_baselines_and_leakage.py` splits ten student rows, compares a median with linear regression and shows how a pass flag leaks the result.
- `03_mini_leakage_detective.py`: Interactive + `--demo` CLI comparing baseline, honest, and leaky models on QuickBite orders.
- `lab1_leakage_and_baseline.md`: 30-minute hands-on lab.
- `data/delivery_late.csv`: 300 fictional QuickBite completed orders (exact match to Saturday slides).
- `data/print_jobs.csv`: 100 fictional print-shop jobs for the end-of-day blank-file check.

## Quick Run Commands (from repo root)
```bash
# First-time setup (install Week 3 packages into your active .venv)
pip install -r week3/requirements.txt

# Uncomment one demo at a time inside main()
python week3/day1/01_ml_foundations/01_first_model_and_parameters.py
python week3/day1/01_ml_foundations/02_splits_baselines_and_leakage.py

# Run the Leakage Detective CLI
python week3/day1/01_ml_foundations/03_mini_leakage_detective.py --demo
python week3/day1/01_ml_foundations/03_mini_leakage_detective.py
```

Next, predict an exam score using three inputs in [Chapter 2 · Student Score Predictor](../02_linear_regression/README.md).
