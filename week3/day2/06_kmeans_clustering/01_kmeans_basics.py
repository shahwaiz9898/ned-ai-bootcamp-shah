"""
Week 3, Day 2, Chapter 6: Unsupervised Learning & K-Means Clustering (15 Shoppers)
==================================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week3/day2/06_kmeans_clustering/01_kmeans_basics.py

WHAT PROBLEM WE ARE SOLVING & WHAT WE ARE TRYING TO ACHIEVE:
- On Day 1 (Supervised Learning), every row had a known answer column `y` (exam_score, passed, approved).
- Here (Unsupervised Learning), we have NO answer column `y` at all!
  We only have 15 online shoppers with 2 measurements:
    - monthly_spend_pkr : how much they spend per month in PKR (2,200 to 33,000)
    - orders_90d        : how many orders they placed in the last 90 days (1 to 16)
- Our goal: let **K-Means** automatically group similar shoppers into `k` buckets (segments)
  so a marketing team can understand customer habits.
- Demo 1: Scale the 2 columns (so big PKR numbers do not drown out small order counts),
          group shoppers into `k = 3` buckets, and read each group's average in original units.
- Demo 2: How do we choose `k`? Try `k = 2`, `k = 3`, and `k = 4` and compare the resulting
          groups in plain English to see which number of groups makes the clearest business sense.
"""

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# 15 online shoppers (notice: NO target/answer column `y`!):
#   - 5 light budget shoppers   (~2,200-3,500 PKR, 1-4 orders)
#   - 5 frequent regular buyers (~11,500-14,000 PKR, 12-16 orders)
#   - 5 high-ticket occasional  (~26,500-33,000 PKR, 4-7 orders)
SHOPPERS = pd.DataFrame([
    {"shopper": "S01", "monthly_spend_pkr": 2500,  "orders_90d": 2},
    {"shopper": "S02", "monthly_spend_pkr": 3000,  "orders_90d": 3},
    {"shopper": "S03", "monthly_spend_pkr": 2800,  "orders_90d": 2},
    {"shopper": "S04", "monthly_spend_pkr": 3500,  "orders_90d": 4},
    {"shopper": "S05", "monthly_spend_pkr": 2200,  "orders_90d": 1},
    {"shopper": "S06", "monthly_spend_pkr": 12000, "orders_90d": 14},
    {"shopper": "S07", "monthly_spend_pkr": 13500, "orders_90d": 16},
    {"shopper": "S08", "monthly_spend_pkr": 11500, "orders_90d": 12},
    {"shopper": "S09", "monthly_spend_pkr": 14000, "orders_90d": 15},
    {"shopper": "S10", "monthly_spend_pkr": 12800, "orders_90d": 13},
    {"shopper": "S11", "monthly_spend_pkr": 28000, "orders_90d": 6},
    {"shopper": "S12", "monthly_spend_pkr": 31000, "orders_90d": 5},
    {"shopper": "S13", "monthly_spend_pkr": 26500, "orders_90d": 7},
    {"shopper": "S14", "monthly_spend_pkr": 29500, "orders_90d": 6},
    {"shopper": "S15", "monthly_spend_pkr": 33000, "orders_90d": 4},
])

FEATURES = ["monthly_spend_pkr", "orders_90d"]
RANDOM_STATE = 42  # locks random starting centers so every run gives the same groups


def demo_1_group_shoppers_and_scale() -> None:
    """Scale features, run K-Means with k=3, and summarize each group in plain PKR & order units."""
    print("=== Demo 1: Group 15 Shoppers into k=3 Buckets (With Scaling) ===")

    # Why scale first?
    #   monthly_spend_pkr goes up to 33,000 while orders_90d only goes up to 16.
    #   K-Means groups shoppers by straight-line distance. Without StandardScaler,
    #   rupees completely drown out order counts!
    # Pipeline chains StandardScaler -> KMeans into one clean step.
    # KMeans arguments explained:
    #   - n_clusters=3 : how many groups (k) we want K-Means to find.
    #   - random_state : locks the random starting centers so every run gives the exact same groups.
    #   - n_init="auto": "number of initializations" (starting attempts). K-Means drops random starting
    #                    centers and retries automatically to avoid an unlucky starting drop; "auto"
    #                    tells scikit-learn to use its smart default.
    pipe = Pipeline([
        ("scale", StandardScaler()),
        ("kmeans", KMeans(n_clusters=3, random_state=RANDOM_STATE, n_init="auto")),
    ])

    # fit_predict(X): notice we pass ONLY X (there is NO y!).
    #   - Inside .fit(): StandardScaler learns mean/std, then KMeans finds 3 group centers.
    #   - Returns one group number (0, 1, or 2) for each of the 15 shoppers.
    grouped = SHOPPERS.copy()
    grouped["group"] = pipe.fit_predict(SHOPPERS[FEATURES])

    # Always summarize groups back in ORIGINAL units (PKR & orders) so humans can read them,
    # AND list the exact shopper IDs that landed in each bucket:
    summary = grouped.groupby("group")[FEATURES].mean().round(0)
    summary["shopper_count"] = grouped.groupby("group").size()
    summary["shoppers"] = grouped.groupby("group")["shopper"].apply(lambda s: ", ".join(s))
    print(summary.to_string())

    print("\nHow did K-Means decide which bucket each shopper goes into?")
    print("  1. K-Means finds 3 group centers (the average scaled spend & orders of each group).")
    print("  2. For each shopper, it measures the straight-line distance to all 3 centers.")
    print("  3. The shopper is placed in whichever group center is CLOSEST!")

    print("\nHow to read these 3 groups (cautious interpretation):")
    print("  - Group IDs (0, 1, 2) are arbitrary bucket labels, NOT rankings (Group 2 is not 'better' than Group 0).")
    print("  - Clusters describe patterns in these 2 columns; they do NOT prove why a shopper behaves that way.")


def demo_2_choosing_k_by_inspection() -> None:
    """Try k=2, 3, 4 and compare the resulting groups in plain English to pick a sensible k."""
    print("=== Demo 2: Choosing k (Compare k=2 vs k=3 vs k=4 in Plain English) ===")

    # Because there is no answer column `y`, we test a few values of k and inspect
    # whether each group represents a clear, useful customer segment:
    for k in [2, 3, 4]:
        # n_init="auto" lets scikit-learn pick its default number of random starting retries:
        pipe = Pipeline([
            ("scale", StandardScaler()),
            ("kmeans", KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init="auto")),
        ])
        grouped = SHOPPERS.copy()
        grouped["group"] = pipe.fit_predict(SHOPPERS[FEATURES])

        summary = grouped.groupby("group")[FEATURES].mean().round(0)
        summary["shopper_count"] = grouped.groupby("group").size()
        print(f"\n--- Trying k = {k} groups ---")
        print(summary.to_string())

    print("\nTakeaway:")
    print("  - k=2 merges two very different habits into one bucket.")
    print("  - k=3 cleanly separates Budget Light (~2.8k/2), Frequent Mid (~12.8k/14), and High-Ticket (~29.6k/6).")
    print("  - k=4 splits one tiny group unnecessarily. So k=3 makes the clearest business sense!")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_group_shoppers_and_scale()
    demo_2_choosing_k_by_inspection()


if __name__ == "__main__":
    main()
