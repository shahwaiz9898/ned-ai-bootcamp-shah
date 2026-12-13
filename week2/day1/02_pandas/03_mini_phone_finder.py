"""
Week 2, Day 1 — Class 1 Mini Application: Interactive Smart Phone Finder CLI
========================================================================
Run interactively:
  python week2/day1/02_pandas/03_mini_phone_finder.py

Run quick non-interactive demo:
  python week2/day1/02_pandas/03_mini_phone_finder.py --demo

REAL-WORLD PROBLEM STATEMENT:
- A Pakistani phone retailer (like PriceOye) wants a "Similar Phones" widget on every
  product page: when a shopper views an expensive or out-of-stock phone (e.g., Samsung S24),
  the app should automatically recommend the closest alternatives by specs and price
  instead of showing random phones.

HOW WE SOLVE IT & WHAT TO EXPECT:
1. Load `phones_raw.csv` with Pandas.
2. Normalize numeric specs [price_pkr, ram_gb, storage_gb, battery_mah, camera_mp] to 0..1.
3. Rank the Top N closest phones with 3-line NumPy cosine similarity (shown as a 0-100% match).
   (This exact engine powers Sunday's NextWatch movie recommender!)
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "phones_raw.csv"
FEATURE_COLS = ["price_pkr", "ram_gb", "storage_gb", "battery_mah", "camera_mp"]


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """
    Return how similar two numeric vectors are on a 0.0 to 1.0 scale.

    - np.dot(a, b): multiplies matching numbers and sums them (overlap).
      Docs: https://numpy.org/doc/stable/reference/generated/numpy.dot.html
    - np.linalg.norm(a): vector length = sqrt(a0^2 + a1^2 + ...).
      Docs: https://numpy.org/doc/stable/reference/generated/numpy.linalg.norm.html
    - Dividing removes raw size differences so we compare spec proportions.
    """
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def normalize_matrix(matrix: np.ndarray) -> np.ndarray:
    """
    Min-max scaling: put every column onto the exact same 0.0 to 1.0 ruler (0% to 100%).
    WHY? Without scaling, price (~250,000 PKR) completely drowns out RAM (~8 GB) in cosine similarity.

    Simple example on 3 prices [50, 100, 150]:
      col_min = 50, col_max = 150, span = 150 - 50 = 100
      Formula: (value - col_min) / span
        50  -> (50  - 50) / 100 = 0.0 (cheapest -> 0%)
        100 -> (100 - 50) / 100 = 0.5 (middle   -> 50%)
        150 -> (150 - 50) / 100 = 1.0 (highest  -> 100%)
    """
    col_min = matrix.min(axis=0)  # smallest value down each column
    col_max = matrix.max(axis=0)  # largest value down each column
    raw_span = col_max - col_min  # width of each column's range (max - min)
    # Guard against 0/0 if every phone has the exact same value in a column (replace 0 span with 1.0)
    safe_span = np.where(raw_span == 0, 1.0, raw_span)
    return (matrix - col_min) / safe_span


def find_similar_phones(df: pd.DataFrame, target_model: str, top_n: int = 3) -> pd.DataFrame:
    """Find top_n phones most similar to target_model using cosine similarity."""
    # Case-insensitive lookup for the selected phone name
    matches = df[df["model"].str.lower() == target_model.lower()]
    if matches.empty:
        raise ValueError(f"Phone '{target_model}' not found.")

    target_idx = matches.index[0]
    # Convert the 5 numeric spec columns from Pandas DataFrame -> 2D NumPy array
    raw_matrix = df[FEATURE_COLS].to_numpy(dtype=np.float64)
    norm_matrix = normalize_matrix(raw_matrix)
    target_vec = norm_matrix[target_idx]  # The chosen phone's normalized feature vector

    # Score every other phone against the target phone
    scores = []
    for idx in range(len(df)):
        if idx == target_idx:
            scores.append(-1.0)  # exclude the selected phone itself from results
        else:
            scores.append(cosine_similarity(target_vec, norm_matrix[idx]))

    result = df.copy()
    result["match_pct"] = (np.array(scores) * 100).round(1)  # Convert 0..1 score to 0..100%
    return result[result["match_pct"] >= 0].sort_values(by="match_pct", ascending=False).head(top_n)


def list_phones(df: pd.DataFrame) -> None:
    print("\n=== Available Phones ===")
    for i, row in df.iterrows():
        print(
            f"  {i + 1:>2}. {row['model']:<25} | {row['brand'].strip():<8} | "
            f"PKR {row['price_pkr']:>7,} | {row['ram_gb']:>2}GB RAM | {row['camera_mp']:>3}MP"
        )


def prompt_similar_phones(df: pd.DataFrame) -> None:
    list_phones(df)
    choice = input("\nPick a phone by number (1-16) or exact name: ").strip()
    if not choice:
        return

    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(df):
            target_model = df.iloc[idx]["model"]
        else:
            print("Invalid phone number.")
            return
    else:
        target_model = choice

    raw_top = input("How many similar phones to show? [default 3]: ").strip()
    top_n = int(raw_top) if raw_top.isdigit() and int(raw_top) > 0 else 3

    try:
        similar = find_similar_phones(df, target_model, top_n=top_n)
    except ValueError as err:
        print(f"Error: {err}")
        return

    chosen = df[df["model"].str.lower() == target_model.lower()].iloc[0]
    print(f"\n=== Matches for: {chosen['model']} (PKR {chosen['price_pkr']:,}) ===")
    cols = ["model", "brand", "price_pkr", "ram_gb", "battery_mah", "camera_mp", "match_pct"]
    print(similar[cols].to_string(index=False))


def prompt_budget_filter(df: pd.DataFrame) -> None:
    raw_budget = input("Enter max budget in PKR (e.g. 150000): ").strip()
    if not raw_budget.isdigit():
        print("Please enter a valid number.")
        return

    budget = int(raw_budget)
    filtered = df[df["price_pkr"] <= budget].sort_values(by="price_pkr", ascending=True)
    if filtered.empty:
        print(f"No phones found under PKR {budget:,}.")
        return

    print(f"\n=== Phones Under PKR {budget:,} ({len(filtered)} found) ===")
    cols = ["model", "brand", "price_pkr", "ram_gb", "battery_mah", "camera_mp"]
    print(filtered[cols].to_string(index=False))


def run_demo(df: pd.DataFrame) -> None:
    target = "Samsung Galaxy S24"
    print(f"=== Demo Mode: Top 3 Phones Similar to {target} ===")
    similar = find_similar_phones(df, target, top_n=3)
    cols = ["model", "brand", "price_pkr", "ram_gb", "battery_mah", "camera_mp", "match_pct"]
    print(similar[cols].to_string(index=False))


def main() -> None:
    df = pd.read_csv(DATA_PATH)

    if "--demo" in sys.argv:
        run_demo(df)
        return

    while True:
        print("\n=== Smart Phone Finder (NumPy Cosine Similarity) ===")
        print("1. List all phones")
        print("2. Find similar phones (AI Matcher)")
        print("3. Filter phones by max budget (PKR)")
        print("4. Exit")

        option = input("Choose an option (1-4): ").strip()
        if option == "1":
            list_phones(df)
        elif option == "2":
            prompt_similar_phones(df)
        elif option == "3":
            prompt_budget_filter(df)
        elif option == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")


main()
