# Lab 4: Extend the Store SQL & ETL Pipeline (Class 4)

## Problem Statement
> An online store has two separate files: a registered customer list (`customers.csv`) and messy daily order records (`orders_raw.csv`, containing duplicate order `O101` and an invalid `-500` price). The store owner wants an automated daily script that loads clean tables into SQLite, reports accurate revenue per city, lists repeat buyers (`2+` orders), and identifies signed-up customers who have never placed an order — without manual Excel work and without double-counting if the script runs twice.

**Goal:** Practice SQLite `LEFT JOIN`, parameterized `HAVING`, and repeatable Python ETL outputs while preserving `data/raw/`.
**Time Box:** 25 minutes.
**Starting Point:** Run `01_sql_joins/01_sql_basics.py`, `01_sql_joins/02_sql_joins.py`, and `02_etl_pipeline/01_mini_store_etl.py`.

---

## Step-by-Step Tasks

1. Copy `week2/day2/02_etl_pipeline/01_mini_store_etl.py` to `my_labs/lab4_store_etl.py`.
2. **Add a `LEFT JOIN` query:** Query `store.db` for customers with **zero orders** (`WHERE o.order_id IS NULL`) and print them cleanly.
3. **Add a parameterized `HAVING` query:** Write a function `get_active_customers(conn, min_orders: int)` using `GROUP BY ... HAVING COUNT(o.order_id) >= ?` and call it with `min_orders=2`.
4. **Save a `quality_report.json`:** Record `raw_orders`, `duplicates_removed`, `negative_prices_removed`, and `clean_orders` into `data/cleaned/quality_report.json`.
5. **Verify idempotency:** Run your script **twice in a row** and confirm the output counts and SQLite row counts stay identical (no duplicated rows on re-run!).

---

## Check Your Work
- Is `data/raw/orders_raw.csv` completely untouched?
- Does `LEFT JOIN` return `Zain Ali` and `Nadia Noor`?
- Does `HAVING COUNT(o.order_id) >= 2` return `Ayesha Khan`, `Bilal Ahmed`, and `Usman Raza`?
