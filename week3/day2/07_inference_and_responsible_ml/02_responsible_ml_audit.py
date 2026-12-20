"""
Week 3, Day 2, Chapter 7: Privacy (Drop PII) & Subgroup Fairness Audit
======================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run from repo root:
  python week3/day2/07_inference_and_responsible_ml/02_responsible_ml_audit.py

WHAT WE ARE LEARNING & WHY WE NEED IT:
- Getting a good overall score (like 67% Recall) is NOT enough to ship a model safely!
- Before deploying to real users, an AI engineer checks two critical Responsible-ML questions:
    1. PRIVACY (Drop PII): Did we accidentally keep Personally Identifiable Information
       (phone numbers, names, emails, CNIC) in our training table? Models should never train on
       private customer IDs, and dropping them protects user privacy.
    2. SUBGROUP FAIRNESS: Does the model work equally well for EVERY neighborhood / user group?
       A high overall average can hide the fact that one neighborhood (here South) is getting
       terrible service (33% Recall) while another (North) gets 100%!
"""

import pandas as pd
from sklearn.metrics import recall_score

# 12 past delivery orders with actual outcomes and model predictions across 2 city zones:
#   - 6 orders in North (3 late -> model caught all 3 = 100% Recall)
#   - 6 orders in South (3 late -> model caught only 1, missed 2 = 33% Recall!)
AUDIT_DATA = pd.DataFrame([
    {"customer_phone": "0300-111", "zone": "North", "actual_late": 0, "pred_late": 0},
    {"customer_phone": "0300-112", "zone": "North", "actual_late": 0, "pred_late": 0},
    {"customer_phone": "0300-113", "zone": "North", "actual_late": 1, "pred_late": 1},
    {"customer_phone": "0300-114", "zone": "North", "actual_late": 1, "pred_late": 1},
    {"customer_phone": "0300-115", "zone": "North", "actual_late": 0, "pred_late": 0},
    {"customer_phone": "0300-116", "zone": "North", "actual_late": 1, "pred_late": 1},
    {"customer_phone": "0300-201", "zone": "South", "actual_late": 0, "pred_late": 0},
    {"customer_phone": "0300-202", "zone": "South", "actual_late": 0, "pred_late": 0},
    {"customer_phone": "0300-203", "zone": "South", "actual_late": 1, "pred_late": 0},  # missed late order!
    {"customer_phone": "0300-204", "zone": "South", "actual_late": 1, "pred_late": 0},  # missed late order!
    {"customer_phone": "0300-205", "zone": "South", "actual_late": 1, "pred_late": 1},
    {"customer_phone": "0300-206", "zone": "South", "actual_late": 0, "pred_late": 0},
])


def main() -> None:
    print("=== Step 1: Privacy Check (Drop Personal Identifiers / PII) ===")

    # Always remove PII columns (phone, name, email, CNIC) BEFORE saving or training:
    safe_df = AUDIT_DATA.drop(columns=["customer_phone"])
    print("Dropped PII column 'customer_phone'.")
    print("Safe columns kept for analysis:", safe_df.columns.tolist())

    print("\n=== Step 2: Subgroup Fairness Audit (Check Every Zone Separately) ===")

    # Overall Recall = of all 6 real late orders across the city, we caught 4 (4 / 6 = 67%).
    overall_recall = recall_score(safe_df["actual_late"], safe_df["pred_late"])
    print(f"Overall Recall (all 12 orders combined): {overall_recall:.0%}")

    # Now split by zone using groupby("zone") so hidden unfairness shows up immediately:
    for zone, group in safe_df.groupby("zone"):
        zone_recall = recall_score(group["actual_late"], group["pred_late"])
        print(f"  Zone {zone:<6} -> Recall = {zone_recall:.0%} ({len(group)} orders)")

    print("\nTakeaway:")
    print("  Overall recall (67%) hid a huge gap between North (100%) and South (33%)!")
    print("  Always check subgroup metrics before deploying a model to real customers.")


if __name__ == "__main__":
    main()
