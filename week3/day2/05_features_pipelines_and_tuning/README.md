# Chapter 5: Feature Preprocessing, Pipelines & GridSearchCV

Handle missing values (`SimpleImputer`), text categories (`OneHotEncoder`), and mixed scales (`StandardScaler` / `MinMaxScaler`) inside a leak-free `ColumnTransformer` + `Pipeline`, then tune hyperparameters cleanly with `StratifiedKFold` and `GridSearchCV`.

## Files in This Folder

| File | What it does |
| --- | --- |
| `01_imputing_encoding_scaling.py` | 2 focused demos on 8 employees: Demo 1 = `SimpleImputer` + `OneHotEncoder`; Demo 2 = `StandardScaler` vs `MinMaxScaler`. |
| `02_pipeline_and_tuning.py` | 2 focused demos on 20 messy loans: Demo 1 = `ColumnTransformer` + `Pipeline` + 4-fold `StratifiedKFold`; Demo 2 = `GridSearchCV`. |
| `03_mini_loan_pipeline.py` | End-to-end CLI mini-project (`--demo` or interactive): loads `loan_pipeline.csv`, compares Logistic vs tuned Tree, and scores new applicants (even unseen cities like Quetta). |
| `data/loan_pipeline.csv` | The 20-applicant messy loan dataset (`income_k`, `credit`, `city`, `approved`). |
| `web/app.py` | Interactive Streamlit web app: upload `loan_pipeline.csv`, view 4-fold CV + `GridSearchCV` results, and test missing values / unseen cities live. |
| `lab5_pipelines.md` | Short 15-minute hands-on practice tasks. |

## Quick Run Commands

```bash
# First-time setup (once in your active .venv):
pip install -r week3/requirements.txt

# 1. Run the class demos:
python week3/day2/05_features_pipelines_and_tuning/01_imputing_encoding_scaling.py
python week3/day2/05_features_pipelines_and_tuning/02_pipeline_and_tuning.py

# 2. Run the CLI mini-project:
python week3/day2/05_features_pipelines_and_tuning/03_mini_loan_pipeline.py --demo
python week3/day2/05_features_pipelines_and_tuning/03_mini_loan_pipeline.py

# 3. Launch the Streamlit web app (upload data/loan_pipeline.csv):
streamlit run week3/day2/05_features_pipelines_and_tuning/web/app.py
```
