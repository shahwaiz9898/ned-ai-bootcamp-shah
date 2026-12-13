"""
Week 2, Day 2 — Class 4 Mini Application: Repeatable Store ETL CLI
===================================================================
Run: python week2/day2/02_etl_pipeline/01_mini_store_etl.py

REAL-WORLD PROBLEM STATEMENT:
- An online store has two separate files: a registered customer list (`customers.csv`)
  and daily order records (`orders_raw.csv`, which has a duplicate order `O101` and an
  invalid negative price `-500`).
- The store owner wants an automated daily report showing accurate revenue per city
  (and in Lab 4, a list of signed-up customers who have never placed an order) WITHOUT
  manual Excel cleanup and WITHOUT double-counting orders if the script runs twice!

WHAT IS AN ETL PIPELINE?
- E = EXTRACT:   read untouched source files from data/raw/
- T = TRANSFORM: clean duplicates, fix/drop invalid values, validate rules
- L = LOAD:      save clean data to a database (SQLite) and/or summary files in data/cleaned/
- REPEATABLE (IDEMPOTENT): running this script 1 time or 10 times produces the exact same clean output!

WHAT TO EXPECT AT THE END:
1. A clean SQLite database created at `data/cleaned/store.db` (7 customers, 10 clean orders).
2. A summary CSV exported at `data/cleaned/city_revenue_summary.csv`.
3. A terminal table showing clean revenue per city:
     Karachi   -> 6 orders, PKR 35,000
     Lahore    -> 3 orders, PKR 19,900
     Islamabad -> 1 order,  PKR 11,200
"""

import logging
import sqlite3
from pathlib import Path
import pandas as pd

# Pipelines use Python's `logging` module (instead of bare print) so every step has a clear [INFO] tag.
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
log = logging.getLogger("store_etl")

# Build paths relative to THIS script so it works no matter which folder you run `python` from.
# Golden rule: NEVER overwrite data/raw/; always write cleaned outputs to data/cleaned/.
BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
DB_PATH = CLEAN_DIR / "store.db"


def extract() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Step 1 (EXTRACT): Read untouched raw CSV files from data/raw/."""
    customers_df = pd.read_csv(RAW_DIR / "customers.csv")
    raw_orders_df = pd.read_csv(RAW_DIR / "orders_raw.csv")
    log.info("EXTRACT: loaded %d customers and %d raw orders", len(customers_df), len(raw_orders_df))
    print("\nAll raw orders (notice duplicate O101 and -500 at the bottom):\n" + raw_orders_df.to_string(index=False))
    return customers_df, raw_orders_df


def transform(raw_orders_df: pd.DataFrame) -> pd.DataFrame:
    """Step 2 (TRANSFORM): Deduplicate orders and remove impossible negative/zero prices."""
    # Remove duplicate order_ids (keep the first occurrence)
    deduped_orders = raw_orders_df.drop_duplicates(subset=["order_id"]).copy()
    duplicate_count = len(raw_orders_df) - len(deduped_orders)

    # Business rule: an order price must be > 0 (True=1 in Pandas, so .sum() counts bad rows)
    invalid_price_count = int((deduped_orders["amount_pkr"] <= 0).sum())
    clean_orders_df = deduped_orders[deduped_orders["amount_pkr"] > 0]

    log.info(
        "TRANSFORM: removed %d duplicate(s) and %d invalid price(s) -> %d clean orders",
        duplicate_count,
        invalid_price_count,
        len(clean_orders_df),
    )
    return clean_orders_df


def load(customers_df: pd.DataFrame, clean_orders_df: pd.DataFrame) -> None:
    """Step 3 (LOAD): Save clean tables into SQLite and export a SQL-aggregated summary CSV."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)

    # `with sqlite3.connect(...)` automatically commits changes safely when the block exits.
    with sqlite3.connect(DB_PATH) as conn:
        # if_exists="replace" makes this pipeline REPEATABLE (re-running replaces cleanly instead of duplicating!)
        customers_df.to_sql("customers", conn, if_exists="replace", index=False)
        clean_orders_df.to_sql("orders", conn, if_exists="replace", index=False)

        # Join clean customers + orders in SQL to compute total orders and revenue per city.
        # How SQL executes this query step by step:
        #   1. FROM customers c        -> start with the LEFT table (`customers`, short alias `c`)
        #   2. INNER JOIN orders o ON  -> attach each matching order (alias `o`) where customer_id matches
        #      (drops customers with 0 orders, since we only want cities with revenue)
        #   3. GROUP BY c.city         -> bundle all matched rows sharing the same city into 1 group
        #   4. SELECT ...              -> for each city group, output:
        #        - c.city              -> the city name
        #        - COUNT(o.order_id)   -> how many orders happened in that city (aliased as `orders`)
        #        - SUM(o.amount_pkr)   -> total PKR spent in that city (aliased as `revenue_pkr`)
        #   5. ORDER BY revenue_pkr DESC -> sort highest-revenue city first (DESC = descending)
        city_revenue_sql = """
            SELECT
                c.city,
                COUNT(o.order_id) AS orders,
                SUM(o.amount_pkr) AS revenue_pkr
            FROM customers c
            INNER JOIN orders o ON c.customer_id = o.customer_id
            GROUP BY c.city
            ORDER BY revenue_pkr DESC;
        """
        # pd.read_sql_query() runs the SQL on SQLite (`conn`) and returns the result as a Pandas DataFrame
        city_summary_df = pd.read_sql_query(city_revenue_sql, conn)

    # Export the summary table as a clean CSV (index=False skips Pandas' 0, 1, 2 row numbers)
    summary_csv_path = CLEAN_DIR / "city_revenue_summary.csv"
    city_summary_df.to_csv(summary_csv_path, index=False)

    log.info("LOAD: wrote SQLite DB (%s) and %s", DB_PATH.name, summary_csv_path.name)
    print("\n=== Final City Revenue Summary ===\n" + city_summary_df.to_string(index=False))


def main() -> None:
    customers_df, raw_orders_df = extract()
    clean_orders_df = transform(raw_orders_df)
    load(customers_df, clean_orders_df)


main()
