# Lab 4: Decision Trees, Random Forests & Exit Check (15 Minutes)

## Task 1: Inspect the Learned Loan Flowchart (5 min)
1. Run `python week3/day1/04_trees_and_random_forest/01_trees_and_forests.py` with `demo_1_decision_tree_flowchart()` active.
2. Read the printed Unicode tree and compare the learned cutoffs (`credit_score > 635`, `income_k > 57.5`) with the dataset minimums (`income_k >= 65k`, `credit_score >= 670`).
3. Uncomment `demo_2_random_forest_and_model_comparison()` in `main()` and check the 50-tree Random Forest vote on the new applicant.

## Task 2: Interactive Web App (5 min)
1. Run `streamlit run week3/day1/04_trees_and_random_forest/web/app.py`.
2. Upload `week3/day1/04_trees_and_random_forest/data/loan_applicants.csv`.
3. Set **Monthly income = 60** and **Credit score = 640** to compare DecisionTree's sharp `0%`/`100%` jump against RandomForest's mixed 50-tree vote.

## Task 3: End-of-Day Blank-File Exit Check (10 min)
Start from a blank Python file using `week3/day1/01_ml_foundations/data/print_jobs.csv` to predict `wait_mins` at submission time (drop `job_id` and future-leaking `elapsed_seconds`, split cleanly, beat `DummyRegressor`, and inspect one large miss).
