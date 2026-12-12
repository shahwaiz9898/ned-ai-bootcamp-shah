"""
Week 2, Day 1 — Class 1 Web App: Smart Phone Finder (Streamlit)
===============================================================
Run: streamlit run week2/day1/02_pandas/web/app.py

Clean separation of concerns:
- UI lives here (02_pandas/web/app.py)
- NumPy/Pandas similarity logic lives in 02_pandas/web/phone_finder.py
"""

import time
from pathlib import Path

import pandas as pd
import streamlit as st

from phone_finder import find_similar_phones

# Path to brands.json (one folder up from web/, inside data/)
BRANDS_PATH = Path(__file__).parent.parent / "data" / "brands.json"

st.set_page_config(page_title="Smart Phone Finder", layout="wide")
st.title("Smart Phone Finder (NumPy Cosine Similarity)")
st.caption("Mini Application: Upload a phones CSV catalog and find the closest alternative phones.")

uploaded = st.file_uploader("Upload phones CSV (e.g., 02_pandas/data/phones_raw.csv)", type=["csv"])
if uploaded is None:
    st.info("Upload `phones_raw.csv` above to launch the Smart Phone Finder.")
    st.stop()

with st.status("Loading catalog...", expanded=True) as status:
    st.write("Parsing CSV into a Pandas DataFrame...")
    time.sleep(0.3)
    df = pd.read_csv(uploaded)
    st.write(f"Loaded {len(df)} phones x {len(df.columns)} columns.")
    status.update(label="Catalog ready!", state="complete", expanded=False)

# ---------------------------------------------------------------
# TASK 1: Data Quality Check (run BEFORE cleaning, so problems are visible)
# ---------------------------------------------------------------
with st.expander("📊 Data Quality Check", expanded=True):
    q1, q2 = st.columns(2)

    # df.shape = (rows, columns)
    q1.metric("Rows", df.shape[0])
    q2.metric("Columns", df.shape[1])

    # df.isna().sum() counts empty cells per column; keep only columns with at least 1 missing
    missing = df.isna().sum()
    missing = missing[missing > 0]
    if missing.empty:
        st.success("No missing values.")
    else:
        st.warning("Missing values found:")
        st.dataframe(missing.rename("missing_count"), width="content")
        # Show WHICH rows have an empty cell
        st.dataframe(df[df.isna().any(axis=1)][["model", "brand"] + missing.index.tolist()], hide_index=True)

    # A brand with extra spaces looks different from the stripped version (" Samsung " != "Samsung")
    brands_with_spaces = [b for b in df["brand"].astype(str).unique() if b != b.strip()]
    if brands_with_spaces:
        st.warning(f"Brands with extra spaces: {[repr(b) for b in brands_with_spaces]} (cleaned automatically below)")

# Clean the brand column ONCE so the filter and merge below work correctly
df["brand"] = df["brand"].astype(str).str.strip()

col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
with col1:
    selected_phone = st.selectbox("Pick a phone you like:", df["model"].tolist())
with col2:
    top_n = st.slider("Number of matches", min_value=1, max_value=8, value=3)
with col3:
    max_budget = st.number_input("Max budget (PKR, 0 = any)", min_value=0, value=0, step=10000)
with col4:
    # TASK 3: Brand dropdown ("All" + every brand in the file, sorted A-Z)
    brand_options = ["All"] + sorted(df["brand"].unique().tolist())
    selected_brand = st.selectbox("Brand", brand_options)

chosen = df[df["model"] == selected_phone].iloc[0]
st.info(
    f"**Selected:** {chosen['model']} ({str(chosen['brand']).strip()}) · "
    f"PKR {chosen['price_pkr']:,} · {chosen['ram_gb']} GB RAM · "
    f"{chosen['storage_gb']} GB Storage · {chosen['battery_mah']:,} mAh · {chosen['camera_mp']} MP Camera"
)

