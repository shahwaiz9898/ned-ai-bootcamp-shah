"""
NextWatch — Complete Reference App (Streamlit + SQLite + NumPy + Seaborn)
=========================================================================
Run:
  streamlit run instructor-solutions/week2/nextwatch_reference/app.py

Instructor Demo Flow (5 minutes on Saturday morning):
1. Click "Run ETL Pipeline" (or upload ratings_raw.csv) -> watch live cleaning steps into SQLite.
2. Slide "Min Votes (HAVING)" down to 1 -> watch 1-vote Student Short Film hijack #1.
3. Slide back to 50 -> watch The Dark Knight take #1 and sync the AI Recommender.
4. Pick another movie -> see instant NumPy cosine-similarity recommendations & 3 EDA charts.
"""

import json
import time
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from etl import DEFAULT_DB_PATH, DEFAULT_REPORT_PATH, RAW_DIR, run_etl
from queries import get_ranked_movies, get_unwatched_movies, get_year_trend
from recommender import recommend_movies

st.set_page_config(page_title="NextWatch — Movie ETL & AI Recommender", layout="wide")

# Header
st.title("NextWatch")
st.caption("Clean messy movie ratings, discover top-rated hits, and get instant movie recommendations.")

# =====================================================================
# SECTION 1: UPLOAD & PROCESS MOVIE RATINGS
# =====================================================================
with st.container(border=True):
    st.subheader("Upload & Process Movie Ratings")
    u_col1, u_col2 = st.columns([3, 1])
    with u_col1:
        uploaded_csv = st.file_uploader(
            "Upload messy ratings CSV (data/raw/ratings_raw.csv)",
            type=["csv"],
        )
    with u_col2:
        st.write("")
        st.write("")
        run_clicked = st.button(
            "Run ETL Pipeline",
            type="primary",
            use_container_width=True,
            disabled=(uploaded_csv is None),
        )

    if uploaded_csv is None:
        st.info("Upload `ratings_raw.csv` above and click **Run ETL Pipeline** to clean the data, build `movies.db`, and launch the recommender.")
        st.stop()

    if run_clicked:
        movies_raw = json.loads((RAW_DIR / "movies_raw.json").read_text(encoding="utf-8"))
        ratings_raw = pd.read_csv(uploaded_csv)
        with st.status("Running NextWatch ETL Pipeline...", expanded=True) as status:
            def step_logger(msg: str) -> None:
                st.write(msg)
                time.sleep(0.25)

            run_etl(movies_raw, ratings_raw, on_step=step_logger)
            st.session_state["etl_ready"] = True
            status.update(label="ETL Pipeline Complete! SQLite database refreshed.", state="complete", expanded=False)

    if not st.session_state.get("etl_ready"):
        st.info("File loaded! Click **Run ETL Pipeline** to clean the raw ratings and populate SQLite.")
        st.stop()

    report = json.loads(DEFAULT_REPORT_PATH.read_text(encoding="utf-8"))
    st.markdown(f"**Data Cleanup Summary** (`{report['raw_ratings']:,}` raw ratings -> `{report['clean_ratings']:,}` verified ratings)")
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Duplicate Votes Removed", report["duplicates_removed"], help="Kept latest timestamp per user + movie")
    a2.metric("Out-of-Range Ratings Dropped", report["invalid_ratings_dropped"], help="Outside [1.0, 5.0] schema rule")
    a3.metric("Messy Genre Tags Cleaned", report["genres_normalized"], help="' sci-fi ', 'SciFi', 'ACTION' standardized")
    a4.metric("Future Years Preserved", report["future_years_nulled"], help="Year 2099 set to NULL (zero silent loss)")

# =====================================================================
# SECTION 2: CATALOG EXPLORER (SQL FILTERED VIEW + KPIs)
# =====================================================================
with st.container(border=True):
    st.subheader("Top Rated Movies")
    f1, f2 = st.columns([1, 2])
    with f1:
        genre = st.selectbox("Genre", ["All", "Sci-Fi", "Action", "Drama", "Thriller", "Comedy"])
    with f2:
        min_votes = st.slider(
            "Minimum Reviews Required",
            min_value=1,
            max_value=260,
            value=50,
            help="Slide down to 1 to see how low-vote movies skew top rankings, or slide up for popular hits.",
        )

    ranked_df = get_ranked_movies(DEFAULT_DB_PATH, genre=genre, min_votes=min_votes)
    all_movies_df = get_ranked_movies(DEFAULT_DB_PATH, genre="All", min_votes=1)
    unwatched_df = get_unwatched_movies(DEFAULT_DB_PATH)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Movies Matching Filter", len(ranked_df))
    if not ranked_df.empty:
        top_row = ranked_df.iloc[0]
        trap_note = f"Low confidence ({int(top_row['vote_count'])} votes)" if top_row["vote_count"] < 10 else f"Reliable ({int(top_row['vote_count'])} votes)"
        k2.metric("#1 Top Rated Movie", top_row["title"], delta=trap_note, delta_color="inverse" if top_row["vote_count"] < 10 else "normal")
        k3.metric("Average Rating", f"{ranked_df['avg_rating'].mean():.2f} ★")
        k4.metric("Total Verified Reviews", f"{int(ranked_df['vote_count'].sum()):,}")
    else:
        k2.metric("#1 Top Rated Movie", "None")
        k3.metric("Average Rating", "N/A")
        k4.metric("Total Verified Reviews", "0")

