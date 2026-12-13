"""
Week 2, Day 1 — Class 2 Mini Application: Food Delivery Orders Cleaner CLI
=======================================================================
Run: python week2/day1/03_data_cleaning/03_mini_orders_cleaner.py

REAL-WORLD PROBLEM STATEMENT:
- A food delivery ops team (like Foodpanda) receives daily order CSV exports across
  Karachi, Lahore, and Islamabad. Right now their finance dashboard reports inflated
  revenue because the raw CSV contains duplicate orders, inconsistent city codes
  ("khi", "KHI", " karachi "), broken prices ("N/A", -450, 999,999), and invalid ratings
  (9.0). Worse, a previous script used blind `df.dropna()` and accidentally deleted 84
  valid unrated orders!
- Business goal: Build an auditable cleaning script that produces a trustworthy dataset
  plus a before/after audit report (`quality_report.json`) without losing valid revenue.

WHAT THIS STARTER ALREADY DOES (AND WHAT YOU FINISH IN LAB 2):
- Starter: removes exact duplicates, parses mixed dates, drops non-numeric prices, and
  prints the exact remaining issues at the bottom.
- Lab 2 (`lab2_orders_cleaner.md`): normalize city codes, drop negative + IQR outlier
  prices, and fix invalid ratings (`9.0` -> `pd.NA`) while keeping all 84 unrated orders!
"""

from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "delivery_orders_raw.csv"


def profile_raw(df: pd.DataFrame) -> None:
    print("=== Raw Dataset Profile ===")
    print(f"Rows: {len(df)} | Columns: {len(df.columns)}")

    # Count rows that are exact copies of an earlier row
    duplicate_count = int(df.duplicated().sum())
    print(f"Exact duplicates: {duplicate_count}")

    # List every distinct raw city spelling (ignore blank cells, sort alphabetically)
    raw_cities = sorted(df["city"].dropna().unique().tolist())
    print(f"Unique raw city strings ({len(raw_cities)}): {raw_cities}")

    # Count missing cells per column, then keep only columns that actually have missing values (> 0)
    missing_per_col = df.isna().sum()
    cols_with_missing = missing_per_col[missing_per_col > 0]
    print("\nMissing values per column:\n" + cols_with_missing.to_string())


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

    # Step 3: Parse mixed date formats explicitly (YYYY-MM-DD and DD/MM/YYYY) & coerce invalid totals ("N/A") into NaN
    iso_dates = pd.to_datetime(clean["order_date"], format="%Y-%m-%d", errors="coerce")
    dmy_dates = pd.to_datetime(clean["order_date"], format="%d/%m/%Y", errors="coerce")
    clean["order_date"] = iso_dates.fillna(dmy_dates)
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
    unmapped_cities = sorted(cleaned["city"].unique().tolist())
    negative_totals = int((cleaned["order_total_pkr"] <= 0).sum())
    extreme_totals = int((cleaned["order_total_pkr"] > 20000).sum())

    # Check ratings step by step: has a rating AND (below 1 star OR above 5 stars)
    ratings = cleaned["delivery_rating"]
    has_rating = ratings.notna()
    too_low = ratings < 1.0
    too_high = ratings > 5.0
    invalid_ratings = has_rating & (too_low | too_high)
    unrated_orders = int(ratings.isna().sum())

    print("  1. Unmapped cities still present:", unmapped_cities)
    print("  2. Negative totals remaining:", negative_totals)
    print("  3. Extreme totals (> 20,000 PKR) remaining:", extreme_totals)
    print("  4. Invalid ratings (> 5.0 or < 1.0) remaining:", int(invalid_ratings.sum()))
    print("  5. Unrated orders (KEEP these!):", unrated_orders)


main()