similar = find_similar_phones(df, selected_phone, top_n=len(df))
if max_budget > 0:
    similar = similar[similar["price_pkr"] <= max_budget]
# TASK 3: keep only the chosen brand (skip when "All")
if selected_brand != "All":
    similar = similar[similar["brand"] == selected_brand]
similar = similar.head(top_n)

# TASK 2: Derived column -> price in US dollars
similar["price_usd"] = (similar["price_pkr"] / 280).round(0).astype(int)

# TASK 4 (Bonus): merge warranty info from brands.json (like a SQL LEFT JOIN on "brand")
brands = pd.read_json(BRANDS_PATH)
brands["brand"] = brands["brand"].str.strip()
similar = pd.merge(similar, brands[["brand", "official_pta_warranty"]], on="brand", how="left")
similar["official_pta_warranty"] = similar["official_pta_warranty"].map({True: "✅ Yes", False: "❌ No"}).fillna("Unknown")

st.subheader(f"Top {len(similar)} Closest Alternatives")
if similar.empty:
    st.warning("No phones match your budget/brand filters. Change the brand or increase the budget.")
else:
    cols = st.columns(min(len(similar), 3))
    for i, (_, row) in enumerate(similar.iterrows()):
        with cols[i % len(cols)]:
            st.metric(
                label=f"{row['model']} ({str(row['brand']).strip()})",
                value=f"{row['match_pct']:.1f}% match",
                delta=f"PKR {row['price_pkr']:,}",
            )
            st.progress(min(max(float(row["match_pct"]) / 100.0, 0.0), 1.0))
            st.caption(f"{row['ram_gb']} GB RAM · {row['storage_gb']} GB · {row['battery_mah']:,} mAh · {row['camera_mp']} MP")

    with st.expander("View Full Comparison Table", expanded=True):
        display_df = similar[["model", "brand", "price_pkr", "price_usd", "ram_gb", "storage_gb", "battery_mah", "camera_mp", "official_pta_warranty", "match_pct"]].copy()
        display_df = display_df.rename(columns={
            "model": "Phone Model",
            "brand": "Brand",
            "price_pkr": "Price (PKR)",
            "price_usd": "Price (USD)",
            "official_pta_warranty": "Official PTA Warranty",
            "ram_gb": "RAM",
            "storage_gb": "Storage",
            "battery_mah": "Battery (mAh)",
            "camera_mp": "Camera",
            "match_pct": "Similarity Match",
        })
        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True,
            column_config={
                "Price (PKR)": st.column_config.NumberColumn("Price (PKR)", format="localized"),
                "Price (USD)": st.column_config.NumberColumn("Price (USD)", format="$%d"),
                "RAM": st.column_config.NumberColumn("RAM", format="%d GB"),
                "Storage": st.column_config.NumberColumn("Storage", format="%d GB"),
                "Battery (mAh)": st.column_config.NumberColumn("Battery (mAh)", format="localized"),
                "Camera": st.column_config.NumberColumn("Camera", format="%d MP"),
                "Similarity Match": st.column_config.ProgressColumn("Similarity Match", format="%.1f%%", min_value=0, max_value=100),
            },
        )

st.divider()
with st.expander("Lab 1 Exercise: Features to Add to This App", expanded=False):
    st.markdown(
        """
1. **Data Quality Check:** Add a small summary showing `df.shape` and missing values (`df.isna().sum()`) so users spot the missing rating on `Infinix Zero 30` and the extra whitespace in `" Samsung "`.
2. **Derived Column (`Price (USD)`):** Compute `price_usd = (price_pkr / 280).round(0).astype(int)` and show it in the comparison table.
3. **Brand Filter:** Add a Brand dropdown (`All`, `Samsung`, `Apple`, `Xiaomi`, ...) to filter the recommended alternatives.
4. **Bonus (JSON Merge):** Load `02_pandas/data/brands.json`, strip whitespace from `brand`, and show `Official PTA Warranty` in the table.
        """
    )
