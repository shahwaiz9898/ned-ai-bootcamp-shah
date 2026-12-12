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
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    pd.read_csv(DATA_DIR / "customers.csv").to_sql("customers", conn, index=False)
    pd.read_csv(DATA_DIR / "orders.csv").to_sql("orders", conn, index=False)
    return conn


def demo_1_select_where_order() -> None:
    print("=== Demo 1: SELECT, WHERE, ORDER BY, LIMIT ===")
    conn = build_in_memory_db()
    sql = """
        SELECT order_id, customer_id, item, amount_pkr
        FROM orders
        WHERE amount_pkr >= ?
        ORDER BY amount_pkr DESC
        LIMIT 5;
    """
    # Always pass user inputs via params=(...) to prevent SQL injection!
    df = pd.read_sql_query(sql, conn, params=(5000,))
    print(df.to_string(index=False))


def demo_2_groupby_and_having() -> None:
    print("=== Demo 2: GROUP BY + HAVING (Filter Aggregated Groups) ===")
    conn = build_in_memory_db()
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
    df = pd.read_sql_query(sql, conn, params=(2,))
    print("Repeat customers (2+ orders):\n", df.to_string(index=False))


def main() -> None:
    # Uncomment ONE demo at a time during class:
    demo_1_select_where_order()
    # demo_2_groupby_and_having()


main()
