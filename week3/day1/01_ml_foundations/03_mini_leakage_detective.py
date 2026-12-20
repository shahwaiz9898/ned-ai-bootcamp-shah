"""
Week 3, Day 1, Class 1 Mini Application: QuickBite Leakage Detective CLI
========================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run interactively:
  python week3/day1/01_ml_foundations/03_mini_leakage_detective.py

Run quick non-interactive demo:
  python week3/day1/01_ml_foundations/03_mini_leakage_detective.py --demo

REAL-WORLD PROBLEM STATEMENT:
- QuickBite wants to predict delivery time (minutes) immediately at checkout so customers
  see a realistic wait estimate before paying.
- A junior analyst added every column in the CSV and celebrated a low error, without
  realizing `actual_prep_mins` and `is_late` are only known AFTER the order completes!

HOW WE SOLVE IT & WHAT TO EXPECT:
1. Load `delivery_late.csv` (300 orders) and check duplicates + missing values.
2. Split once into 180 train / 60 validation / 60 sealed test rows (`random_state=42`).
3. Audit 3 models on identical validation rows:
   - Median baseline (`DummyRegressor`)
   - Honest 5-feature `LinearRegression` (checkout clues only)
   - Leaky `LinearRegression` (peeks at `actual_prep_mins`)
4. Inspect the single largest validation miss to understand why even an honest model errs.
"""

import sys
from pathlib import Path
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

DATA_PATH = Path(__file__).parent / "data" / "delivery_late.csv"
SAFE_FEATURES = [
    "distance_km",
    "item_count",
    "estimated_prep_mins",
    "is_rainy",
    "is_peak_hour",
]
LEAKY_FEATURES = SAFE_FEATURES + ["actual_prep_mins"]
TARGET_COL = "delivery_mins"


def split_orders(orders: pd.DataFrame):
    """Split orders once into 60% train, 20% validation, and 20% sealed test."""
    pool_df, test_df = train_test_split(orders, test_size=0.20, random_state=42)
    train_df, val_df = train_test_split(pool_df, test_size=0.25, random_state=42)
    return train_df, val_df, test_df


def run_audit(train_df: pd.DataFrame, val_df: pd.DataFrame):
    """Fit baseline, honest linear model, and leaky linear model on the exact same split."""
    baseline = DummyRegressor(strategy="median")
    baseline.fit(train_df[SAFE_FEATURES], train_df[TARGET_COL])
    baseline_mae = mean_absolute_error(val_df[TARGET_COL], baseline.predict(val_df[SAFE_FEATURES]))

    honest_model = LinearRegression()
    honest_model.fit(train_df[SAFE_FEATURES], train_df[TARGET_COL])
    honest_preds = honest_model.predict(val_df[SAFE_FEATURES])
    honest_mae = mean_absolute_error(val_df[TARGET_COL], honest_preds)

    leaky_model = LinearRegression()
    leaky_model.fit(train_df[LEAKY_FEATURES], train_df[TARGET_COL])
    leaky_mae = mean_absolute_error(val_df[TARGET_COL], leaky_model.predict(val_df[LEAKY_FEATURES]))

    results = pd.DataFrame([
        {"Model": "Median baseline (DummyRegressor)", "Validation MAE (min)": round(baseline_mae, 2), "Safe at checkout?": "Yes (benchmark)"},
        {"Model": "Honest LinearRegression (5 clues)", "Validation MAE (min)": round(honest_mae, 2), "Safe at checkout?": "Yes (deployable)"},
        {"Model": "Leaky LinearRegression (+actual_prep)", "Validation MAE (min)": round(leaky_mae, 2), "Safe at checkout?": "NO (future leak!)"},
    ])
    val_with_errors = val_df.copy()
    val_with_errors["predicted_mins"] = honest_preds.round(1)
    val_with_errors["abs_error_mins"] = (val_with_errors[TARGET_COL] - honest_preds).abs().round(1)
    return results, honest_model, val_with_errors


