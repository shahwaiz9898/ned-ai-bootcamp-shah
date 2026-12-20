"""
Week 3, Day 2, Chapter 7 Mini Application: Saved Pipeline & Fairness Audit (CLI)
================================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run quick non-interactive demo:
  python week3/day2/07_inference_and_responsible_ml/03_mini_responsible_audit.py --demo

Run interactively (test the input check live):
  python week3/day2/07_inference_and_responsible_ml/03_mini_responsible_audit.py

WHAT WE ARE LEARNING & WHY WE NEED IT:
- Combine all 4 Chapter 7 habits into ONE practical mini-app on `data/audit_orders.csv`:
    1. Privacy: drop personal identifiers (`customer_phone`) before training.
    2. Persistence: train once, save the full Pipeline to `artifacts/audit_pipeline.joblib`, and reload it.
    3. Fairness: check Recall separately for North vs South so a good overall average cannot hide bias.
    4. Input check: reject impossible values (like negative distance `-4 km`) before `.predict_proba()`.
"""

import sys
from pathlib import Path
import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

DATA_PATH = Path(__file__).parent / "data" / "audit_orders.csv"
ARTIFACT_PATH = Path(__file__).parent / "artifacts" / "audit_pipeline.joblib"
FEATURES = ["distance_km", "is_rainy"]


def is_valid_order(distance_km: float, is_rainy: int) -> bool:
    """Reject impossible distances or invalid rain flags before reaching the model."""
    return 0 < distance_km <= 50 and is_rainy in (0, 1)


def train_save_and_audit():
    """Drop PII, fit & save a joblib Pipeline, reload it, and compute North vs South Recall."""
    # Step 1: Load raw CSV and immediately drop PII (`customer_phone`) so it never enters training.
    raw_df = pd.read_csv(DATA_PATH)
    safe_df = raw_df.drop(columns=["customer_phone"], errors="ignore")

    # Step 2: Fit ONE Pipeline (scaler + model) on safe features and save to disk with joblib.
    pipe = Pipeline([
        ("scale", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000)),
    ])
    pipe.fit(safe_df[FEATURES], safe_df["actual_late"])

    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, ARTIFACT_PATH)

    # Step 3: Reload the saved file to simulate a separate production inference process.
    reloaded = joblib.load(ARTIFACT_PATH)

    # Step 4: Audit Recall separately per zone (North vs South) alongside the overall Recall.
    fairness_rows = [
        {"Zone": zone, "Orders": len(grp), "Recall": f"{recall_score(grp['actual_late'], grp['pred_late']):.0%}"}
        for zone, grp in safe_df.groupby("zone")
    ]
    overall = recall_score(safe_df["actual_late"], safe_df["pred_late"])
    return reloaded, overall, pd.DataFrame(fairness_rows)


def run_demo() -> None:
    """Run the lean privacy, joblib, fairness, and input-check walkthrough."""
    reloaded, overall, fairness_df = train_save_and_audit()
    print("=== Saved Pipeline & Fairness Audit ===")
    print(f"1) Dropped PII ('customer_phone') & saved/reloaded Pipeline -> {ARTIFACT_PATH}")
    print(f"2) Subgroup Fairness (Overall Recall = {overall:.0%}):")
    print(fairness_df.to_string(index=False))

    print("\n3) Input check before .predict_proba():")
    for dist, rainy in [(6.5, 1), (-4.0, 1)]:
        if not is_valid_order(dist, rainy):
            print(f"   REJECTED distance={dist}, is_rainy={rainy} (must be 0 < distance <= 50)")
            continue
        prob = float(reloaded.predict_proba(pd.DataFrame([{"distance_km": dist, "is_rainy": rainy}]))[0][1])
        print(f"   VALID    distance={dist}, is_rainy={rainy} -> P(late) = {prob:.1%}")


def main() -> None:
    if "--demo" in sys.argv:
        run_demo()
        return

    run_demo()
    reloaded, _, _ = train_save_and_audit()
    print("\n--- Test Input Check Live (try -5 for distance!) ---")
    dist = float(input("  Distance in km (must be 0 < km <= 50): ").strip())
    rainy = int(input("  Is it raining? (1 = yes, 0 = no): ").strip())
    if not is_valid_order(dist, rainy):
        print("\n  REJECTED before reaching the model: distance must be between 0 and 50 km, rainy must be 0 or 1.")
    else:
        prob = float(reloaded.predict_proba(pd.DataFrame([{"distance_km": dist, "is_rainy": rainy}]))[0][1])
        print(f"\n  VALID order -> Reloaded Pipeline predicts P(late) = {prob:.1%}")


if __name__ == "__main__":
    main()
