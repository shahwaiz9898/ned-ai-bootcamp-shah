"""
Week 2, Day 1 — Class 1: What Is Pandas? Series & DataFrame Basics
===================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/02_pandas/01_series_and_dataframe.py

WHAT IS PANDAS?
- NumPy handles fast uniform numbers, but real datasets have column names,
  text, dates, and mixed types (like an Excel sheet or SQL table).
- Pandas sits on top of NumPy and gives you two core objects:
  1. pd.Series    -> ONE labeled column (like a 1D NumPy array with row labels)
  2. pd.DataFrame -> A 2D labeled table made of multiple Series columns

Further reading: https://pandas.pydata.org/docs/user_guide/10min.html
"""

import pandas as pd


def demo_1_series() -> None:
    print("=== Demo 1: pd.Series (One Labeled Column) ===")
    # A Series is a 1D column with TWO kinds of labels a plain NumPy array does not have:
    #   1. Row labels (`index=`): defaults to 0, 1, 2, 3, OR custom labels like phone names!
    #   2. Column label (`name=`): shown at the bottom (`Name: price_pkr`), becomes the header in a DataFrame.
    # Think of it like ONE Excel column (or a dict) with built-in math methods (.mean(), .max()).
    prices = pd.Series(
        [49999, 54999, 134999, 249999],
        index=["Samsung A15", "Redmi Note 13", "Samsung A55", "Samsung S24"],
        name="price_pkr",
    )
    print("Series:\n", prices.to_string(index=True))
    # Because rows are labeled, you can look up a value by its label (just like a Python dict):
    print("\nLookup by label -> prices['Redmi Note 13']:", prices["Redmi Note 13"])
    print(f"dtype: {prices.dtype} | mean: PKR {prices.mean():,.0f} | max: PKR {prices.max():,}")


def demo_2_dataframe_from_dict() -> None:
    print("=== Demo 2: pd.DataFrame (Build a Table from a Python Dict) ===")
    # A DataFrame is a 2D table made of multiple Series columns (like an Excel sheet or SQL table).
    # Each dict key becomes a column name; each list becomes a column (all lists must have the same length).
    df = pd.DataFrame({
        "model": ["Samsung A15", "Redmi Note 13", "Samsung A55", "Samsung S24"],
        "brand": ["Samsung", "Xiaomi", "Samsung", "Samsung"],
        "price_pkr": [49999, 54999, 134999, 249999],
        "ram_gb": [6, 8, 8, 8],
    })
    # to_string(index=False) prints the table neatly without the left-side 0, 1, 2, 3 row numbers.
    print(df.to_string(index=False))
    # shape = (number_of_rows, number_of_columns); dtypes = data type of every column.
    print(f"\nshape (rows, cols): {df.shape}")
    print("columns:", df.columns.tolist())
    print("\ndtypes:\n", df.dtypes.to_string())


def demo_3_inspect_and_value_counts() -> None:
    print("=== Demo 3: Quick Inspection (head, describe, value_counts) ===")
    df = pd.DataFrame({
        "model": ["Samsung A15", "Redmi Note 13", "Samsung A55", "Samsung S24", "iPhone 15"],
        "brand": ["Samsung", "Xiaomi", "Samsung", "Samsung", "Apple"],
        "price_pkr": [49999, 54999, 134999, 249999, 299999],
        "ram_gb": [6, 8, 8, 8, 6],
    })
    # head(n): preview the first n rows (default 5) so you don't flood your terminal.
    #print("Top 3 rows (head(3)):\n", df.head(3).to_string(index=False))
    # describe(): instant stats (count, mean, std, min, 25%/50%/75% percentiles, max) for numeric columns.
    #print("\nNumeric summary (describe()):\n", df.describe().round(1).to_string())
    # value_counts(): count how many times each category appears (great for spotting typos/imbalance).
    print("\nBrand counts (value_counts()):\n", df["brand"].value_counts().to_string())


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_series()
    # demo_2_dataframe_from_dict()
    demo_3_inspect_and_value_counts()


main()
