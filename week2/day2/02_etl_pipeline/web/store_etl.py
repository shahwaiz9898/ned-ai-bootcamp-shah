"""Pure Pandas + SQLite ETL and SQL query service for the Store ETL web app."""

import json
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

    # LAB 4 - Task 3: save the audit report to disk next to store.db.
    # write_text() overwrites the file every run, so re-running never piles up old reports.
    report_path = db_path.parent / "quality_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    return clean_orders_df, city_summary_df, report


def city_filter(city: str) -> tuple[str, tuple]:
    """
    Build the optional city filter shared by every query.
    "All" -> no filter. Otherwise -> "WHERE c.city = ?" plus the city as a safe parameter.
    """
    if city == "All":
        return "", ()
    return "WHERE c.city = ?", (city,)


def query_city_revenue(db_path: Path, city: str = "All") -> pd.DataFrame:
    """INNER JOIN customers + orders to compute order count and total revenue per city."""
    where_clause, params = city_filter(city)
    sql = f"""
        SELECT
            c.city,
            COUNT(o.order_id) AS orders,
            SUM(o.amount_pkr) AS revenue_pkr
        FROM customers c
        INNER JOIN orders o ON c.customer_id = o.customer_id
        {where_clause}
        GROUP BY c.city
        ORDER BY revenue_pkr DESC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def query_customer_spending(db_path: Path, min_orders: int = 0, city: str = "All") -> pd.DataFrame:
    """
    LEFT JOIN keeps ALL customers (even 0-order customers when min_orders=0).
    Parameterized HAVING filters groups safely without SQL injection.
    LAB 4 - Task 1: optional city filter -> parameterized `WHERE c.city = ?`.
    """
    # WHERE runs BEFORE grouping (filters customers by city);
    # HAVING runs AFTER grouping (filters by order count).
    where_clause, city_params = city_filter(city)
    sql = f"""
        SELECT
            c.customer_id,
            c.name,
            c.city,
            COUNT(o.order_id) AS order_count,
            COALESCE(SUM(o.amount_pkr), 0) AS total_spent_pkr
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        {where_clause}
        GROUP BY c.customer_id, c.name, c.city
        HAVING COUNT(o.order_id) >= ?
        ORDER BY total_spent_pkr DESC, c.customer_id ASC;
    """
    # The ? marks are filled IN ORDER: first the city (only if filtering), then min_orders.
    params = city_params + (min_orders,)
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def query_top_items(db_path: Path, city: str = "All") -> pd.DataFrame:
    """
    LAB 4 - Task 2: GROUP BY item -> how many times each item sold and how much it earned.
    The city lives in `customers`, so we INNER JOIN to know which city each order came from.
    """
    where_clause, params = city_filter(city)
    sql = f"""
        SELECT
            o.item,
            COUNT(*) AS orders,
            SUM(o.amount_pkr) AS revenue_pkr
        FROM orders o
        INNER JOIN customers c ON c.customer_id = o.customer_id
        {where_clause}
        GROUP BY o.item
        ORDER BY revenue_pkr DESC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def query_inactive_customers(db_path: Path, city: str = "All") -> pd.DataFrame:
    """LEFT JOIN + IS NULL finds customers in the LEFT table with zero matching orders."""
    # This query already has a WHERE, so the city check is added with AND instead.
    city_check, params = ("AND c.city = ?", (city,)) if city != "All" else ("", ())
    sql = f"""
        SELECT c.customer_id, c.name, c.city, c.joined_at
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.order_id IS NULL {city_check}
        ORDER BY c.customer_id ASC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=params)
