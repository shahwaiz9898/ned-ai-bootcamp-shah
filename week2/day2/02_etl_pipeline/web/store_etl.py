"""Pure Pandas + SQLite ETL and SQL query service for the Store ETL web app."""

import sqlite3
from pathlib import Path
import pandas as pd


def run_store_etl(
    customers_df: pd.DataFrame,
    raw_orders_df: pd.DataFrame,
    db_path: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Run a repeatable (idempotent) ETL pipeline:
      1. TRANSFORM: remove duplicate order_ids and invalid prices (<= 0)
      2. LOAD:      write clean tables to SQLite (`if_exists="replace"`) + summary CSV
    """
    # Step 1 (TRANSFORM): remove duplicate orders (keep first occurrence)
    deduped_orders = raw_orders_df.drop_duplicates(subset=["order_id"]).copy()
    duplicate_count = len(raw_orders_df) - len(deduped_orders)

    # Business rule: order price must be positive (> 0)
    invalid_price_count = int((deduped_orders["amount_pkr"] <= 0).sum())
    clean_orders_df = deduped_orders[deduped_orders["amount_pkr"] > 0]

    # Step 2 (LOAD): save clean tables into SQLite (replace cleanly on every run)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        customers_df.to_sql("customers", conn, if_exists="replace", index=False)
        clean_orders_df.to_sql("orders", conn, if_exists="replace", index=False)

    # Run SQL aggregation and export summary CSV next to store.db
    city_summary_df = query_city_revenue(db_path)
    summary_csv_path = db_path.parent / "city_revenue_summary.csv"
    city_summary_df.to_csv(summary_csv_path, index=False)

    report = {
        "customers_loaded": len(customers_df),
        "raw_orders": len(raw_orders_df),
        "duplicates_removed": duplicate_count,
        "invalid_prices_removed": invalid_price_count,
        "clean_orders_loaded": len(clean_orders_df),
        "sqlite_db": db_path.name,
        "summary_csv": summary_csv_path.name,
    }
    return clean_orders_df, city_summary_df, report


def query_city_revenue(db_path: Path) -> pd.DataFrame:
    """INNER JOIN customers + orders to compute order count and total revenue per city."""
    sql = """
        SELECT
            c.city,
            COUNT(o.order_id) AS orders,
            SUM(o.amount_pkr) AS revenue_pkr
        FROM customers c
        INNER JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.city
        ORDER BY revenue_pkr DESC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)


def query_customer_spending(db_path: Path, min_orders: int = 0) -> pd.DataFrame:
    """
    LEFT JOIN keeps ALL customers (even 0-order customers when min_orders=0).
    Parameterized HAVING filters groups safely without SQL injection.
    """
    sql = """
        SELECT
            c.customer_id,
            c.name,
            c.city,
            COUNT(o.order_id) AS order_count,
            COALESCE(SUM(o.amount_pkr), 0) AS total_spent_pkr
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_id, c.name, c.city
        HAVING COUNT(o.order_id) >= ?
        ORDER BY total_spent_pkr DESC, c.customer_id ASC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=(min_orders,))


def query_inactive_customers(db_path: Path) -> pd.DataFrame:
    """LEFT JOIN + IS NULL finds customers in the LEFT table with zero matching orders."""
    sql = """
        SELECT c.customer_id, c.name, c.city, c.joined_at
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.order_id IS NULL
        ORDER BY c.customer_id ASC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)
