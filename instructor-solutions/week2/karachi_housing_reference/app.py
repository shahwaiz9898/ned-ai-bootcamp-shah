"""
Week 2 Bonus Portfolio Example: Karachi Housing Finder (Streamlit)
==================================================================
Run: streamlit run week2/day2/04_karachi_housing_example/app.py

REAL-WORLD PROBLEM STATEMENT:
- A Karachi property portal receives messy housing listings with inconsistent neighborhood
  names (" dha phase 6 ", "DHA-6", "gulshan"), duplicate listings, and typo prices (-2.5 Cr,
  999 Cr). Homebuyers want to pick their preferred bedrooms, sq ft, and budget and instantly
  see the closest matching homes, plus honest neighborhood price charts.

Clean separation of concerns:
- UI lives here (04_karachi_housing_example/app.py)
- Pure Pandas + NumPy + SQLite logic lives in 04_karachi_housing_example/housing_service.py
"""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from housing_service import (
    find_similar_homes,
    query_all_listings,
    query_area_summary,
    query_empty_areas,
    run_housing_etl,
)

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
DB_PATH = BASE_DIR / "data" / "cleaned" / "karachi_housing.db"

st.set_page_config(page_title="Karachi Housing Finder", layout="wide")
st.title("Karachi Housing Finder (Week 2 Portfolio Blueprint)")
st.caption(
    "Scenario: Clean 23 messy Karachi property listings into SQLite (20 clean homes), "
    "find the closest matches by Bedrooms + Sq Ft + Budget, and explore honest neighborhood charts."
)

# Load untouched raw files and run our repeatable ETL automatically on first load (or on button click)
areas_raw_df = pd.read_csv(RAW_DIR / "areas.csv")
listings_raw_df = pd.read_csv(RAW_DIR / "listings_raw.csv")

if "housing_report" not in st.session_state or not DB_PATH.exists():
    _, initial_report = run_housing_etl(areas_raw_df, listings_raw_df, DB_PATH)
    st.session_state["housing_report"] = initial_report

report = st.session_state["housing_report"]
listings_df = query_all_listings(DB_PATH)

# Top KPI summary bar showing the ETL result at a glance
col1, col2, col3, col4 = st.columns(4)
col1.metric("Raw Listings", report["raw_listings"])
col2.metric("Duplicates Removed", report["duplicates_removed"])
col3.metric("Bad / Outlier Prices Dropped", report["negative_prices_dropped"] + report["outlier_prices_dropped"])
col4.metric("Clean Karachi Homes", report["clean_listings"])

st.divider()

# Stateful navigation bar (never resets view on filter changes!)
active_view = st.radio(
    "Select View:",
    options=[
        "1. Find Similar Homes (Matcher)",
        "2. Neighborhood SQL Explorer",
        "3. Honest EDA Charts",
        "4. Raw vs Clean ETL Audit",
    ],
    horizontal=True,
    key="housing_view",
)

if active_view == "1. Find Similar Homes (Matcher)":
    st.subheader("Pick Your Ideal Home Specs")
    st.caption(
        "Uses min-max scaling (`0..1`) + Euclidean distance (`np.linalg.norm(a - b)`) "
        "so actual size & budget match accurately."
    )

    # Interactive buyer controls (bedrooms, square feet, budget in Crores, optional area filter)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        target_bedrooms = st.radio("Bedrooms", options=[2, 3, 4, 5], index=1, horizontal=True, key="bed_choice")
    with c2:
        target_sqft = st.slider("Area (Sq Ft)", min_value=900, max_value=4500, value=1800, step=100, key="sqft_choice")
    with c3:
        target_price = st.slider(
            "Target Budget (PKR Crore)", min_value=1.0, max_value=12.0, value=3.8, step=0.2, key="price_choice"
        )
    with c4:
        area_options = ["All Areas"] + sorted(listings_df["area_name"].unique().tolist())
        selected_area = st.selectbox("Area Filter (optional)", area_options, key="area_filter")

    candidate_df = listings_df if selected_area == "All Areas" else listings_df[listings_df["area_name"] == selected_area]
    matches_df = find_similar_homes(
        candidate_df,
        target_bedrooms=target_bedrooms,
        target_sqft=target_sqft,
        target_price_crore=target_price,
        top_n=5,
    )

    st.subheader(f"Top {len(matches_df)} Matching Homes for {target_bedrooms} Bed · {target_sqft:,} Sq Ft · PKR {target_price:.1f} Cr")

    # Show Top 3 as crisp visual cards
    card_cols = st.columns(min(3, len(matches_df)))
    for idx, (_, row) in enumerate(matches_df.head(3).iterrows()):
        with card_cols[idx]:
            st.metric(
                label=f"{row['area_name']} · {row['bedrooms']} Bed",
                value=f"{row['match_pct']:.1f}% match",
                delta=f"PKR {row['price_crore']:.1f} Cr · {int(row['sqft']):,} sq ft",
            )
            st.caption(row["title"])

    # Full comparison table
    display_cols = ["listing_id", "title", "area_name", "bedrooms", "baths", "sqft", "price_crore", "match_pct"]
    display_df = matches_df[display_cols].rename(columns={
        "listing_id": "ID",
        "title": "Listing",
        "area_name": "Neighborhood",
        "bedrooms": "Beds",
        "baths": "Baths",
        "sqft": "Sq Ft",
        "price_crore": "Price (Cr)",
        "match_pct": "Match %",
    })
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Sq Ft": st.column_config.NumberColumn("Sq Ft", format="localized"),
            "Price (Cr)": st.column_config.NumberColumn("Price (Cr)", format="PKR %.1f Cr"),
            "Match %": st.column_config.ProgressColumn("Match %", format="%.1f%%", min_value=0, max_value=100),
        },
    )

