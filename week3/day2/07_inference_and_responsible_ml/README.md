# Chapter 7: Model Persistence (`joblib`), Input Checks & Fairness Audit

Save and reload fitted Pipelines with `joblib`, reject invalid inputs cleanly before `.predict_proba()`, remove PII columns (`customer_phone`), and audit subgroup fairness (North vs South Recall).

## Files in This Folder

| File | What it does |
| --- | --- |
| `01_train_save_and_predict.py` | Lean walkthrough: train a Pipeline once, save with `joblib.dump()`, reload with `joblib.load()`, run a simple `is_valid_loan()` input check, and score valid rows. |
| `02_responsible_ml_audit.py` | Lean audit script: drop PII (`customer_phone`) and compare overall Recall (`67%`) vs North (`100%`) and South (`33%`). |
| `03_mini_responsible_audit.py` | End-to-end CLI mini-project (`--demo` or interactive): combines PII drop, `joblib` save/reload, fairness table, and live input validation. |
| `data/audit_orders.csv` | The 12-order delivery audit dataset (`customer_phone`, `zone`, `distance_km`, `is_rainy`, `actual_late`, `pred_late`). |
| `web/app.py` | Interactive Streamlit web app: upload `audit_orders.csv`, inspect PII removal and North vs South fairness gap, and test invalid inputs (`-5 km`) live. |
| `lab7_inference_and_card.md` | Short 15-minute hands-on practice tasks. |

## Quick Run Commands

```bash
# First-time setup (once in your active .venv):
pip install -r week3/requirements.txt

# 1. Run the class scripts:
python week3/day2/07_inference_and_responsible_ml/01_train_save_and_predict.py
python week3/day2/07_inference_and_responsible_ml/02_responsible_ml_audit.py

# 2. Run the CLI mini-project:
python week3/day2/07_inference_and_responsible_ml/03_mini_responsible_audit.py --demo
python week3/day2/07_inference_and_responsible_ml/03_mini_responsible_audit.py

# 3. Launch the Streamlit web app (upload data/audit_orders.csv):
streamlit run week3/day2/07_inference_and_responsible_ml/web/app.py
```
