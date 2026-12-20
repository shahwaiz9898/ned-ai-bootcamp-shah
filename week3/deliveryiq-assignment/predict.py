"""
DeliveryIQ - File 3 of 4: predict.py
====================================
Run (after train.py):
  python predict.py

Loads `artifacts/deliveryiq_v1.joblib` in a fresh process, validates each order with
Pydantic BEFORE calling `.predict_proba()`, and scores `data/new_orders.csv`.

TODO 3 (done): rejected rows are logged with their row number and reason,
and also saved to `outputs/rejected_orders.csv` for the operations team.
"""

import logging
from pathlib import Path

import joblib
import pandas as pd
from pydantic import BaseModel, Field, ValidationError

from pipeline import MODEL_FEATURES, SAFE_FEATURES, add_domain_features

ROOT = Path(__file__).resolve().parent
ARTIFACT_PATH = ROOT / "artifacts" / "deliveryiq_v1.joblib"
NEW_ORDERS_PATH = ROOT / "data" / "new_orders.csv"
REJECTED_PATH = ROOT / "outputs" / "rejected_orders.csv"
DEFAULT_CUTOFF = 0.35

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("deliveryiq")


class OrderInput(BaseModel):
    """Schema enforced before any order reaches the ML pipeline."""
    distance_km: float = Field(..., gt=0, le=50)
    item_count: int = Field(..., ge=1, le=50)
    estimated_prep_mins: float = Field(..., ge=1, le=120)
    is_rainy: int = Field(..., ge=0, le=1)
    is_peak_hour: int = Field(..., ge=0, le=1)


def load_model():
    """Load the saved pipeline (only load .joblib files you created yourself)."""
    if not ARTIFACT_PATH.exists():
        raise FileNotFoundError("Model not found. Run `python train.py` first.")
    return joblib.load(ARTIFACT_PATH)


def score_order(raw_order: dict, threshold: float = DEFAULT_CUTOFF, model=None) -> dict:
    """Validate one checkout order with Pydantic and return late probability + warning flag."""
    valid = OrderInput(**raw_order)
    pipe = model if model is not None else load_model()
    row_df = add_domain_features(pd.DataFrame([valid.model_dump()]))
    prob_late = float(pipe.predict_proba(row_df[MODEL_FEATURES])[0, 1])
    return {
        "prob_late": round(prob_late, 3),
        "warn_late": prob_late >= threshold,
    }


def explain_error(err: ValidationError) -> str:
    """Turn a Pydantic error into a short readable reason, e.g. 'distance_km: must be > 0'."""
    reasons = []
    for e in err.errors():
        field = ".".join(str(part) for part in e["loc"]) or "row"
        reasons.append(f"{field}: {e['msg']}")
    return "; ".join(reasons)


def score_dataframe(df: pd.DataFrame, threshold: float = DEFAULT_CUTOFF, model=None) -> pd.DataFrame:
    """Score every row of a table. Bad rows are rejected and logged instead of crashing."""
    pipe = model if model is not None else load_model()
    results = []
    for row_number, (_, row) in enumerate(df.iterrows(), start=1):
        order = {col: row.get(col) for col in SAFE_FEATURES}
        # Treat empty cells as missing so Pydantic reports them clearly.
        # .item() turns numpy numbers into plain Python numbers (cleaner logs).
        order = {k: (None if pd.isna(v) else getattr(v, "item", lambda: v)()) for k, v in order.items()}
        try:
            scored = score_order(order, threshold=threshold, model=pipe)
            results.append({**order, **scored, "status": "OK"})
        except ValidationError as err:
            # TODO 3: log the rejected row cleanly for ops monitoring.
            reason = explain_error(err)
            logger.warning("Rejected row %d: %s | data=%s", row_number, reason, order)
            results.append({**order, "prob_late": None, "warn_late": False, "status": f"REJECTED: {reason}"})
    return pd.DataFrame(results)


def save_rejected(scored_df: pd.DataFrame) -> int:
    """Save rejected rows to outputs/rejected_orders.csv. Returns how many were rejected."""
    rejected = scored_df[scored_df["status"].str.startswith("REJECTED")]
    if len(rejected):
        REJECTED_PATH.parent.mkdir(parents=True, exist_ok=True)
        rejected.to_csv(REJECTED_PATH, index=False)
    return len(rejected)


def score_csv(csv_path: Path, threshold: float = DEFAULT_CUTOFF) -> pd.DataFrame:
    """Batch-score a CSV file."""
    return score_dataframe(pd.read_csv(csv_path), threshold=threshold)


if __name__ == "__main__":
    scored_df = score_csv(NEW_ORDERS_PATH, threshold=DEFAULT_CUTOFF)
    print("=== Batch Inference Results (data/new_orders.csv) ===")
    print(scored_df.to_string(index=False))
    n_rejected = save_rejected(scored_df)
    ok = len(scored_df) - n_rejected
    print(f"\n{ok} scored, {n_rejected} rejected", end="")
    print(f" (saved to {REJECTED_PATH})" if n_rejected else "")
