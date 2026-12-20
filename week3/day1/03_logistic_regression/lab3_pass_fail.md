# Lab 3: Logistic Regression, Cutoffs & Confusion Matrix (15 Minutes)

## Task 1: Inspect Probabilities & Cutoffs (5 min)
1. Run `python week3/day1/03_logistic_regression/01_logistic_and_metrics.py` with `demo_1_logistic_and_thresholds()` active.
2. Check `model.classes_` (`[0, 1]`) and explain in 1 sentence what `row[0]` and `row[1]` mean for Student 3 (`[0.79, 0.21]`).
3. Change `new_student` in Demo 1 to `{"hours": 3, "attendance": 62}` and re-run. Does the model predict PASS or FAIL?

## Task 2: Confusion Matrix & Spam Filter (5 min)
1. Uncomment `demo_2_accuracy_trap_and_confusion_matrix()` in `main()` and run the file.
2. Explain why the lazy model gets `80%` accuracy yet `0.00` recall.
3. Update `filter_preds` so it catches both spam emails (`TP = 2, FN = 0`) and observe what happens to Precision, Recall, and F1.

## Task 3: Interactive Web App (5 min)
1. Run `streamlit run week3/day1/03_logistic_regression/web/app.py`.
2. Upload `week3/day1/03_logistic_regression/data/student_pass_fail.csv`.
3. Slide the **Decision cutoff** from `0.50` down to `0.20` and watch the validation Confusion Matrix (`TN`, `FP`, `FN`, `TP`) update live.
