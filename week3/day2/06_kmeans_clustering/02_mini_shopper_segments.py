"""
Week 3, Day 2, Chapter 6 Mini Application: Shopper Segmenter (K-Means CLI)
==========================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run quick non-interactive demo:
  python week3/day2/06_kmeans_clustering/02_mini_shopper_segments.py --demo

Run interactively (pick k and test any new shopper):
  python week3/day2/06_kmeans_clustering/02_mini_shopper_segments.py

WHAT WE ARE TRYING TO DO HERE:
- Load `data/shoppers.csv` (15 shoppers with NO answer column `y` -> unsupervised learning).
- Chain StandardScaler + KMeans in a Pipeline so big PKR numbers do not drown out order counts.
- Summarize each discovered group in original units (PKR & 90-day orders) with cautious caveats.
- Assign a brand-new shopper to their closest group using `pipe.predict()`.
"""

import sys
from pathlib import Path
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

DATA_PATH = Path(__file__).parent / "data" / "shoppers.csv"
FEATURES = ["monthly_spend_pkr", "orders_90d"]
RANDOM_STATE = 42


def fit_shopper_clusters(n_clusters: int = 3):
    """Load shoppers.csv, scale + cluster into k groups, and return the Pipeline + summary."""
    df = pd.read_csv(DATA_PATH)
    # n_init="auto" lets scikit-learn pick its default number of random starting retries:
    pipe = Pipeline([
        ("scale", StandardScaler()),
        ("kmeans", KMeans(n_clusters=n_clusters, random_state=RANDOM_STATE, n_init="auto")),
    ])
    df["group"] = pipe.fit_predict(df[FEATURES])

    summary = df.groupby("group")[FEATURES].mean().round(0)
    summary["shopper_count"] = df.groupby("group").size()
    summary["shoppers"] = df.groupby("group")["shopper"].apply(lambda s: ", ".join(s))
    return df, pipe, summary


def run_demo() -> None:
    """Run the k=3 segmentation walkthrough and assign one brand-new shopper."""
    df, pipe, summary = fit_shopper_clusters(n_clusters=3)

    print("=== Shopper Segmenter (K-Means Unsupervised Walkthrough) ===")
    print(f"1) Loaded {len(df)} shoppers from data/shoppers.csv (NO target column y)")
    print("2) Discovered k=3 groups (averages shown in original PKR & order units):\n")
    print(summary.to_string())
    print("\nNote: Group IDs (0, 1, 2) are arbitrary labels, NOT rankings.")

    new_shopper = pd.DataFrame([{"monthly_spend_pkr": 13000, "orders_90d": 14}])
    assigned_group = int(pipe.predict(new_shopper)[0])
    print(f"\n3) New shopper (PKR 13,000/month, 14 orders) -> assigned to Group {assigned_group}")


def main() -> None:
    if "--demo" in sys.argv:
        run_demo()
        return

    run_demo()
    print("\n--- Try Your Own k and New Shopper ---")
    k = int(input("  How many groups (k, e.g. 2, 3, or 4)? ").strip())
    _, pipe, summary = fit_shopper_clusters(n_clusters=k)
    print(f"\nGroup averages for k={k}:")
    print(summary.to_string())

    spend = float(input("\n  New shopper monthly spend in PKR (e.g. 29000): ").strip())
    orders = float(input("  New shopper orders in last 90 days (e.g. 6): ").strip())
    row = pd.DataFrame([{"monthly_spend_pkr": spend, "orders_90d": orders}])
    assigned_group = int(pipe.predict(row)[0])
    print(f"\n  Assigned to Group {assigned_group} (check the table above to see that group's average habits).")


if __name__ == "__main__":
    main()