# =====================================================================
# SECTION 3: RECOMMENDED FOR YOU (SYNCED TO #1 TOP RATED MOVIE)
# =====================================================================
with st.container(border=True):
    st.subheader("Recommended For You")
    clean_pool = all_movies_df[all_movies_df["vote_count"] >= 20].reset_index(drop=True)
    default_title = None
    if not ranked_df.empty:
        reliable_in_view = ranked_df[ranked_df["vote_count"] >= 20]
        if not reliable_in_view.empty:
            default_title = reliable_in_view.iloc[0]["title"]

    titles = clean_pool["title"].tolist()
    default_idx = titles.index(default_title) if default_title in titles else 0
    selected_title = st.selectbox("Because you watched:", titles, index=default_idx)

    recs = recommend_movies(clean_pool, selected_title, top_n=4)
    if not recs.empty:
        rec_cols = st.columns(len(recs))
        for idx, (_, r) in enumerate(recs.iterrows()):
            with rec_cols[idx]:
                yr = int(r["release_year"]) if pd.notna(r["release_year"]) else "N/A"
                st.metric(label=r["title"], value=f"{r['match_pct']:.0f}% match", delta=f"★ {r['avg_rating']:.2f}")
                st.progress(min(max(float(r["match_pct"]) / 100.0, 0.0), 1.0))
                st.caption(f"{r['genre']} · {yr} · {int(r['vote_count'])} votes")

# =====================================================================
# SECTION 4: 3 CLEAN EDA CHARTS (BAR, SCATTER, LINE) + FINDINGS
# =====================================================================
st.subheader("Catalog Analytics & Trends")
sns.set_theme(style="whitegrid")
c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("**Top 5 Highest Rated Movies**")
    if not ranked_df.empty:
        top5 = ranked_df.head(5).iloc[::-1]
        colors = ["#f59e0b" if v < 10 else "#6366f1" for v in top5["vote_count"]]
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        bars = ax.barh(top5["title"], top5["avg_rating"], color=colors, height=0.45)
        ax.set_xlim(0, 6.2)
        ax.set_xlabel("Average Rating (out of 5.0)")
        ax.set_title(f"Top Rated (Min {min_votes} Reviews)")
        for bar, (_, row) in zip(bars, top5.iterrows()):
            ax.text(
                bar.get_width() + 0.08,
                bar.get_y() + bar.get_height() / 2,
                f"{row['avg_rating']:.2f} ({int(row['vote_count'])})",
                va="center",
                fontsize=8.5,
            )
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("Lower Minimum Reviews to see top movies.")

with c2:
    st.markdown("**Review Count vs Rating**")
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    traps = all_movies_df[all_movies_df["vote_count"] < 10]
    hits = all_movies_df[all_movies_df["vote_count"] >= 10]
    ax.scatter(hits["vote_count"], hits["avg_rating"], color="#3b82f6", s=55, label="Reliable (10+ reviews)")
    ax.scatter(traps["vote_count"], traps["avg_rating"], color="#f59e0b", s=80, label="Low-Review Outlier (<10)")
    ax.axvline(min_votes, color="#ef4444", linestyle="--", linewidth=1.8, label=f"Cutoff ({min_votes} reviews)")
    ax.set_xlabel("Number of Reviews")
    ax.set_ylabel("Average Rating")
    ax.set_ylim(3.8, 5.15)
    ax.set_title("Rating Reliability by Review Volume")
    ax.legend(fontsize=8)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with c3:
    st.markdown("**Rating Trend by Release Year**")
    trend_df = get_year_trend(DEFAULT_DB_PATH)
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    sns.lineplot(data=trend_df, x="release_year", y="avg_rating", marker="o", linewidth=2.5, color="#10b981", ax=ax)
    ax.set_ylim(3.8, 5.1)
    ax.set_xlabel("Release Year")
    ax.set_ylabel("Average Rating")
    ax.set_title("Rating Trend Across Release Years")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with st.expander(f"Key Findings & Unwatched Catalog ({len(unwatched_df)} movies with 0 reviews)", expanded=True):
    st.markdown(
        f"""
1. **Naive averages break ranking:** Setting `HAVING COUNT(*) >= 1` puts a 1-vote movie (`Student Short Film`, 5.00 ★) ahead of `The Dark Knight` (4.85 ★ across 260 votes).
2. **ETL prevents silent distortion:** Cleaning removed **{report['duplicates_removed']} duplicate votes** and **{report['invalid_ratings_dropped']} out-of-range ratings**, while preserving **{report['future_years_nulled']} movies** with invalid year `2099` as `NULL`.
3. **Cold-start catalog gap (`LEFT JOIN`):** Found **{len(unwatched_df)} unwatched movies** with zero ratings (`{', '.join(unwatched_df['title'].tolist())}`) that rely on genre/feature vectors until users rate them.
        """
    )
