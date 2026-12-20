# Chapter 4: Decision Trees & Random Forests

Learn how a **Decision Tree** discovers automatic `if / else` flowchart rules from training data, how a **Random Forest** averages 50 trees voting together, and why we compare all 4 classifiers fairly on the exact same train/validation split.

## Files in This Folder

| File | What it does |
| --- | --- |
| `01_trees_and_forests.py` | 2 focused demos (run one at a time): Demo 1 = Loan Approval Decision Tree (`print_pretty_tree()`, `max_depth=1, 2, None`, new applicant); Demo 2 = 4-model comparison + 50-tree Random Forest vote. |
| `data/loan_applicants.csv` | The 16-applicant loan dataset (`income_k`, `credit_score`, `approved`) to upload in the Streamlit web app. |
| `web/app.py` | Interactive Streamlit web app: upload `loan_applicants.csv`, compare all 4 models, adjust `max_depth`, view learned rules, and test any new applicant. |
| `lab4_loan_trees.md` | Short hands-on practice tasks + end-of-day blank-file exit check. |

## Quick Run Commands

```bash
# First-time setup (once in your active .venv):
pip install -r week3/requirements.txt

# 1. Run the class demos (uncomment Demo 1 or Demo 2 in main()):
python week3/day1/04_trees_and_random_forest/01_trees_and_forests.py

# 2. Launch the Streamlit Loan Approval web app (upload data/loan_applicants.csv):
streamlit run week3/day1/04_trees_and_random_forest/web/app.py
```
