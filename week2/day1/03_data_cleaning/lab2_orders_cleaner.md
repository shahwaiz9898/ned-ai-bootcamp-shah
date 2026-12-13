# Lab 2: Finish the Food Delivery Orders Cleaner (Class 2)

## Problem Statement
> A food delivery operations team receives daily order CSV files across Karachi, Lahore, and Islamabad. Their finance dashboard is reporting inflated revenue because the raw file has duplicate orders, inconsistent city codes (`"khi"`, `"KHI"`, `" karachi "`), broken prices (`"N/A"`, `-450`, `999,999`), and invalid ratings (`9.0`). Worse, a previous script used blind `df.dropna()` and accidentally deleted 84 valid unrated orders. Build a clean, auditable pipeline that outputs a trustworthy CSV and `quality_report.json` without losing valid revenue.

**Goal:** Turn a deliberately messy CSV into a clean, validated dataset with a documented `quality_report.json` and zero silent data loss.
**Time Box:** 25 minutes.
**Starting Point:** Run `03_data_cleaning/03_mini_orders_cleaner.py` and read the 4 remaining issues printed at the bottom.

---

## Step-by-Step Tasks

1. Copy `week2/day1/03_data_cleaning/03_mini_orders_cleaner.py` to `my_labs/lab2_orders_cleaner.py`.
2. **Fix messy city names:** Normalize `city` using `.str.strip().str.lower()` + a dictionary mapping `"khi" -> "Karachi"`, `"lhr" -> "Lahore"`, `"isb" -> "Islamabad"` (alongside the full city names). Verify only 3 unique cities remain.
3. **Validate prices (domain + IQR):**
   - Drop rows where `order_total_pkr <= 0` and record `negative_totals_dropped` in `report`.
   - Compute `Q1`, `Q3`, `IQR`, and `upper_bound = Q3 + 1.5 * IQR`. Drop rows above `upper_bound` and record `outlier_totals_dropped`.
4. **Fix invalid ratings WITHOUT silent data loss:**
   - Do **NOT** call `clean.dropna()` (that would delete ~35% of valid orders that simply have no customer rating!).
   - Instead, for rows where `delivery_rating` is outside `[1.0, 5.0]` (like `9.0`), set `delivery_rating = pd.NA` and record `invalid_ratings_nulled` in `report`.
5. **Save clean outputs:** Write `my_labs/delivery_orders_cleaned.csv` and `my_labs/quality_report.json` (preserving `data/delivery_orders_raw.csv` untouched).

---

## Check Your Work
- Are there exactly 3 unique cities (`Islamabad`, `Karachi`, `Lahore`)?
- Are all remaining `order_total_pkr` values realistic (between PKR 500 and PKR 5,000)?
- Did you preserve the unrated orders (`delivery_rating` is `NaN`) instead of silently dropping them?
- Can you explain **why** you chose to keep unrated orders in one sentence?

<details>
<summary>Instructor Reference Solution (Key Cleaning Steps)</summary>

```python
import json

CITY_MAP = {
    "karachi": "Karachi", "khi": "Karachi",
    "lahore": "Lahore", "lhr": "Lahore",
    "islamabad": "Islamabad", "isb": "Islamabad",
}

clean["city"] = clean["city"].str.strip().str.lower().map(CITY_MAP)

# Domain rule: positive prices
neg_mask = clean["order_total_pkr"] <= 0
report["negative_totals_dropped"] = int(neg_mask.sum())
clean = clean[~neg_mask]

# IQR outlier cap
q1 = clean["order_total_pkr"].quantile(0.25)
q3 = clean["order_total_pkr"].quantile(0.75)
upper = q3 + 1.5 * (q3 - q1)
out_mask = clean["order_total_pkr"] > upper
report["outlier_totals_dropped"] = int(out_mask.sum())
clean = clean[~out_mask]

# Invalid ratings -> set to NA (do NOT drop the order!)
bad_rating = clean["delivery_rating"].notna() & (
    (clean["delivery_rating"] < 1.0) | (clean["delivery_rating"] > 5.0)
)
report["invalid_ratings_nulled"] = int(bad_rating.sum())
clean.loc[bad_rating, "delivery_rating"] = pd.NA

report["clean_rows"] = len(clean)
report["unrated_orders_preserved"] = int(clean["delivery_rating"].isna().sum())
```

</details>
