"""
Week 2, Day 2 — Class 4 Web App: Repeatable Store ETL & SQL Explorer (Streamlit)
=================================================================================
Run: streamlit run week2/day2/02_etl_pipeline/web/app.py

REAL-WORLD PROBLEM STATEMENT:
- An online store has a registered customer list (`customers.csv`) and messy daily order
  records (`orders_raw.csv`, containing duplicate `O101` and an invalid `-500` price).
- The store owner wants an automated daily report showing accurate revenue per city and
  registered customers with zero orders — without manual Excel work or double-counting.

Clean separation of concerns:
- UI lives here (02_etl_pipeline/web/app.py)
- Pure Pandas + SQLite ETL & SQL queries live in 02_etl_pipeline/web/store_etl.py
"""

import json
import time
from pathlib import Path
import pandas as pd
import streamlit as st

from store_etl import (
    query_city_revenue,
    query_customer_spending,
    query_inactive_customers,
    query_top_items,
    run_store_etl,
)

# Paths relative to 02_etl_pipeline/ (never modify data/raw/; always write to data/cleaned/)
PIPELINE_DIR = Path(__file__).parent.parent
RAW_DIR = PIPELINE_DIR / "data" / "raw"
CLEAN_DIR = PIPELINE_DIR / "data" / "cleaned"
DB_PATH = CLEAN_DIR / "store.db"

st.set_page_config(page_title="Store ETL & SQL Explorer", layout="wide")
st.title("Store ETL Pipeline & SQL Explorer")
st.caption(
    "Scenario: An online store has a customer list (`customers.csv`) and messy daily orders (`orders_raw.csv`). "
    "Automate clean revenue-by-city reports and spot customers with zero orders without manual Excel edits or double-counting."
)

# Columns the ETL and SQL queries need. Any uploaded CSV must have at least these.
REQUIRED_CUSTOMER_COLS = ["customer_id", "name", "city", "joined_at"]
REQUIRED_ORDER_COLS = ["order_id", "customer_id", "item", "amount_pkr"]

# Optional uploads: if you upload a file it is used; otherwise the default file in data/raw/ is used.
# Uploaded files are only read into memory; data/raw/ is NEVER overwritten.
st.subheader("1. Choose Your Data")
up_cust_col, up_ord_col = st.columns(2)
uploaded_customers = up_cust_col.file_uploader("Upload customers CSV (optional)", type=["csv"], key="up_customers")
uploaded_orders = up_ord_col.file_uploader("Upload orders CSV (optional)", type=["csv"], key="up_orders")

customers_df = pd.read_csv(uploaded_customers) if uploaded_customers else pd.read_csv(RAW_DIR / "customers.csv")
raw_orders_df = pd.read_csv(uploaded_orders) if uploaded_orders else pd.read_csv(RAW_DIR / "orders_raw.csv")
customers_source = uploaded_customers.name if uploaded_customers else "default data/raw/customers.csv"
orders_source = uploaded_orders.name if uploaded_orders else "default data/raw/orders_raw.csv"
st.caption(f"Using customers from **{customers_source}** and orders from **{orders_source}**.")

# Check the columns BEFORE running anything, and explain exactly what is missing
missing_cust = [c for c in REQUIRED_CUSTOMER_COLS if c not in customers_df.columns]
missing_ord = [c for c in REQUIRED_ORDER_COLS if c not in raw_orders_df.columns]
if missing_cust or missing_ord:
    if missing_cust:
        st.error(f"Customers file is missing columns: {missing_cust}. Required: {REQUIRED_CUSTOMER_COLS}")
    if missing_ord:
        st.error(f"Orders file is missing columns: {missing_ord}. Required: {REQUIRED_ORDER_COLS}")
    st.stop()

# If the chosen files change, forget the old results so we never show numbers from the previous data
data_signature = (customers_source, len(customers_df), orders_source, len(raw_orders_df))
if st.session_state.get("data_signature") != data_signature:
    st.session_state["data_signature"] = data_signature
    st.session_state.pop("etl_report", None)
    st.session_state.pop("clean_orders_df", None)

