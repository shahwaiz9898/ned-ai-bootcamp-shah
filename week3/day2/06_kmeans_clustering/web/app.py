"""
Week 3, Day 2, Chapter 6 Web App: Shopper Segmenter (K-Means Streamlit)
=======================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run from repo root:
  streamlit run week3/day2/06_kmeans_clustering/web/app.py

WHAT THIS APP SHOWS:
- Upload `shoppers.csv` (15 shoppers: monthly_spend_pkr, orders_90d; NO answer column y!).
- Slide `k` (2 to 5 groups) to watch K-Means regroup shoppers live on a scatter chart.
- Read each group's average spending and order count in original PKR/order units.
- Test any brand-new shopper to see which group they land in.
"""

import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ["monthly_spend_pkr", "orders_90d"]
RANDOM_STATE = 42

st.set_page_config(page_title="Shopper Segmenter (K-Means)", layout="wide")
st.title("Shopper Segmenter (Unsupervised K-Means Clustering)")
st.caption("Upload shoppers.csv (no answer column y) -> scale -> choose k -> inspect groups & assign a new shopper.")


def fit_clusters(df: pd.DataFrame, k: int):
    """Scale features + fit K-Means with k groups inside one Pipeline."""
    # n_init="auto" lets scikit-learn pick its default number of random starting retries:
    pipe = Pipeline([
        ("scale", StandardScaler()),
        ("kmeans", KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init="auto")),
    ])
    grouped = df.copy()
    grouped["group"] = [f"Group {g}" for g in pipe.fit_predict(df[FEATURES])]

    summary = grouped.groupby("group")[FEATURES].mean().round(0).reset_index()
    summary["shopper_count"] = grouped.groupby("group").size().values
    return grouped, pipe, summary


uploaded = st.file_uploader(
    "Upload shoppers.csv (columns: monthly_spend_pkr, orders_90d)",
    type=["csv"],
)
if uploaded is None:
    st.info(
        "Upload `week3/day2/06_kmeans_clustering/data/shoppers.csv` above "
        "to group shoppers with K-Means, explore different values of k, and test a new shopper."
    )
    st.stop()

df = pd.read_csv(uploaded)
missing_cols = [col for col in FEATURES if col not in df.columns]
if missing_cols:
    st.error(
        f"`{uploaded.name}` is missing required columns: `{missing_cols}`.\n\n"
        f"Expected columns: `{FEATURES}` (upload `shoppers.csv`).\n\n"
        f"Found columns: `{df.columns.tolist()}`"
    )
    st.stop()

k = st.slider("Number of shopper groups (k)", min_value=2, max_value=5, value=3, step=1)
grouped_df, pipe, summary_df = fit_clusters(df, k)

st.info(
    f"Source: `{uploaded.name}` | **{len(df)} shoppers** grouped into **k = {k}** buckets "
    f"using `StandardScaler` + `KMeans`. Remember: group numbers are arbitrary labels, not rankings."
)

col_chart, col_table = st.columns([3, 2])
with col_chart:
    st.subheader("Shopper Clusters (Original Units)")
    st.scatter_chart(grouped_df, x="monthly_spend_pkr", y="orders_90d", color="group")
with col_table:
    st.subheader("Group Averages (PKR & Orders)")
    st.dataframe(summary_df, width="stretch", hide_index=True)

st.divider()
st.subheader("Assign a Brand-New Shopper")
c1, c2 = st.columns(2)
with c1:
    new_spend = st.slider("Monthly spend (PKR)", 1000, 40000, 13000, 500)
with c2:
    new_orders = st.slider("Orders in last 90 days", 1, 20, 14, 1)

new_shopper = pd.DataFrame([{"monthly_spend_pkr": new_spend, "orders_90d": new_orders}])
assigned_group = int(pipe.predict(new_shopper)[0])
st.metric("Assigned Segment", f"Group {assigned_group}")

with st.expander("View All Shoppers With Assigned Group"):
    st.dataframe(grouped_df, width="stretch", hide_index=True)
