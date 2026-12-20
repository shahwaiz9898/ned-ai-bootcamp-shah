"""
DeliveryIQ Instructor Reference (Class 5 TA Sprint) - File 3 of 4: predict.py
=============================================================================
Run from repo root (after train.py):
  python instructor-solutions/week3/deliveryiq_reference/predict.py

Loads `artifacts/deliveryiq_v1.joblib` in a fresh process, validates each order with
Pydantic before calling `.predict_proba()`, and scores `data/new_orders.csv`.
"""

from pathlib import Path
import joblib
import pandas as pd
from pydantic import BaseModel, Field, ValidationError

from pipeline import MODEL_FEATURES, add_domain_features

ROOT = Path(__file__).resolve().parent
ARTIFACT_PATH = ROOT / "artifacts" / "deliveryiq_v1.joblib"
NEW_ORDERS_PATH = ROOT / "data" / "new_orders.csv"


class OrderInput(BaseModel):
    """Schema enforced before any order reaches the ML pipeline."""
    distance_km: float = Field(..., gt=0, le=50)
    item_count: int = Field(..., ge=1, le=50)
    estimated_prep_mins: float = Field(..., ge=1, le=120)
    is_rainy: int = Field(..., ge=0, le=1)
    is_peak_hour: int = Field(..., ge=0, le=1)


def score_order(raw_order: dict, threshold: float = 0.35, model=None) -> dict:
    """Validate one checkout order with Pydantic and return late probability + warning flag."""
    valid = OrderInput(**raw_order)
    pipe = model if model is not None else joblib.load(ARTIFACT_PATH)
    row_df = add_domain_features(pd.DataFrame([valid.model_dump()]))
    prob_late = float(pipe.predict_proba(row_df[MODEL_FEATURES])[0, 1])
    return {
        "prob_late": round(prob_late, 3),
        "warn_late": prob_late >= threshold,
    }


def score_dataframe(df: pd.DataFrame, threshold: float = 0.35, model=None) -> pd.DataFrame:
    """Batch-score a DataFrame, rejecting invalid rows cleanly for ops monitoring."""
    pipe = model if model is not None else joblib.load(ARTIFACT_PATH)
    results = []
    rejected_count = 0
    for row_index, row in df.iterrows():
        try:
            scored = score_order(row.to_dict(), threshold=threshold, model=pipe)
            results.append({**row.to_dict(), **scored, "status": "OK"})
        except ValidationError as err:
            rejected_count += 1
            reason = err.errors()[0]["msg"]
            results.append({
                **row.to_dict(),
                "prob_late": None,
                "warn_late": False,
                "status": f"REJECTED (row {row_index}): {reason}",
            })
    if rejected_count > 0:
        print(f"[ops-monitor] Rejected {rejected_count} invalid order(s) before inference.")
    return pd.DataFrame(results)


def score_csv(csv_path: Path, threshold: float = 0.35) -> pd.DataFrame:
    """Read a CSV file and batch-score all rows."""
    return score_dataframe(pd.read_csv(csv_path), threshold=threshold)


if __name__ == "__main__":
    if not ARTIFACT_PATH.exists():
        raise FileNotFoundError(
            "Run `python instructor-solutions/week3/deliveryiq_reference/train.py` first."
        )
    scored_df = score_csv(NEW_ORDERS_PATH, threshold=0.35)
    print("=== Batch Inference Results (data/new_orders.csv) ===")
    print(scored_df.to_string(index=False))