# Preview raw source files before running ETL so students can spot the 2 dirty rows upfront
with st.expander(
    f"Preview Raw Files ({len(customers_df)} customers, {len(raw_orders_df)} orders)",
    expanded=True,
):
    raw_cust_col, raw_ord_col = st.columns(2)
    with raw_cust_col:
        st.markdown(f"**Customers (LEFT table) — {customers_source}**")
        st.dataframe(customers_df, width="stretch", hide_index=True)
    with raw_ord_col:
        st.markdown(f"**Orders (RIGHT table) — {orders_source}** (default file has duplicate `O101` & `-500` at the bottom)")
        st.dataframe(raw_orders_df, width="stretch", hide_index=True)

# Primary action button: runs Extract -> Transform -> Load into SQLite
if st.button("Run Repeatable ETL Pipeline", type="primary"):
    with st.status("Running Store ETL pipeline...", expanded=True) as status:
        st.write("1. EXTRACT: Reading untouched `customers.csv` and `orders_raw.csv`...")
        time.sleep(0.3)  # Brief pause for live classroom demo visibility
        st.write("2. TRANSFORM: Dropping duplicate `order_id` rows and negative prices (`<= 0`)...")
        time.sleep(0.3)
        clean_orders_df, city_summary_df, report = run_store_etl(customers_df, raw_orders_df, DB_PATH)
        st.write(f"3. LOAD: Replaced clean tables in `data/cleaned/{DB_PATH.name}` and exported summary CSV.")
        time.sleep(0.25)
        status.update(label="ETL complete! Re-running will produce identical counts.", state="complete", expanded=False)

    # Save latest report in session_state so interactive SQL sliders below stay visible across reruns
    st.session_state["etl_report"] = report
    st.session_state["clean_orders_df"] = clean_orders_df

if "etl_report" in st.session_state and DB_PATH.exists():
    report = st.session_state["etl_report"]
    clean_orders_df = st.session_state["clean_orders_df"]

    # 4 side-by-side KPI summary cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Raw Orders", report["raw_orders"])
    col2.metric("Duplicates Removed", report["duplicates_removed"])
    col3.metric("Invalid Prices Dropped", report["invalid_prices_removed"])
    col4.metric("Clean Orders in SQLite", report["clean_orders_loaded"])

    st.divider()
    st.subheader("Interactive SQLite Explorer (`store.db`)")

    # LAB 4 - Task 1: ONE City dropdown placed ABOVE the views, so it filters ALL 4 SQL queries.
    # The choice is passed into SQL as a safe parameterized `WHERE c.city = ?`.
    city_options = ["All"] + sorted(customers_df["city"].unique().tolist())
    city_choice = st.selectbox("Filter by City (`WHERE c.city = ?`) - applies to every view below", city_options, key="city_filter")

    # Use a stateful horizontal radio bar instead of st.tabs so interacting with filters
    # inside a view NEVER resets back to view 1 on Streamlit reruns.
    sql_view = st.radio(
        "Choose a SQL Query to Run:",
        options=[
            "1. City Revenue (INNER JOIN)",
            "2. Customer Spending (LEFT JOIN + HAVING)",
            "3. Inactive Customers (IS NULL)",
            "4. Top-Selling Items (GROUP BY item)",  # LAB 4 - Task 2
        ],
        horizontal=True,
        key="sql_explorer_view",
    )

    if sql_view == "1. City Revenue (INNER JOIN)":
        city_df = query_city_revenue(DB_PATH, city=city_choice)
        st.caption(f"`INNER JOIN` + `GROUP BY c.city`: clean order count and total PKR revenue per city (**{city_choice}**).")
        st.dataframe(city_df, width="stretch", hide_index=True)

    elif sql_view == "2. Customer Spending (LEFT JOIN + HAVING)":
        # Horizontal selector passes a safe parameterized value into `HAVING COUNT(o.order_id) >= ?`
        min_orders = st.radio(
            "Minimum Orders (`HAVING COUNT(o.order_id) >= ?`)",
            options=[0, 1, 2, 3],
            index=0,
            horizontal=True,
            key="min_orders_having",
            help="Click 0, 1, 2, or 3 to filter out inactive/single-order customers using SQL HAVING.",
        )
        spending_df = query_customer_spending(DB_PATH, min_orders=min_orders, city=city_choice)
        st.caption(
            f"Showing **{len(spending_df)} customer(s)** in **{city_choice}** with at least **{min_orders} order(s)** "
            "(at `0`, `LEFT JOIN` + `COALESCE` keeps C06 & C07 with `0` spend)."
        )
        st.dataframe(spending_df, width="stretch", hide_index=True)

    elif sql_view == "4. Top-Selling Items (GROUP BY item)":
        # LAB 4 - Task 2: which items earned the most money (in the chosen city)
        top_items_df = query_top_items(DB_PATH, city=city_choice)
        st.caption(f"`GROUP BY item` + `COUNT(*)` + `SUM(amount_pkr)`: how many times each item sold and its total revenue (**{city_choice}**).")
        st.dataframe(top_items_df, width="stretch", hide_index=True)

    else:
        inactive_df = query_inactive_customers(DB_PATH, city=city_choice)
        st.caption(f"`LEFT JOIN ... WHERE o.order_id IS NULL`: customers with zero orders (**{city_choice}**).")
        if inactive_df.empty:
            st.success(f"Every customer in {city_choice} has placed at least one order.")
        else:
            st.dataframe(inactive_df, width="stretch", hide_index=True)

    # Side-by-side clean orders table and downloadable quality report JSON
    st.divider()
    table_col, report_col = st.columns([2, 1])
    with table_col:
        st.subheader("Clean Orders Loaded into SQLite")
        st.dataframe(clean_orders_df, width="stretch", hide_index=True)
    with report_col:
        st.subheader("ETL Audit Report")
        st.json(report)
        st.download_button(
            "Download quality_report.json",
            data=json.dumps(report, indent=2),
            file_name="quality_report.json",
            mime="application/json",
        )
