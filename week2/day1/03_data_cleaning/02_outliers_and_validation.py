"""
Week 2, Day 1 — Class 2: Outlier Detection (IQR) & Schema Validation
=====================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/03_data_cleaning/02_outliers_and_validation.py
"""

import pandas as pd


def demo_1_domain_rules_and_iqr() -> None:
    print("=== Demo 1: Domain Rules First, Then IQR Outlier Detection ===")
    prices = pd.Series([650, 850, 1100, 1200, 1450, 1600, 1800, 2200, 2750, -450, 999999])

    # Step 1: Domain rule (business logic check — a food order price can never be negative or 0).
    valid = prices[prices > 0]
    print(f"Dropped {len(prices) - len(valid)} impossible negative price(s).")

    # Step 2: IQR ("Interquartile Range") catches extreme values automatically:
    #   Q1 (0.25 quantile) = 25% of prices are below this value
    #   Q3 (0.75 quantile) = 75% of prices are below this value
    #   IQR = Q3 - Q1      = the spread of the "middle 50%" of typical orders
    #   Standard outlier cutoff = Q3 + 1.5 * IQR (anything above this is flagged as extreme)
    q1 = valid.quantile(0.25)
    q3 = valid.quantile(0.75)
    iqr = q3 - q1
    upper = q3 + 1.5 * iqr

    outliers = valid[valid > upper]
    clean = valid[valid <= upper]
    print(f"Q1={q1:,.0f} | Q3={q3:,.0f} | IQR={iqr:,.0f} | Upper Cap={upper:,.0f}")
    print("Flagged outliers:", outliers.tolist())
    print(f"Mean BEFORE cleaning: PKR {prices.mean():,.0f} (corrupted by 999,999!)")
    print(f"Mean AFTER cleaning:  PKR {clean.mean():,.0f} (realistic)")


def demo_2_allowed_values_validation() -> None:
    print("=== Demo 2: Allowed Values & Numeric Range Validation ===")
    df = pd.DataFrame({
        "status": ["delivered", "cancelled", "unknown_status", "delivered"],
        "rating": [4.5, None, 3.0, 9.0],
    })
    allowed_statuses = {"delivered", "cancelled"}
    # isin(allowed_statuses) returns True for valid values; `~` (NOT) flips True <-> False
    # so `bad_status` is True ONLY for unexpected values like "unknown_status".
    bad_status = ~df["status"].isin(allowed_statuses)
    # notna() ensures missing/blank ratings (None/NaN) are NOT flagged as invalid;
    # `|` means OR, `&` means AND in Pandas boolean masks.
    bad_rating = df["rating"].notna() & ((df["rating"] < 1.0) | (df["rating"] > 5.0))

    print("Invalid status rows:", int(bad_status.sum()))
    print("Invalid rating rows (> 5 or < 1):", int(bad_rating.sum()))


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    demo_1_domain_rules_and_iqr()
    # demo_2_allowed_values_validation()


main()
