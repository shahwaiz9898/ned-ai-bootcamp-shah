"""Pandas SUPER SIMPLE (start here if the other files feel hard).

Story: you run a small shop and keep your products in a table.

Run (from the ned-ai-bootcamp folder):
    python week2/day1/02_pandas/00_pandas_super_simple.py

It saves a CSV file to week2/day1/02_pandas/outputs/shop.csv
(open it in Excel to see it!). The outputs/ folder is ignored by git.
"""

from pathlib import Path

import pandas as pd

# STEP 1: Make a table (DataFrame). Each key = a column name, each list = that column's values.
df = pd.DataFrame({
    "Product": ["Pen", "Notebook", "Bag"],
    "Price": [50, 200, 1500],
    "Stock": [100, 40, 5],
})
print("1. My shop table:")
print(df, "\n")

# STEP 2: Add a new row at the end (values in the SAME order as the columns)
df.loc[len(df)] = ["Water Bottle", 800, 20]
print("2. After adding a new product:")
print(df, "\n")

# STEP 3: Get one column
print("3. Only prices:", df["Price"].tolist(), "\n")

# STEP 4: Quick answers
print("4. Average price:", df["Price"].mean())
print("   Total stock:", df["Stock"].sum(), "\n")

# STEP 5: Filter (only rows you want)
print("5. Cheap products (under 500):")
print(df[df["Price"] < 500], "\n")

# STEP 6: Sort (cheapest first)
print("6. Sorted by price:")
print(df.sort_values("Price"), "\n")

# STEP 7: Add a new column (calculated from other columns)
df["Stock Value"] = df["Price"] * df["Stock"]
print("7. With a new 'Stock Value' column:")
print(df, "\n")

# STEP 8: Save to a CSV file (open it in Excel!)
out_dir = Path(__file__).parent / "outputs"
out_dir.mkdir(exist_ok=True)
csv_path = out_dir / "shop.csv"
df.to_csv(csv_path, index=False)  # index=False -> don't save the 0,1,2 row numbers
print("8. Saved to:", csv_path)

# STEP 9: Read it back from the CSV file
again = pd.read_csv(csv_path)
print("9. Read back from CSV:")
print(again)
