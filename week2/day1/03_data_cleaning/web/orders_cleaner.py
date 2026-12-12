"""Pure Pandas data cleaning service for the Food Delivery Orders Cleaner app."""

import pandas as pd

# Every spelling (after strip + lower) -> one clean city name
CITY_MAP = {
    "karachi": "Karachi", "khi": "Karachi",
    "lahore": "Lahore", "lhr": "Lahore",
    "islamabad": "Islamabad", "isb": "Islamabad",
}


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

    # Step 4 (Lab 2 Task 1): Normalize cities -> only Karachi, Lahore, Islamabad
    #   " karachi " -> strip -> "karachi" -> lower -> map -> "Karachi"
    #   "KHI"       ->          "KHI"     -> "khi"  -> map -> "Karachi"
    before_city = clean["city"].copy()
    clean["city"] = clean["city"].str.strip().str.lower().map(CITY_MAP)
    # Safety net: an unknown city (not in CITY_MAP) keeps its stripped original instead of becoming blank
    clean["city"] = clean["city"].fillna(before_city.str.strip())
    report["city_values_normalized"] = int((before_city != clean["city"]).sum())

    # Step 5 (Lab 2 Task 2a): Domain rule -> an order total must be positive
    neg_mask = clean["order_total_pkr"] <= 0
    report["negative_totals_dropped"] = int(neg_mask.sum())
    clean = clean[~neg_mask]

    # Step 6 (Lab 2 Task 2b): IQR outliers -> drop totals above Q3 + 1.5 * IQR
    #   Q1 = 25% of orders cost less than this, Q3 = 75% cost less than this
    #   IQR = Q3 - Q1 = spread of the "normal" middle 50% of orders
    q1 = clean["order_total_pkr"].quantile(0.25)
    q3 = clean["order_total_pkr"].quantile(0.75)
    upper = q3 + 1.5 * (q3 - q1)
    out_mask = clean["order_total_pkr"] > upper
    report["outlier_upper_bound_pkr"] = round(float(upper), 2)
    report["outlier_totals_dropped"] = int(out_mask.sum())
    clean = clean[~out_mask].copy()

    # Step 7 (Lab 2 Task 3): Invalid ratings (outside 1.0-5.0, like 9.0) -> blank (pd.NA).
    #   We KEEP the order (it is still real revenue); we only remove the impossible rating.
    #   NOTE: NO blind clean.dropna() here — that would delete every unrated order!
    bad_rating = clean["delivery_rating"].notna() & (
        (clean["delivery_rating"] < 1.0) | (clean["delivery_rating"] > 5.0)
    )
    report["invalid_ratings_nulled"] = int(bad_rating.sum())
    clean.loc[bad_rating, "delivery_rating"] = pd.NA

    report["clean_rows"] = len(clean)
    report["unrated_orders_preserved"] = int(clean["delivery_rating"].isna().sum())

    # Step 8 (Lab 2 Task 4): Audit check -> every dropped row must be explained in the report
    total_dropped = (
        report["duplicates_removed"]
        + report["non_numeric_totals_dropped"]
        + report["negative_totals_dropped"]
        + report["outlier_totals_dropped"]
    )
    report["audit_balanced"] = report["raw_rows"] - total_dropped == report["clean_rows"]

    return clean, report
