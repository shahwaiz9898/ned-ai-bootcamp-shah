# Day 1 (Saturday): ML Foundations, Core Algorithms & Evaluation

Start with [Week 3 setup](../README.md) and open the [Delivery Playground](../../playground/ml/delivery.html) or [ML Playground](../../playground/ml/index.html#foundations).

Every basics script follows the Week 2 format: read the top docstring for context and the run command, then uncomment **one `demo_*()` function at a time** inside `main()`.

## Saturday Flow (4 Focused Sections)

| Section | Focus | Mini-Project & Lab | Core Numbers to Verify |
| --- | --- | --- | --- |
| [01 · ML Foundations](01_ml_foundations/README.md) | Written rule vs learned model, parameters (`w`, `b`), `.fit()`, splits, baselines, checkout leakage | **Leakage Detective** (`lab1_leakage_and_baseline.md`) | Pizza: `w = 2.0`, `b = 10.0`; Orders: baseline MAE `5.37 min` vs linear MAE `3.67 min` |
| [02 · Linear Regression](02_linear_regression/README.md) | Multi-feature `w1*x1 + ... + b`, Week 2 cleaning + zero-leakage median fill, MAE/MSE/RMSE/R² | **Student Score Predictor** CLI + Streamlit UI (`lab2_student_score.md`) | 20 raw -> 16 clean rows; Dummy MAE `18.00` vs Linear MAE `0.51` |
| [03 · Logistic Regression](03_logistic_regression/README.md) | Probabilities, `model.classes_`, `stratify=y`, accuracy trap, confusion matrix, cutoffs | **Student Pass/Fail** CLI + Streamlit UI (`lab3_pass_fail.md`) | 16 students (`0.50` vs `0.20` cutoff); 10 emails (`TN=7, FP=1, FN=1, TP=1`) |
| [04 · Trees & Random Forests](04_trees_and_random_forest/README.md) | `export_text()`, `max_depth`, Random Forest voting, 4-model loop | **Loan Approval** Streamlit UI + Exit Check (`lab4_loan_trees.md`) | Tree cutoffs `credit_score > 635`, `income_k > 57.5`; 50-tree vote `84%` |

## Setup & Package Installation (First Time)
If you see `ModuleNotFoundError: No module named 'sklearn'`, install the Week 3 packages into your active `.venv` (or create a dedicated `week3/.venv`):

```bash
# Option A: Already inside an activated .venv (from Week 1 or Week 2)
pip install -r week3/requirements.txt

# Option B: Create and activate a fresh Week 3 environment (from repo root)
python3 -m venv week3/.venv
source week3/.venv/bin/activate        # macOS / Linux
# Windows PowerShell: week3\.venv\Scripts\Activate.ps1
pip install -r week3/requirements.txt
```

## Quick Run Commands
From the repository root (with `week3/.venv` activated):
```bash
python week3/day1/01_ml_foundations/01_first_model_and_parameters.py
python week3/day1/02_linear_regression/03_mini_student_score.py --demo
python week3/day1/03_logistic_regression/02_mini_student_pass_fail.py --demo
python week3/day1/04_trees_and_random_forest/01_trees_and_forests.py
```

[Continue to Day 2 (Sunday)](../day2/README.md)
