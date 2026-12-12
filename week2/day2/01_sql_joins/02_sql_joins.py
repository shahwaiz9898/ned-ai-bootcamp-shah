"""
Week 2, Day 2 — Class 4: INNER JOIN vs LEFT JOIN & NULL Handling
=================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day2/01_sql_joins/02_sql_joins.py

Topics covered:
- INNER JOIN: keeps ONLY customers who placed at least one order
- LEFT JOIN: keeps ALL customers (even those with zero orders -> NULLs!)
- Using COALESCE() and WHERE ... IS NULL to spot missing relationships
"""

import sqlite3
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"


def build_in_memory_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    pd.read_csv(DATA_DIR / "customers.csv").to_sql("customers", conn, index=False)
    pd.read_csv(DATA_DIR / "orders.csv").to_sql("orders", conn, index=False)
    return conn


def demo_1_inner_join() -> None:
    print("=== Demo 1: INNER JOIN (Only Customers With Orders) ===")
    conn = build_in_memory_db()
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
    df = pd.read_sql_query(sql, conn)
    print(f"Rows returned: {len(df)} (Notice C06 and C07 vanished!)\n")
    print(df.to_string(index=False))


def demo_2_left_join_and_nulls() -> None:
    print("=== Demo 2: LEFT JOIN (Keep ALL Customers, Handle NULLs with COALESCE) ===")
    conn = build_in_memory_db()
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
    df = pd.read_sql_query(sql, conn)
    print(f"Rows returned: {len(df)} (All 7 customers preserved!)\n")
    print(df.to_string(index=False))


def demo_3_find_zero_order_customers() -> None:
    print("=== Demo 3: Find Customers With ZERO Orders (LEFT JOIN + IS NULL) ===")
    conn = build_in_memory_db()
    sql = """
        SELECT c.customer_id, c.name, c.city, c.joined_at
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.order_id IS NULL;
    """
    df = pd.read_sql_query(sql, conn)
    print("Inactive customers to re-engage:\n", df.to_string(index=False))


def main() -> None:
    # Uncomment ONE demo at a time during class:
    demo_1_inner_join()
    # demo_2_left_join_and_nulls()
    # demo_3_find_zero_order_customers()


main()
