# Lab 1: Extend the Interactive Smart Phone Finder (Class 1)

## Problem Statement
> A Pakistani phone retailer (like PriceOye) wants a **"Similar Phones"** feature on every product page: when a shopper views an expensive or out-of-stock phone (such as Samsung Galaxy S24), the app should automatically recommend the closest alternatives by specs and price, filterable by budget, while flagging messy catalog data early.

**Goal:** Practice loading CSV/JSON with Pandas, adding derived columns, filtering, and extending an interactive menu-driven NumPy cosine-similarity CLI.
**Time Box:** 20 to 25 minutes.
**Starting Point:** Run `01_numpy/01_`..`03_`, `02_pandas/01_series_and_dataframe.py`, `02_pandas/02_common_methods.py`, and `02_pandas/03_mini_phone_finder.py` first.

---

## Step-by-Step Tasks

1. Copy `week2/day1/02_pandas/03_mini_phone_finder.py` to `my_labs/lab1_phone_finder.py` (create `my_labs/` if needed).
2. **Add Menu Option 4: Data Quality Summary** (and move `Exit` to Option 5):
   - Print the shape of `phones_raw.csv` (`rows x cols`).
   - Print missing values per column (`df.isna().sum()`) and unique `brand` strings so you can spot the 2 quality bugs (`" Samsung "` whitespace and missing `rating`).
3. **Add a derived column (`price_usd`):**
   - Right after loading `df`, compute `df["price_usd"] = (df["price_pkr"] / 280).round(0).astype(int)`.
   - Include `price_usd` in the printed match table inside `prompt_similar_phones()`.
4. **Add an optional max-budget prompt inside Option 2 (AI Matcher):**
   - Ask `Max budget in PKR? [press Enter for any]: `.
   - If the user enters a number, filter `similar` so only alternatives with `price_pkr <= max_budget` are returned.
5. **Bonus (JSON merge):** Load `data/brands.json`, strip whitespace from `df["brand"]`, and merge `official_pta_warranty` into the results table.

---

## Check Your Work
- Run `python my_labs/lab1_phone_finder.py`, choose Option 2, pick `Samsung Galaxy S24`, enter `5` matches and max budget `190000`.
- Does it show only similar phones priced at or under PKR 190,000, including `price_usd`?
- Does your new Data Quality menu option reveal both quality bugs?

<details>
<summary>Instructor Reference Solution (Key Additions)</summary>

```python
# Right after df = pd.read_csv(DATA_PATH):
df["brand"] = df["brand"].str.strip()
df["price_usd"] = (df["price_pkr"] / 280).round(0).astype(int)

# Inside prompt_similar_phones(df):
raw_budget = input("Max budget in PKR? [press Enter for any]: ").strip()
similar = find_similar_phones(df, target_model, top_n=len(df))
if raw_budget.isdigit():
    similar = similar[similar["price_pkr"] <= int(raw_budget)]
similar = similar.head(top_n)

cols = ["model", "brand", "price_pkr", "price_usd", "ram_gb", "battery_mah", "match_pct"]
print(similar[cols].to_string(index=False))
```

</details>