else:
    st.info("Click **Run Repeatable ETL Pipeline** above to clean `orders_raw.csv`, load SQLite, and unlock the SQL Explorer.")

st.divider()
with st.expander("Lab 4 Exercise: Extend Store ETL & SQL Queries", expanded=True):
    st.markdown(
        """
Follow `week2/day2/02_etl_pipeline/lab4_sql_etl.md` (or extend this web app below):
1. **City Filter:** Add a city dropdown (`All`, `Karachi`, `Lahore`, `Islamabad`) that filters the Customer Spending query with a parameterized `WHERE c.city = ?`.
2. **Top-Selling Items Tab:** Add a 4th tab querying `SELECT item, COUNT(*) AS qty, SUM(amount_pkr) AS revenue_pkr FROM orders GROUP BY item ORDER BY revenue_pkr DESC`.
3. **Save `quality_report.json` to disk:** Write `report` automatically to `data/cleaned/quality_report.json` inside `store_etl.py`.
4. **Verify Repeatability:** Click **Run Repeatable ETL Pipeline** twice in a row and confirm SQLite row counts stay identical (`10` clean orders).
        """
    )

# =============================================================================
# STUDENT LAB 4 WORKSPACE (Fill in the TODOs below!)
# =============================================================================

# TODO (Lab 4 - Task 1): Add a City dropdown filter for the Customer Spending tab
# Hint:
#   city_choice = st.selectbox("Filter by City", ["All", "Karachi", "Lahore", "Islamabad"])
#   if city_choice != "All":
#       spending_df = spending_df[spending_df["city"] == city_choice]

# TODO (Lab 4 - Task 2): Add a "Top-Selling Items" summary table using SQLite
# Hint:
#   with sqlite3.connect(DB_PATH) as conn:
#       top_items_df = pd.read_sql_query(
#           "SELECT item, COUNT(*) AS orders, SUM(amount_pkr) AS revenue_pkr "
#           "FROM orders GROUP BY item ORDER BY revenue_pkr DESC;",
#           conn,
#       )
#   st.dataframe(top_items_df, width="stretch", hide_index=True)

# TODO (Lab 4 - Task 3): Save `quality_report.json` to `data/cleaned/quality_report.json` in `store_etl.py`
# Hint (in store_etl.py):
#   import json
#   (db_path.parent / "quality_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
