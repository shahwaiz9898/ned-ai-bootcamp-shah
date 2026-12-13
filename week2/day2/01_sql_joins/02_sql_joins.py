"""
Week 2, Day 2 — Class 4: INNER JOIN vs LEFT JOIN & NULL Handling
=================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day2/01_sql_joins/02_sql_joins.py

Topics covered:
- Which table is LEFT vs RIGHT?
  Read `FROM customers LEFT JOIN orders` left-to-right:
    * LEFT table  = the table after FROM (`customers`)
    * RIGHT table = the table after JOIN (`orders`)
- INNER JOIN: keeps ONLY rows that match in BOTH tables (drops zero-order customers)
- LEFT JOIN: keeps ALL rows from the LEFT table (`customers`), filling unmatched RIGHT rows with NULL
- Using COALESCE() and WHERE ... IS NULL to spot missing relationships
"""

import sqlite3
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"


def build_in_memory_db() -> sqlite3.Connection:
    # ":memory:" creates a temporary SQLite database in RAM (no .db file left on disk).
    conn = sqlite3.connect(":memory:")
    customers_df = pd.read_csv(DATA_DIR / "customers.csv")
    orders_df = pd.read_csv(DATA_DIR / "orders.csv")
    customers_df.to_sql("customers", conn, index=False)
    orders_df.to_sql("orders", conn, index=False)
    return conn


def print_sample_tables(conn: sqlite3.Connection) -> None:
    """Preview both tables so you can visually trace which customers match orders."""
    customers_df = pd.read_sql_query("SELECT * FROM customers;", conn)
    sample_orders_df = pd.read_sql_query("SELECT * FROM orders LIMIT 5;", conn)
    total_orders = conn.execute("SELECT COUNT(*) FROM orders;").fetchone()[0]

    print(f"\n`customers` table (all {len(customers_df)} rows — notice C06 & C07):\n" + customers_df.to_string(index=False))
    print(f"\n`orders` table (first 5 of {total_orders} rows):\n" + sample_orders_df.to_string(index=False))


def demo_1_inner_join() -> None:
    print("=== Demo 1: INNER JOIN (Only Customers With Orders) ===")
    conn = build_in_memory_db()
    print_sample_tables(conn)

    # `customers c` and `orders o` are short table aliases (so we write c.city instead of customers.city).
    # INNER JOIN keeps ONLY rows where c.customer_id matches an o.customer_id in orders.
    # Customers with zero orders (C06 & C07) disappear from the result!
    sql = """
        SELECT
            c.customer_id,
            c.name,
            c.city,
            COUNT(o.order_id) AS orders,
            SUM(o.amount_pkr) AS total_spent_pkr
        FROM customers c
        INNER JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_id, c.name, c.city
        ORDER BY total_spent_pkr DESC;
    """
    active_customers = pd.read_sql_query(sql, conn)
    print(
        f"\nQuery result — INNER JOIN ({len(active_customers)} rows; C06 & C07 vanished!):\n"
        + active_customers.to_string(index=False)
    )


def demo_2_left_join_and_nulls() -> None:
    print("=== Demo 2: LEFT JOIN (Keep ALL Customers, Handle NULLs with COALESCE) ===")
    conn = build_in_memory_db()
    print_sample_tables(conn)

    # WHICH TABLE IS "LEFT"?
    #   FROM customers c  -> LEFT table  (comes first, after FROM)
    #   LEFT JOIN orders o -> RIGHT table (comes second, after JOIN)
    # LEFT JOIN keeps EVERY row from the LEFT table (`customers`), even with zero matching orders.
    # For customers with no orders, all RIGHT table (`orders`) columns become NULL:
    #   - COUNT(o.order_id) ignores NULLs -> returns 0 (avoid COUNT(*), which would return 1!).
    #   - COALESCE(value, 0) replaces NULL with 0 (like `value ?? 0` or `value or 0`).
    sql = """
        SELECT
            c.customer_id,
            c.name,
            c.city,
            COUNT(o.order_id) AS orders,
            COALESCE(SUM(o.amount_pkr), 0) AS total_spent_pkr
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_id, c.name, c.city
        ORDER BY total_spent_pkr DESC;
    """
    all_customers_summary = pd.read_sql_query(sql, conn)
    print(
        f"\nQuery result — LEFT JOIN ({len(all_customers_summary)} rows; all 7 customers preserved!):\n"
        + all_customers_summary.to_string(index=False)
    )


def demo_3_find_zero_order_customers() -> None:
    print("=== Demo 3: Find Customers With ZERO Orders (LEFT JOIN + IS NULL) ===")
    conn = build_in_memory_db()
    print_sample_tables(conn)

    # Classic "anti-join" pattern to find missing relationships:
    #   1. LEFT JOIN attaches matching orders (unmatched customers get NULL for o.order_id).
    #   2. WHERE o.order_id IS NULL keeps ONLY those unmatched customers (use `IS NULL`, never `= NULL`!).
    sql = """
        SELECT c.customer_id, c.name, c.city, c.joined_at
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.order_id IS NULL;
    """
    inactive_customers = pd.read_sql_query(sql, conn)
    print(
        f"\nQuery result — Inactive customers to re-engage ({len(inactive_customers)} found):\n"
        + inactive_customers.to_string(index=False)
    )


def main() -> None:
    # Uncomment ONE demo at a time during class:
    # demo_1_inner_join()
    # demo_2_left_join_and_nulls()
    demo_3_find_zero_order_customers()


main()
