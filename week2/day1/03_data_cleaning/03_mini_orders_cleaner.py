"""
Week 2, Day 1 — Class 2 Mini Application: Food Delivery Orders Cleaner CLI
=======================================================================
Run: python week2/day1/03_data_cleaning/03_mini_orders_cleaner.py

What this starter script already does:
1. Loads data/delivery_orders_raw.csv (200 messy rows).
2. Removes exact duplicate rows.
3. Parses mixed date formats and coerces order_total_pkr to numeric.
4. Prints a before/after data-quality summary.

Notice the remaining issues printed at the bottom!
In Lab 2 (lab2_orders_cleaner.md), students fix:
- Messy city abbreviations ("khi", "lhr", "isb")
- Negative and extreme outlier prices (IQR + domain rule)
- Out-of-range ratings (e.g. 9.0) WITHOUT silently dropping unrated orders!
"""

from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "delivery_orders_raw.csv"


def profile_raw(df: pd.DataFrame) -> None:
    print("=== Raw Dataset Profile ===")
    print(f"Rows: {len(df)} | Columns: {len(df.columns)}")
    print("Exact duplicates:", int(df.duplicated().sum()))
    print("Unique raw city strings:", sorted(df["city"].dropna().unique().tolist()))
    print("Missing values:\n", df.isna().sum()[df.isna().sum() > 0].to_string())


def starter_clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    # Track exact before/after counts in a report dict so we never lose rows silently.
    report = {"raw_rows": len(df)}
    clean = df.copy()

    # Step 1: Remove exact duplicate rows
    before = len(clean)
    clean = clean.drop_duplicates()
    report["duplicates_removed"] = before - len(clean)

    # Step 2: Strip whitespace on category & title-case it ("  fast food " -> "Fast Food")
    clean["category"] = clean["category"].str.strip().str.title()

    # Step 3: Parse mixed date formats & coerce invalid totals ("N/A") into NaN
    clean["order_date"] = pd.to_datetime(clean["order_date"], format="mixed", dayfirst=True)
    clean["order_total_pkr"] = pd.to_numeric(clean["order_total_pkr"], errors="coerce")
    bad_numeric = int(clean["order_total_pkr"].isna().sum())
    # Targeted drop: only remove rows missing required order_total_pkr (keep unrated orders!)
    clean = clean.dropna(subset=["order_total_pkr"])
    report["non_numeric_totals_dropped"] = bad_numeric

    # Step 4: Basic strip on city (NOTE: does NOT map KHI/LHR/ISB yet — Lab 2 Task 1!)
    clean["city"] = clean["city"].str.strip()

    report["clean_rows"] = len(clean)
    return clean, report


def main() -> None:
    raw = pd.read_csv(DATA_PATH)
    profile_raw(raw)

    cleaned, report = starter_clean(raw)

    print("\n=== Starter Cleaning Report ===")
    for k, v in report.items():
        print(f"  {k}: {v}")

    print("\n=== Remaining Issues to Fix in Lab 2 ===")
    print("  1. Unmapped cities still present:", sorted(cleaned["city"].unique().tolist()))
    print("  2. Negative totals remaining:", int((cleaned["order_total_pkr"] <= 0).sum()))
    print("  3. Extreme totals (> 20,000 PKR) remaining:", int((cleaned["order_total_pkr"] > 20000).sum()))
    invalid_ratings = cleaned["delivery_rating"].notna() & (
        (cleaned["delivery_rating"] < 1.0) | (cleaned["delivery_rating"] > 5.0)
    )
    print("  4. Invalid ratings (> 5.0 or < 1.0) remaining:", int(invalid_ratings.sum()))
    print("  5. Unrated orders (KEEP these!):", int(cleaned["delivery_rating"].isna().sum()))


main()