elif active_view == "2. Neighborhood SQL Explorer":
    st.subheader("SQLite Joins & `HAVING` (`karachi_housing.db`)")
    min_listings = st.radio(
        "Minimum Listings per Neighborhood (`HAVING COUNT(l.listing_id) >= ?`)",
        options=[1, 3, 4],
        index=0,
        horizontal=True,
        key="min_listings_having",
    )
    area_stats_df = query_area_summary(DB_PATH, min_listings=min_listings)
    st.markdown("**`INNER JOIN` + `GROUP BY` + `HAVING` (Active Neighborhoods):**")
    st.dataframe(area_stats_df, use_container_width=True, hide_index=True)

    empty_areas_df = query_empty_areas(DB_PATH)
    st.markdown("**`LEFT JOIN` + `WHERE l.listing_id IS NULL` (Neighborhoods With ZERO Listings):**")
    st.dataframe(empty_areas_df, use_container_width=True, hide_index=True)

elif active_view == "3. Honest EDA Charts":
    st.subheader("Karachi Housing Market Charts")
    sns.set_theme(style="whitegrid")

    # Top row: 2 honest 0-based Bar Charts (by Neighborhood and by Bedrooms)
    bar1_col, bar2_col = st.columns(2)

    with bar1_col:
        st.markdown("**1. Bar Chart: Typical Price by Neighborhood**")
        median_by_area = (
            listings_df.groupby("area_name", as_index=False)["price_crore"]
            .median()
            .sort_values("price_crore", ascending=False)
        )
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(
            data=median_by_area,
            x="area_name",
            y="price_crore",
            hue="area_name",
            legend=False,
            ax=ax,
            palette="viridis",
        )
        # Print exact PKR Crore value on top of every bar so it is effortless to read
        for container in ax.containers:
            ax.bar_label(container, fmt="%.1f Cr", padding=3, fontsize=9)
        ax.set_title("Median Home Price by Neighborhood")
        ax.set_xlabel("Neighborhood")
        ax.set_ylabel("Median Price (PKR Crore)")
        ax.set_ylim(0, median_by_area["price_crore"].max() * 1.2)
        ax.tick_params(axis="x", rotation=20)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.info(
            "**How to read:** Each bar is the typical (median) price of a home in that neighborhood. "
            "Taller bar = pricier area. The y-axis starts at `0` so bar heights are honest."
        )

    with bar2_col:
        st.markdown("**2. Bar Chart: Typical Price by Bedrooms**")
        median_by_bed = (
            listings_df.groupby("bedrooms", as_index=False)["price_crore"]
            .median()
            .sort_values("bedrooms", ascending=True)
        )
        median_by_bed["bed_label"] = median_by_bed["bedrooms"].astype(str) + " Bed"
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(
            data=median_by_bed,
            x="bed_label",
            y="price_crore",
            hue="bed_label",
            legend=False,
            ax=ax,
            palette="crest",
        )
        for container in ax.containers:
            ax.bar_label(container, fmt="%.1f Cr", padding=3, fontsize=9)
        ax.set_title("Median Home Price by Number of Bedrooms")
        ax.set_xlabel("Home Size")
        ax.set_ylabel("Median Price (PKR Crore)")
        ax.set_ylim(0, median_by_bed["price_crore"].max() * 1.2)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.info(
            "**How to read:** Each bar shows the typical (median) price for a 2, 3, 4, or 5 bedroom home "
            "across Karachi. Compare how much the price jumps as you add each bedroom."
        )

    # Bottom row: Clean Scatter Plot (1 dot = 1 home, no cluttered dot-size legend!)
    st.markdown("**3. Scatter Plot: Home Size (Sq Ft) vs Price (PKR Crore)**")
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.scatterplot(
        data=listings_df,
        x="sqft",
        y="price_crore",
        hue="area_name",
        s=110,
        alpha=0.9,
        ax=ax,
    )
    ax.set_title("Does a Bigger Home Always Cost More? (1 Dot = 1 Home)")
    ax.set_xlabel("Home Size (Sq Ft)  ->  further right = bigger home")
    ax.set_ylabel("Price (PKR Crore)  ->  higher up = pricier home")
    ax.legend(title="Neighborhood", loc="upper left")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.info(
        "**How to read:** Every dot is **one single home**. Move right = bigger home (more Sq Ft); "
        "move up = higher price; color = Neighborhood. Notice how blue/orange dots (DHA/Clifton) sit "
        "higher than purple/red dots (North Nazimabad/Gulshan) even at the **same Sq Ft** — proving location drives price!"
    )

else:
    st.subheader("Raw vs Clean ETL Audit (`data/raw/` untouched)")
    if st.button("Re-Run Repeatable ETL Pipeline", type="primary"):
        _, fresh_report = run_housing_etl(areas_raw_df, listings_raw_df, DB_PATH)
        st.session_state["housing_report"] = fresh_report
        st.success("ETL re-ran cleanly! Row counts remain identical (20 clean homes).")

    left_col, right_col = st.columns([2, 1])
    with left_col:
        st.markdown("**Raw Listings (`listings_raw.csv` — spot duplicate `H101`, `-2.5`, `999.0`, messy areas)**")
        st.dataframe(listings_raw_df, use_container_width=True, hide_index=True)
    with right_col:
        st.markdown("**`quality_report.json`**")
        st.json(report)
        st.caption("Notice `missing_year_built_kept: 4` — blank optional years were preserved (no silent data loss!).")
