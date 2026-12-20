# Lab 5: Build a Leak-Free Pipeline & Tune a Model (Class 3A)

**Time Box:** 20 minutes.
**Starting Point:** Run `01_imputing_encoding_scaling.py` and `02_pipeline_and_tuning.py` (one demo at a time) first.

## Tasks
1. Copy `02_pipeline_and_tuning.py` to `my_labs/lab5_pipeline.py`.
2. Add one domain-informed feature to `LOANS`: `income_per_credit = income_k / credit` (compute safely after filling or inside a helper).
3. Swap `DecisionTreeClassifier` in `demo_2_gridsearch_tuning()` for `RandomForestClassifier(random_state=42)` and tune:
   - `model__n_estimators`: `[20, 50]`
   - `model__max_depth`: `[2, 4, None]`
4. Record the best hyperparameters and best 4-fold CV F1 score. Did tuning beat the default `LogisticRegression` pipeline?
