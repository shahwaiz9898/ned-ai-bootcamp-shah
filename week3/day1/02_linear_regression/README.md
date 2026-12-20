# Section 02: Multi-Feature Linear Regression & Metrics (Student Score Predictor)

**Domain:** Student exam score prediction (20-row messy CSV -> clean -> Linear Regression)
**Mini-Project:** Student Exam Score Predictor CLI + Streamlit Web App

## Learning Objectives
1. Scale from 1 feature (`2` parameters) to 3 features (`4` parameters: 3 weights + 1 bias).
2. Clean a messy 20-row CSV (Week 2 skills) and fill missing inputs using **training medians only** after the 80/20 split (zero leakage).
3. Compute and interpret **MAE**, **MSE**, **RMSE**, and **R²**.

## Files in This Folder
- `01_linear_regression_basics.py`: 2 demos (fit & read 4 learned parameters, predict a new student).
- `02_regression_metrics_and_errors.py`: MAE, MSE, RMSE, and R² on 3 students + why MSE catches large misses.
- `03_mini_student_score.py`: End-to-end CLI (`--demo` + interactive) on `data/student_performance_messy.csv`.
- `web/app.py`: Streamlit web UI for the Student Exam Score Predictor.
- `lab2_student_score.md`: 20-minute hands-on lab.
- `data/student_performance_messy.csv`: 20-row messy student dataset.

## Quick Run Commands (from repo root)
```bash
# First-time setup (install Week 3 packages into your active .venv)
pip install -r week3/requirements.txt

# Uncomment one demo at a time inside main()
python week3/day1/02_linear_regression/01_linear_regression_basics.py
python week3/day1/02_linear_regression/02_regression_metrics_and_errors.py

# Run the Student Exam Score Predictor CLI or Streamlit UI
python week3/day1/02_linear_regression/03_mini_student_score.py --demo
streamlit run week3/day1/02_linear_regression/web/app.py
```

**Next:** Switch from predicting a number to predicting Yes/No in [Section 03: Logistic Regression (Student Pass/Fail)](../03_logistic_regression/README.md).
