# Chapter 3: Logistic Regression & Classification

Predict Yes/No outcomes (`0` or `1`), read probabilities with `model.classes_` + `predict_proba()`, tune decision cutoffs without retraining, and evaluate classifiers with Confusion Matrix, Precision, Recall, and F1.

## Files in This Folder

| File | What it does |
| --- | --- |
| `01_logistic_and_metrics.py` | 2 focused demos (run one at a time): Demo 1 = 16 students Pass/Fail + cutoffs + new student prediction; Demo 2 = 10 emails Accuracy Trap + Confusion Matrix + Precision/Recall/F1. |
| `02_mini_student_pass_fail.py` | End-to-end CLI mini-project (`--demo` or interactive): loads `student_pass_fail.csv`, compares DummyClassifier vs LogisticRegression, compares cutoffs, and predicts any student you enter. |
| `data/student_pass_fail.csv` | The 16-student dataset (`hours`, `attendance`, `passed`) used by both the CLI mini-project and Streamlit web app. |
| `web/app.py` | Interactive Streamlit web app: upload `student_pass_fail.csv`, predict Pass/Fail for any student, and slide the decision cutoff live. |
| `lab3_pass_fail.md` | Short 15-minute hands-on practice tasks. |

## Quick Run Commands

```bash
# First-time setup (once in your active .venv):
pip install -r week3/requirements.txt

# 1. Run the class demos (uncomment Demo 1 or Demo 2 in main()):
python week3/day1/03_logistic_regression/01_logistic_and_metrics.py

# 2. Run the CLI mini-project (quick demo or interactive):
python week3/day1/03_logistic_regression/02_mini_student_pass_fail.py --demo
python week3/day1/03_logistic_regression/02_mini_student_pass_fail.py

# 3. Launch the Streamlit Pass/Fail web app (upload data/student_pass_fail.csv):
streamlit run week3/day1/03_logistic_regression/web/app.py
```
