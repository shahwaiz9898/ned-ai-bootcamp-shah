"""
Week 2, Day 1 — Class 2: Data Cleaning Basics with Pandas
==========================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/03_data_cleaning/01_cleaning_basics.py

QUICK VOCABULARY ("NA" = Not Available):
- NaN ("Not a Number"), pd.NA, and None are all treated by Pandas as missing/blank cells.
- isna()   -> "is Not Available?" (find missing cells)
- notna()  -> has a value (not missing)
- dropna() -> "drop Not Available" (delete rows with missing cells)
- fillna() -> "fill Not Available" (replace missing cells with a default)

Further reading: https://pandas.pydata.org/docs/user_guide/missing_data.html
"""

import pandas as pd


def make_raw_df() -> pd.DataFrame:
    return pd.DataFrame([
        {"order_id": "ORD-1", "city": " karachi ", "date": "2026-11-05", "total": "1450", "rating": 4.5},
        {"order_id": "ORD-1", "city": " karachi ", "date": "2026-11-05", "total": "1450", "rating": 4.5},  # dupe
        {"order_id": "ORD-2", "city": "KHI",       "date": "06/11/2026", "total": "2100", "rating": None}, # unrated
        {"order_id": "ORD-3", "city": "lhr",       "date": "2026-11-07", "total": "N/A",  "rating": 5.0},  # bad price
        {"order_id": "ORD-4", "city": "Islamabad ","date": "08/11/2026", "total": "1800", "rating": None},
    ])


def demo_1_profile_and_dedupe() -> None:
    print("=== Demo 1: Profile Raw Data & Remove Exact Duplicates ===")
    df = make_raw_df()
    print(df.to_string(index=False))
    # isna() = "is Not Available" -> True for missing/NaN cells; .sum() counts them per column.
    print("\nMissing counts (isna().sum()):\n", df.isna().sum().to_string())
    # duplicated() marks rows that are exact copies of an earlier row as True.
    print("Exact duplicates found:", int(df.duplicated().sum()))
    # drop_duplicates() keeps the first copy and removes every exact duplicate row.
    deduped = df.drop_duplicates()
    print(f"Rows after drop_duplicates(): {len(df)} -> {len(deduped)}")


def demo_2_strings_and_types() -> None:
    print("=== Demo 2: String Cleanup, Numeric Coercion & Mixed Dates ===")
    df = make_raw_df().drop_duplicates().copy()
    city_map = {
        "karachi": "Karachi", "khi": "Karachi",
        "lahore": "Lahore",   "lhr": "Lahore",
        "islamabad": "Islamabad", "isb": "Islamabad",
    }
    # .str lets you run Python string methods on every cell in a text column at once:
    #   .str.strip() removes leading/trailing spaces (" karachi " -> "karachi")
    #   .str.lower() normalizes casing ("KHI" -> "khi")
    #   .map(city_map) replaces each key with its standard city name ("khi" -> "Karachi")
    df["city"] = df["city"].str.strip().str.lower().map(city_map)

    # pd.to_numeric(..., errors="coerce"): converts numeric strings ("1450") into real numbers (1450.0).
    # "coerce" means: if a cell cannot be parsed (like "N/A"), turn it into NaN instead of crashing!
    df["total"] = pd.to_numeric(df["total"], errors="coerce")

    # pd.to_datetime(..., format="mixed", dayfirst=True):
    #   format="mixed" handles multiple date formats in the same column ("2026-11-05" and "06/11/2026").
    #   dayfirst=True reads "06/11/2026" as 6 Nov (DD/MM/YYYY) instead of June 11 (MM/DD/YYYY).
    df["date"] = pd.to_datetime(df["date"], format="mixed", dayfirst=True)
    print(df.to_string(index=False))


def demo_3_avoid_silent_data_loss() -> None:
    print("=== Demo 3: Avoid Silent Data Loss (Blind dropna vs Targeted) ===")
    df = make_raw_df().drop_duplicates().copy()
    df["total"] = pd.to_numeric(df["total"], errors="coerce")

    # DANGER: df.dropna() with no arguments deletes ANY row that has a missing value in ANY column.
    bad_drop = df.dropna()                     # Drops ORD-2 & ORD-4 just because rating is blank!
    # SAFE: subset=["total"] only drops rows missing a REQUIRED column (keeps unrated orders!).
    good_drop = df.dropna(subset=["total"])    # Only drops rows missing required total!
    print(f"Blind df.dropna():                keeps {len(bad_drop)}/{len(df)} rows (LOST valid revenue!)")
    print(f"Targeted dropna(subset=['total']): keeps {len(good_drop)}/{len(df)} rows (safe)")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    demo_1_profile_and_dedupe()
    # demo_2_strings_and_types()
    # demo_3_avoid_silent_data_loss()


main()
