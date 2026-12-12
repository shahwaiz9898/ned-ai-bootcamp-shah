"""
Week 2, Day 2 — Class 4 Mini Application: Repeatable Store ETL CLI
===================================================================
Run: python week2/day2/02_etl_pipeline/01_mini_store_etl.py

Demonstrates a clean, logged, repeatable ETL pipeline:
1. EXTRACT  -> read untouched files from data/raw/
2. TRANSFORM -> remove duplicate orders & invalid negative prices
3. LOAD     -> write clean tables to data/cleaned/store.db + summary CSV
"""

import logging
import sqlite3
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
log = logging.getLogger("store_etl")

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
DB_PATH = CLEAN_DIR / "store.db"


def extract() -> tuple[pd.DataFrame, pd.DataFrame]:
    customers = pd.read_csv(RAW_DIR / "customers.csv")
    orders = pd.read_csv(RAW_DIR / "orders_raw.csv")
    log.info("EXTRACT: loaded %d customers and %d raw orders", len(customers), len(orders))
    return customers, orders


def transform(orders: pd.DataFrame) -> pd.DataFrame:
    clean = orders.drop_duplicates(subset=["order_id"]).copy()
    dupes = len(orders) - len(clean)
    bad_prices = int((clean["amount_pkr"] <= 0).sum())
    clean = clean[clean["amount_pkr"] > 0]
    log.info(
        "TRANSFORM: removed %d duplicate(s) and %d negative price(s) -> %d clean orders",
        dupes,
        bad_prices,
        len(clean),
    )
    return clean


def load(customers: pd.DataFrame, orders: pd.DataFrame) -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        customers.to_sql("customers", conn, if_exists="replace", index=False)
        orders.to_sql("orders", conn, if_exists="replace", index=False)

        summary = pd.read_sql_query(
            """
            SELECT c.city, COUNT(o.order_id) AS orders, SUM(o.amount_pkr) AS revenue_pkr
            FROM customers c
            INNER JOIN orders o ON c.customer_id = o.customer_id
            GROUP BY c.city
            ORDER BY revenue_pkr DESC;
            """,
            conn,
        )
    summary_path = CLEAN_DIR / "city_revenue_summary.csv"
    summary.to_csv(summary_path, index=False)
    log.info("LOAD: wrote SQLite DB (%s) and %s", DB_PATH.name, summary_path.name)
    print("\n=== City Revenue Summary ===")
    print(summary.to_string(index=False))


def main() -> None:
    customers, raw_orders = extract()
    clean_orders = transform(raw_orders)
    load(customers, clean_orders)


main()
