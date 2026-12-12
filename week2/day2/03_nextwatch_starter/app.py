"""
NextWatch Starter — Step 4: Streamlit UI
=========================================
Run: streamlit run week2/day2/03_nextwatch_starter/app.py

Once you implement etl.py, queries.py, and recommender.py, this Streamlit UI
connects them into a working interactive app. Then add your 3 charts and 3
evidence-based findings below!
"""

import json
import time
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from etl import DEFAULT_DB_PATH, DEFAULT_REPORT_PATH, RAW_DIR, run_etl
from queries import get_ranked_movies, get_unwatched_movies, get_year_trend
from recommender import recommend_movies

st.set_page_config(page_title="NextWatch — Student Sprint", layout="wide")
st.title("NextWatch")
st.caption("End-to-End Movie ETL Pipeline, SQLite Analytics & AI Recommender")

with st.container(border=True):
    st.subheader("1. Upload & Run ETL Pipeline")
    uploaded_csv = st.file_uploader("Upload messy ratings CSV (data/raw/ratings_raw.csv)", type=["csv"])
    if st.button("Run ETL Pipeline", type="primary"):
        movies_raw = json.loads((RAW_DIR / "movies_raw.json").read_text(encoding="utf-8"))
        ratings_raw = pd.read_csv(uploaded_csv) if uploaded_csv is not None else pd.read_csv(RAW_DIR / "ratings_raw.csv")
        try:
            with st.status("Running ETL Pipeline...", expanded=True) as status:
                report = run_etl(movies_raw, ratings_raw, on_step=lambda m: (st.write(m), time.sleep(0.2)))
                status.update(label="ETL Complete!", state="complete", expanded=False)
            st.success(f"Cleaned {report['raw_ratings']:,} -> {report['clean_ratings']:,} ratings!")
        except NotImplementedError as err:
            st.warning(str(err))

if not DEFAULT_DB_PATH.exists():
    st.info("Implement `etl.py` and click **Run ETL Pipeline** above to populate `data/cleaned/movies.db`.")
    st.stop()

st.subheader("2. Catalog Explorer & AI Recommender")
genre = st.selectbox("Genre Filter", ["All", "Sci-Fi", "Action", "Drama", "Thriller", "Comedy"])
min_votes = st.slider("Min Votes (SQL HAVING COUNT(*) >=)", 1, 200, 50)

try:
    ranked_df = get_ranked_movies(DEFAULT_DB_PATH, genre=genre, min_votes=min_votes)
    st.dataframe(ranked_df[["title", "genre", "release_year", "avg_rating", "vote_count"]], use_container_width=True, hide_index=True)

    # TODO (Class 5): Wire recommend_movies(), 3 Matplotlib/Seaborn charts (Bar, Scatter, Line),
    # and 3 evidence-based findings citing exact numbers!
    st.info("Next TODO: Wire `recommend_movies()`, 3 charts (Bar, Scatter, Line), and 3 written findings.")
except NotImplementedError as err:
    st.warning(str(err))
