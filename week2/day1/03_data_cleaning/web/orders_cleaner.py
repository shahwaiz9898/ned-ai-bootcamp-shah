"""Pure Pandas data cleaning service for the Food Delivery Orders Cleaner app."""

import pandas as pd


def starter_clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Starter cleaning pipeline (leaves Lab 2 validation tasks for students to complete)."""
    report = {"raw_rows": len(df)}
    clean = df.copy()

    # Step 1: Remove exact duplicates
    before = len(clean)
    clean = clean.drop_duplicates()
    report["duplicates_removed"] = before - len(clean)

    # Step 2: Strip whitespace on category & title-case it
    clean["category"] = clean["category"].str.strip().str.title()

    # Step 3: Parse mixed dates & numeric totals
    clean["order_date"] = pd.to_datetime(clean["order_date"], format="mixed", dayfirst=True)
    clean["order_total_pkr"] = pd.to_numeric(clean["order_total_pkr"], errors="coerce")
    bad_numeric = int(clean["order_total_pkr"].isna().sum())
    clean = clean.dropna(subset=["order_total_pkr"])
    report["non_numeric_totals_dropped"] = bad_numeric

    # Step 4: Basic strip on city (NOTE: does NOT map KHI/LHR/ISB yet — Lab 2 Task 1!)
    clean["city"] = clean["city"].str.strip()

    report["clean_rows"] = len(clean)
    return clean, report
