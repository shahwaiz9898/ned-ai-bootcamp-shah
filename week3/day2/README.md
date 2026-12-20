# Day 2 (Sunday): Pipelines, K-Means, Responsible ML & DeliveryIQ

Every basics script follows the Week 2 format: read the top docstring for setup + context, then uncomment **one `demo_*()` function at a time** inside `main()`.

Open the [Day 2 playground](../../playground/ml/index.html#features) to explore the examples before running the scripts.

## Sunday Flow (4 Focused Sections)

| Section | Focus | Scripts, Web Apps & Labs |
| --- | --- | --- |
| [05 · Features, Pipelines & Tuning](05_features_pipelines_and_tuning/README.md) | `SimpleImputer`, `OneHotEncoder`, `StandardScaler`, `ColumnTransformer`, `Pipeline`, `StratifiedKFold`, `GridSearchCV` | `01_imputing_encoding_scaling.py`, `02_pipeline_and_tuning.py`, `03_mini_loan_pipeline.py`, `web/app.py`, `lab5_pipelines.md` |
| [06 · K-Means Clustering](06_kmeans_clustering/README.md) | Unsupervised learning (no `y`), scaling effect, choosing `k` by business sense, cautious profiling | `01_kmeans_basics.py`, `02_mini_shopper_segments.py`, `web/app.py`, `lab6_shopper_clusters.md` |
| [07 · Inference & Responsible ML](07_inference_and_responsible_ml/README.md) | `joblib` save/load, simple input checks, Privacy (drop PII), Subgroup Fairness (North vs South) | `01_train_save_and_predict.py`, `02_responsible_ml_audit.py`, `03_mini_responsible_audit.py`, `web/app.py`, `lab7_inference_and_card.md` |
| [08 · DeliveryIQ Starter](08_deliveryiq_starter/README.md) | 150-minute Class 5 TA Sprint (4-file starter + `MODEL_CARD.md` + `pytest`) | `pipeline.py`, `train.py`, `predict.py`, `app.py` |

## Quick Verification (DeliveryIQ Starter Tests)
```bash
python -m pytest -q week3/day2/08_deliveryiq_starter/tests
```
