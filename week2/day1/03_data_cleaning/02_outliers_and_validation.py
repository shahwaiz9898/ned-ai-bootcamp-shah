"""
Week 2, Day 1 — Class 2: Outlier Detection (IQR) & Schema Validation
=====================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/03_data_cleaning/02_outliers_and_validation.py

WHAT IS AN OUTLIER?
- An outlier is a value that sits WAY outside the normal range of the rest of your data.
- Basic example: if 5 people's ages in a class are [20, 21, 22, 23, 250],
  `250` is an outlier -> it pulls the average age from 21.5 up to 67.2!
- IMPORTANT: Not every outlier is a typo or bad data!
  1. Error / typo (e.g., age 250, price -450 or 999,999) -> drop or fix, and log it.
  2. Real rare event (e.g., a 120-year-old person, a real PKR 50,000 catering order,
     or a viral video) -> still an outlier statistically, so inspect before deleting
     (keep it and report median alongside mean, or analyze separately).

WHAT IS IQR (INTERQUARTILE RANGE) & WHAT PROBLEM DOES IT SOLVE?
- Problem: How do you find extreme values automatically without guessing a random limit
  (and without using the mean, which gets corrupted by the very outliers you want to catch)?
- Solution (IQR): Sort all values into 4 equal quarters and measure ONLY the width of the
  normal middle 50%:
    Q1 (25% mark) = 25% of values are below this
    Q3 (75% mark) = 75% of values are below this
    IQR = Q3 - Q1 = width of the normal middle 50%
- Because Q1 and Q3 sit safely in the middle of the sorted list, extreme typos barely move them.
  Standard rule: anything below (Q1 - 1.5 * IQR) or above (Q3 + 1.5 * IQR) is flagged as an outlier.
"""

import pandas as pd


def demo_1_domain_rules_and_iqr() -> None:
    print("=== Demo 1: Catching Bad Prices (Business Rules + IQR) ===")
    # Imagine 11 food delivery orders (in PKR). Notice TWO bad values:
    #   -450   -> impossible (a food order cannot cost negative money)
    #   999,999 -> extreme typo/outlier (a normal meal is ~1,000-2,500 PKR)
    prices = pd.Series(
        [650, 850, 1100, 1200, 1450, 1600, 1800, 2200, 2750, -450, 999999],
        index=[f"ORD-{i}" for i in range(1, 12)],
        name="order_price_pkr",
    )
    print("\nRaw order prices (PKR):\n" + prices.to_string())

    # STEP 1: Business (domain) rule first
    # Before any statistics, remove values that are logically impossible in the real world.
    impossible = prices[prices <= 0]
    valid = prices[prices > 0]
    print(f"\nStep 1 (Business rule: price > 0) -> dropped {impossible.to_dict()}")

    # STEP 2: Catch extreme values automatically with IQR ("Interquartile Range")
    # Idea: sort the prices into 4 equal quarters and measure how wide the NORMAL "middle 50%" is.
    # Why not use average (mean)? Because one 999,999 typo blows up the average,
    # whereas the 25% and 75% marks sit safely in the middle of the sorted list.
    # WHAT IS quantile()?
    # A quantile is simply a PERCENTILE written as a decimal (0.0 to 1.0) on sorted numbers.
    # Simple example on [10, 20, 30, 40, 50]:
    #   quantile(0.25) -> 20 (25% mark = Q1)
    #   quantile(0.50) -> 30 (50% mark = median)
    #   quantile(0.75) -> 40 (75% mark = Q3)
    # Why 25% and 75% (not 100%)? Because 100% (max) IS the 999,999 outlier, whereas
    # 25% and 75% stay safely in the middle even if up to 25% of rows are extreme!
    q1 = valid.quantile(0.25)        # 25% mark: 1 in 4 orders cost less than this
    q3 = valid.quantile(0.75)        # 75% mark: 3 in 4 orders cost less than this
    iqr = q3 - q1                    # Width of the typical middle 50% of orders

    # WHY `q3 + 1.5 * iqr`?
    # - Q3 (2,100) is the top of typical orders, and IQR (975) is 1 normal spread width.
    # - Normal large orders (like a 2,750 family meal) should NOT be flagged, so we add a
    #   safety buffer of 1.5x that normal width (1.5 * 975 = 1,462) above Q3 -> 3,562.
    # - 1.5 is a standard statistics rule of thumb (John Tukey's rule, also used by box plots):
    #   loose enough for normal big orders, tight enough to catch extreme jumps like 999,999.
    buffer = 1.5 * iqr
    max_normal_price = q3 + buffer

    outliers = valid[valid > max_normal_price]
    clean = valid[valid <= max_normal_price]

    print("\nStep 2 (IQR outlier check on positive prices):")
    print(f"  25% mark (Q1):                  PKR {q1:,.0f}")
    print(f"  75% mark (Q3):                  PKR {q3:,.0f}")
    print(f"  Middle 50% width (IQR = Q3-Q1): PKR {iqr:,.0f}")
    print(f"  Safety buffer (1.5 * IQR):      PKR {buffer:,.0f}")
    print(f"  Upper limit (Q3 + buffer):      PKR {max_normal_price:,.0f}")
    print(f"  Flagged outliers (> {max_normal_price:,.0f}):     {outliers.to_dict()}")
    print(f"  Clean prices kept ({len(clean)} orders):  {clean.tolist()}")

    print("\nWhy it matters (Naive average WITH outlier vs AFTER IQR cleaning):")
    print(f"  Naive avg WITH -450 & 999,999:  PKR {prices.mean():,.0f}  <-- heavily skewed!")
    print(f"  Naive avg WITH 999,999 only:    PKR {valid.mean():,.0f}  <-- still wildly wrong!")
    print(f"  Median WITH 999,999:            PKR {valid.median():,.0f}  <-- barely moved!")
    print(f"  Clean avg AFTER IQR cleaning:   PKR {clean.mean():,.0f}  <-- realistic!")


def demo_2_allowed_values_validation() -> None:
    print("=== Demo 2: Allowed Values & Numeric Range Validation ===")
    df = pd.DataFrame({
        "order_id": ["ORD-1", "ORD-2", "ORD-3", "ORD-4"],
        "status": ["delivered", "cancelled", "unknown_status", "delivered"],
        "rating": [4.5, None, 3.0, 9.0],
    })
    print("\nOrders table:\n" + df.to_string(index=False))

    # Rule 1: Status must be one of our allowed values.
    # isin(...) checks if each status is allowed; `~` flips True/False to catch the BAD ones.
    allowed_statuses = {"delivered", "cancelled"}
    bad_status = ~df["status"].isin(allowed_statuses)

    # Rule 2: If a customer left a rating, it must be between 1 and 5 stars.
    # Split into simple named checks instead of one cramped line!
    # In Pandas, use `&` for AND and `|` for OR when combining columns of True/False.
    has_rating = df["rating"].notna()     # True if rating is NOT blank (skips None/NaN)
    too_low = df["rating"] < 1.0          # True if below 1 star
    too_high = df["rating"] > 5.0         # True if above 5 stars
    bad_rating = has_rating & (too_low | too_high)  # has a rating AND (too low OR too high)

    print(f"\nInvalid status rows ({int(bad_status.sum())} found):\n" + df[bad_status].to_string(index=False))
    print(f"\nInvalid rating rows ({int(bad_rating.sum())} found — blank None is safely kept):\n" + df[bad_rating].to_string(index=False))


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_domain_rules_and_iqr()
    demo_2_allowed_values_validation()


main()
