"""
Week 2, Day 2 — Class 4: SQLite Basics, GROUP BY, HAVING & Parameterized Queries
=================================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day2/01_sql_joins/01_sql_basics.py

Topics covered:
- Loading CSVs into relational SQLite tables with Primary & Foreign Keys
- SELECT, WHERE, ORDER BY, LIMIT
- GROUP BY, aggregates (COUNT, SUM, AVG), and HAVING
- Parameterized queries (?) into Pandas (pd.read_sql_query)
"""

import sqlite3
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"


def build_in_memory_db() -> sqlite3.Connection:
    # ":memory:" creates a fast temporary SQLite database in RAM (no .db file left on disk).
    conn = sqlite3.connect(":memory:")
    # SQLite disables foreign-key checks by default; this turns them ON.
    conn.execute("PRAGMA foreign_keys = ON;")

    # Load each CSV with Pandas, then write it directly into a SQLite table via .to_sql().
    # index=False skips saving Pandas' 0, 1, 2 row numbers as an extra column.
    customers_df = pd.read_csv(DATA_DIR / "customers.csv")
    orders_df = pd.read_csv(DATA_DIR / "orders.csv")
    customers_df.to_sql("customers", conn, index=False)
    orders_df.to_sql("orders", conn, index=False)
    return conn


def print_sample_orders(conn: sqlite3.Connection, count: int = 5) -> None:
    """Preview the first few raw rows in the `orders` table so query results are easy to compare."""
    sample_df = pd.read_sql_query(f"SELECT * FROM orders LIMIT {count};", conn)
    total_rows = conn.execute("SELECT COUNT(*) FROM orders;").fetchone()[0]
    print(f"\nSample `orders` table (first {count} of {total_rows} rows):\n" + sample_df.to_string(index=False))


def demo_1_select_where_order() -> None:
    print("=== Demo 1: SELECT, WHERE, ORDER BY, LIMIT ===")
    conn = build_in_memory_db()
    print_sample_orders(conn)

    # SQL reading order:
    #   FROM orders          -> start with the orders table
    #   WHERE amount_pkr >=? -> keep only rows >= our threshold
    #   ORDER BY ... DESC    -> sort highest amount first
    #   LIMIT 5              -> keep only the top 5 rows
    sql = """
        SELECT order_id, customer_id, item, amount_pkr
        FROM orders
        WHERE amount_pkr >= ?
        ORDER BY amount_pkr DESC
        LIMIT 5;
    """
    min_amount_pkr = 5000
    # Always pass values via params=(...) instead of f-strings to prevent SQL injection!
    # Note the trailing comma `(min_amount_pkr,)` — Python needs it to make a 1-item tuple.
    high_value_orders = pd.read_sql_query(sql, conn, params=(min_amount_pkr,))
    print(f"\nQuery result — Top 5 orders >= PKR {min_amount_pkr:,}:\n" + high_value_orders.to_string(index=False))


def demo_2_groupby_and_having() -> None:
    print("=== Demo 2: GROUP BY + HAVING (Filter Aggregated Groups) ===")
    conn = build_in_memory_db()
    print_sample_orders(conn)

    # GROUP BY merges all rows sharing the same customer_id into 1 summary row:
    #   COUNT(*)                  -> how many orders this customer placed
    #   SUM(amount_pkr)           -> total PKR spent by this customer
    #   ROUND(AVG(amount_pkr), 0) -> average order size rounded to whole PKR
    #   AS ...                    -> gives each calculated column a clean output name
    # WHERE filters raw rows BEFORE grouping; HAVING filters groups AFTER counting!
    sql = """
        SELECT
            customer_id,
            COUNT(*) AS order_count,
            SUM(amount_pkr) AS total_spent_pkr,
            ROUND(AVG(amount_pkr), 0) AS avg_order_pkr
        FROM orders
        GROUP BY customer_id
        HAVING COUNT(*) >= ?
        ORDER BY total_spent_pkr DESC;
    """
    min_orders = 2
    repeat_customers = pd.read_sql_query(sql, conn, params=(min_orders,))
    print(f"\nQuery result — Repeat customers ({min_orders}+ orders):\n" + repeat_customers.to_string(index=False))


def main() -> None:
    # Uncomment ONE demo at a time during class:
    demo_1_select_where_order()
    # demo_2_groupby_and_having()


main()
