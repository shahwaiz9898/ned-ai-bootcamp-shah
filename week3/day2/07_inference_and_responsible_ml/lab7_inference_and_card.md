# Lab 7: Saved Pipelines, Input Validation & Fairness Audit (15 Minutes)

**Starting Point:** Run `01_train_save_and_predict.py` and `02_responsible_ml_audit.py` first.

## Tasks
1. In `01_train_save_and_predict.py`, add a 4th test row to `incoming_rows` with `credit_score = 250` and verify `is_valid_loan()` rejects it cleanly before `.predict_proba()`.
2. In `02_responsible_ml_audit.py`, explain in 1 sentence why `67%` overall Recall was misleading when you split by `zone` (`North` vs `South`).
3. Launch the Streamlit app (`streamlit run week3/day2/07_inference_and_responsible_ml/web/app.py`), upload `data/audit_orders.csv`, and test entering `-5` km to verify the rejection message.
4. Name one real-world calculation where you should use a plain Python `if / else` rule instead of Machine Learning.