def print_worst_miss(val_with_errors: pd.DataFrame) -> None:
    """Print the single validation order where the honest model missed by the most minutes."""
    worst_idx = val_with_errors["abs_error_mins"].idxmax()
    worst_row = val_with_errors.loc[worst_idx]
    print("\n=== Single Largest Validation Miss (Honest Model) ===")
    print(f"  Order ID:       {int(worst_row['order_id'])}")
    print(f"  Checkout clues: {worst_row['distance_km']} km | {int(worst_row['item_count'])} items | "
          f"est_prep={int(worst_row['estimated_prep_mins'])} min | "
          f"rain={int(worst_row['is_rainy'])} | peak={int(worst_row['is_peak_hour'])}")
    print(f"  Predicted wait: {worst_row['predicted_mins']:.1f} min")
    print(f"  Actual wait:    {int(worst_row['delivery_mins'])} min (missed by {worst_row['abs_error_mins']:.1f} min)")
    print(f"  Hidden reason:  actual_prep_mins was {int(worst_row['actual_prep_mins'])} min "
          f"(vs {int(worst_row['estimated_prep_mins'])} min estimated at checkout)")


def ask_yes_no(prompt: str) -> int:
    """Accept yes/y/1 or no/n/0 and return 1 or 0 without crashing on text input."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("1", "y", "yes"):
            return 1
        if answer in ("0", "n", "no"):
            return 0
        print("  Please enter yes/no (or 1/0).")


def prompt_checkout_estimate(model: LinearRegression) -> None:
    """Ask the user for 5 checkout clues and predict the wait time using the honest model."""
    print("\n=== Estimate Wait Time for a New Checkout Order ===")
    distance_km = float(input("  Delivery distance in km (e.g. 4.5): ").strip())
    item_count = int(input("  Number of items (e.g. 2): ").strip())
    estimated_prep_mins = float(input("  Estimated kitchen prep mins (e.g. 10): ").strip())
    is_rainy = ask_yes_no("  Is it raining? (yes/no or 1/0): ")
    is_peak_hour = ask_yes_no("  Is it peak dinner/lunch hour? (yes/no or 1/0): ")

    # Wrap inputs in a 1-row DataFrame so column names match what LinearRegression saw in .fit().
    new_order = pd.DataFrame([{
        "distance_km": distance_km,
        "item_count": item_count,
        "estimated_prep_mins": estimated_prep_mins,
        "is_rainy": is_rainy,
        "is_peak_hour": is_peak_hour,
    }])
    estimate = model.predict(new_order)[0]
    print(f"\nEstimated wait at checkout: {estimate:.1f} minutes")


def run_demo() -> None:
    """Run the non-interactive Leakage Detective audit and print one sample estimate."""
    orders = pd.read_csv(DATA_PATH)
    train_df, val_df, test_df = split_orders(orders)
    results, honest_model, val_with_errors = run_audit(train_df, val_df)

    print("=== QuickBite Leakage Detective Report ===")
    print(f"Loaded {len(orders)} orders -> Split: {len(train_df)} train / {len(val_df)} val / {len(test_df)} sealed test\n")
    print(results.to_string(index=False))
    print_worst_miss(val_with_errors)

    sample_order = pd.DataFrame([{
        "distance_km": 4.5,
        "item_count": 2,
        "estimated_prep_mins": 10,
        "is_rainy": 1,
        "is_peak_hour": 1,
    }])
    sample_pred = honest_model.predict(sample_order)[0]
    print(f"\nSample checkout prediction (4.5 km, 2 items, 10 min est prep, rainy, peak): {sample_pred:.1f} min")


def main() -> None:
    if "--demo" in sys.argv:
        run_demo()
        return

    orders = pd.read_csv(DATA_PATH)
    train_df, val_df, test_df = split_orders(orders)
    results, honest_model, val_with_errors = run_audit(train_df, val_df)

    while True:
        print("\n--- QuickBite Leakage Detective ---")
        print("1. Show Leakage Audit Table (Baseline vs Honest vs Leaky)")
        print("2. Inspect Worst Validation Miss")
        print("3. Predict Wait Time for a New Checkout Order")
        print("4. Exit")
        choice = input("Choose an option (1-4): ").strip()
        if choice == "1":
            print(f"\nSplit: {len(train_df)} train / {len(val_df)} val / {len(test_df)} sealed test\n")
            print(results.to_string(index=False))
        elif choice == "2":
            print_worst_miss(val_with_errors)
        elif choice == "3":
            prompt_checkout_estimate(honest_model)
        elif choice == "4":
            print("Goodbye! Remember to keep test rows sealed until all choices are locked.")
            break
        else:
            print("Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
