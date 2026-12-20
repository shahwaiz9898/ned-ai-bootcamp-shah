# DeliveryIQ: Late-Delivery Warning App

Predicts at checkout whether a food delivery is likely to be late, and shows a warning in a Streamlit app. Built for Week 3 (Machine Learning) of the PSEB / NED AI Engineering Bootcamp, starting from the course's DeliveryIQ starter (Track A).

## What I added to the starter
1. **New feature** (`pipeline.py`): `estimated_total_mins = estimated_prep_mins + 2 * distance_km`, using checkout information only.
2. **Model comparison** (`train.py`): baseline vs Logistic Regression, three tree depths and three forest depths on the same validation split, plus a cutoff table, confusion matrix, one false alarm and one miss, and a single sealed-test score.
3. **Clean rejection of bad rows** (`predict.py`): invalid orders are logged with the row number and reason and saved to `outputs/rejected_orders.csv`.
4. **Batch CSV upload** (`app.py`): upload many orders, see counts, download the results.
5. **Model card** (`MODEL_CARD.md`) and extra tests.

## Files

| File | Purpose |
| --- | --- |
| `pipeline.py` | Checkout-safe features + `ColumnTransformer` + `Pipeline` |
| `train.py` | Split, compare models, choose cutoff, save `artifacts/deliveryiq_v1.joblib` |
| `predict.py` | Pydantic input checks + batch scoring with the saved model |
| `app.py` | Streamlit app: single order, CSV upload, model card |
| `MODEL_CARD.md` | Intended use, results, cutoff choice, limitations |
| `tests/` | pytest checks |
| `data/` | 300 fictional orders, new orders, and a sample file with bad rows |

## Setup and run

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
pip install pandas scikit-learn streamlit joblib pydantic pytest

python train.py          # train, compare models and save the winner
python predict.py        # score data/new_orders.csv
python -m pytest -q      # run tests
streamlit run app.py     # open the app
```

In the app, try uploading `data/new_orders_with_errors.csv` to see bad rows rejected.

## Results (validation)
The winning model is a depth-2 Decision Tree with F1 0.67 (precision 0.62, recall 0.71) at cutoff 0.35, against 0.00 for the always-on-time baseline. The sealed test F1 is 0.50. See [MODEL_CARD.md](MODEL_CARD.md) for details and limitations.

All data is fictional.
