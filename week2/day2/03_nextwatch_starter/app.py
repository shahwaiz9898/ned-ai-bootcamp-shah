"""
NextWatch Starter — Step 4: Streamlit UI (dark streaming-style theme)
=====================================================================
Run: streamlit run week2/day2/03_nextwatch_starter/app.py

Connects etl.py, queries.py, and recommender.py into one interactive app:
- Data pipeline (ETL) with upload + live status
- Featured movie banner + movie "cards" in rows
- Genre filter + Min Votes slider (SQL HAVING)
- "More Like This" recommender (NumPy cosine similarity)
- 3 charts (Bar, Scatter, Line) + 3 evidence-based findings
"""

import html
import json
import time

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from etl import DEFAULT_DB_PATH, DEFAULT_REPORT_PATH, RAW_DIR, run_etl
from queries import get_ranked_movies, get_unwatched_movies, get_year_trend
from recommender import recommend_movies

st.set_page_config(page_title="NextWatch", page_icon="🎬", layout="wide")

# =============================================================================
# THEME: dark background, crimson accent, movie cards (pure CSS, no images)
# =============================================================================
ACCENT = "#e11d48"  # NextWatch crimson
BG = "#0b0b10"

# Each genre gets its own "poster" gradient so cards look different without needing images
GENRE_GRADIENTS = {
    "Sci-Fi": "linear-gradient(135deg, #1e3a8a 0%, #7c3aed 100%)",
    "Action": "linear-gradient(135deg, #7f1d1d 0%, #ea580c 100%)",
    "Drama": "linear-gradient(135deg, #3f3f46 0%, #a16207 100%)",
    "Thriller": "linear-gradient(135deg, #111827 0%, #065f46 100%)",
    "Comedy": "linear-gradient(135deg, #be185d 0%, #f59e0b 100%)",
}
DEFAULT_GRADIENT = "linear-gradient(135deg, #27272a 0%, #52525b 100%)"
GENRE_ICONS = {"Sci-Fi": "🚀", "Action": "💥", "Drama": "🎭", "Thriller": "🔪", "Comedy": "😂"}

st.markdown(
    f"""
<style>
.stApp {{ background: {BG}; color: #e5e5e5; }}
[data-testid="stHeader"] {{ background: transparent; }}

/* Text: only OUR text areas are recolored (not every div/span, which broke widget menus) */
h1, h2, h3, h4,
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] {{ color: #e5e5e5; }}
[data-testid="stCaptionContainer"] {{ color: #a1a1aa; }}

/* Dropdown (selectbox): dark box + readable text */
[data-baseweb="select"] > div {{ background: #18181b; border-color: #3f3f46; }}
[data-baseweb="select"] div, [data-baseweb="select"] span, [data-baseweb="select"] input {{ color: #f4f4f5; }}
[data-baseweb="select"] svg {{ fill: #a1a1aa; }}

/* Dropdown OPEN menu (it pops up outside the app, so it is styled separately) */
[data-baseweb="popover"] > div, [data-baseweb="popover"] ul, [data-baseweb="menu"], ul[role="listbox"] {{
    background: #18181b !important;
}}
li[role="option"] {{ color: #f4f4f5 !important; background: #18181b !important; }}
li[role="option"]:hover, li[role="option"][aria-selected="true"] {{ background: #27272a !important; }}

/* Expander + file uploader on dark background */
[data-testid="stExpander"] details {{ background: #111116; border: 1px solid #27272a; border-radius: 10px; }}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary:hover,
[data-testid="stExpander"] details[open] > summary {{ background: #111116 !important; color: #f4f4f5 !important; }}
[data-testid="stExpander"] summary p, [data-testid="stExpander"] summary span {{ color: #f4f4f5 !important; }}
[data-testid="stExpander"] summary svg {{ fill: #f4f4f5; color: #f4f4f5; }}
[data-testid="stFileUploaderDropzone"] button {{
    background: #27272a !important; color: #f4f4f5 !important; border: 1px solid #3f3f46 !important;
}}
[data-testid="stFileUploaderDropzone"] button:hover {{ border-color: {ACCENT} !important; color: #fff !important; }}
[data-testid="stFileUploaderDropzone"] button * {{ color: inherit !important; }}
[data-testid="stFileUploaderDropzone"] {{ background: #18181b; border: 1px dashed #3f3f46; }}
[data-testid="stFileUploaderDropzone"] span, [data-testid="stFileUploaderDropzone"] small {{ color: #d4d4d8; }}

/* Selectbox: force the closed box dark (Streamlit's default is white) */
[data-testid="stSelectbox"] [data-baseweb="select"] > div {{
    background: #18181b !important; border: 1px solid #3f3f46 !important; color: #f4f4f5 !important;
}}
[data-testid="stSelectbox"] [data-baseweb="select"] * {{ color: #f4f4f5 !important; }}
[data-testid="stSelectbox"] svg {{ fill: #a1a1aa !important; color: #a1a1aa !important; }}
[data-testid="stSelectboxVirtualDropdown"], [data-testid="stSelectboxVirtualDropdown"] * {{
    background: #18181b !important; color: #f4f4f5 !important;
}}
[data-testid="stSelectboxVirtualDropdown"] li:hover,
[data-testid="stSelectboxVirtualDropdown"] [aria-selected="true"] {{ background: #27272a !important; }}

/* Slider: show the chosen number and min/max in light text */
[data-testid="stSliderThumbValue"], [data-testid="stSliderTickBar"],
[data-testid="stSliderTickBar"] * {{ color: #f4f4f5 !important; }}

/* Alerts (info / warning / success / error): dark box, light text, colored left bar */
[data-testid="stAlertContainer"] {{
    background: #18181b !important; border: 1px solid #27272a !important;
    border-left: 4px solid {ACCENT} !important; color: #f4f4f5 !important;
}}
[data-testid="stAlertContainer"] p, [data-testid="stAlertContent"],
[data-testid="stAlertContent"] * {{ color: #f4f4f5 !important; }}
[data-testid="stAlertContent"] code {{ background: #27272a !important; color: #fda4af !important; }}

/* Top bar with the NextWatch wordmark */
.nw-topbar {{ display: flex; align-items: baseline; gap: 18px; margin-bottom: 8px; }}
.nw-logo {{ font-size: 40px; font-weight: 900; letter-spacing: 2px; color: {ACCENT}; }}
.nw-tagline {{ color: #a1a1aa; font-size: 14px; }}

/* Big featured banner */
.nw-hero {{
    border-radius: 14px; padding: 42px 40px; margin: 10px 0 26px 0; min-height: 230px;
    display: flex; flex-direction: column; justify-content: flex-end;
    box-shadow: inset 0 -140px 120px -40px rgba(0,0,0,0.85);
}}
.nw-hero-badge {{ color: {ACCENT}; font-weight: 800; letter-spacing: 3px; font-size: 13px; }}
.nw-hero-title {{ font-size: 48px; font-weight: 900; margin: 4px 0 8px 0; color: #fff; }}
.nw-hero-meta {{ font-size: 16px; color: #e4e4e7; }}
.nw-pill {{ background: rgba(255,255,255,0.15); padding: 3px 10px; border-radius: 999px; margin-right: 8px; }}

/* Rows of movie cards that scroll sideways */
.nw-row-title {{ font-size: 22px; font-weight: 800; margin: 22px 0 10px 0; color: #fff; }}
.nw-row {{ display: flex; gap: 14px; overflow-x: auto; padding: 6px 2px 16px 2px; }}
.nw-card {{
    flex: 0 0 190px; height: 270px; border-radius: 10px; padding: 14px; position: relative;
    display: flex; flex-direction: column; justify-content: flex-end;
    box-shadow: inset 0 -110px 80px -30px rgba(0,0,0,0.9);
    transition: transform 0.2s ease;
}}
.nw-card:hover {{ transform: scale(1.06); z-index: 2; }}
.nw-card-icon {{ position: absolute; top: 12px; left: 14px; font-size: 30px; }}
.nw-rank {{ position: absolute; top: 4px; right: 12px; font-size: 54px; font-weight: 900;
            color: rgba(255,255,255,0.25); }}
.nw-card-title {{ font-size: 17px; font-weight: 800; color: #fff; line-height: 1.2; }}
.nw-card-meta {{ font-size: 12px; color: #d4d4d8; margin-top: 4px; }}
.nw-match {{ color: #4ade80; font-weight: 800; font-size: 13px; }}
.nw-rating {{ color: #facc15; font-weight: 700; }}

/* Finding cards */
.nw-finding {{ background: #18181b; border-left: 4px solid {ACCENT}; border-radius: 8px;
               padding: 16px 18px; height: 100%; }}
.nw-finding b {{ color: #fff; }}

/* Red primary buttons */
.stButton > button[kind="primary"] {{ background: {ACCENT}; border: none; color: #fff; font-weight: 700; }}
</style>
""",
    unsafe_allow_html=True,
)


def movie_card(row: pd.Series, rank: int | None = None, show_match: bool = False) -> str:
    """Build the HTML for one movie card (html.escape keeps odd titles from breaking the page)."""
    genre = str(row["genre"])
    year = "Year unknown" if pd.isna(row.get("release_year")) else int(row["release_year"])
    meta = f"{GENRE_ICONS.get(genre, '🎬')} {html.escape(genre)} · {year}"
    rating_line = ""
    if "avg_rating" in row and not pd.isna(row["avg_rating"]):
        rating_line = f'<span class="nw-rating">★ {row["avg_rating"]:.2f}</span> · {int(row["vote_count"])} votes'
    else:
        rating_line = "Not rated yet"
    match_line = f'<div class="nw-match">{row["match_pct"]:.1f}% match</div>' if show_match else ""
    rank_html = f'<div class="nw-rank">{rank}</div>' if rank else ""
    return f"""
<div class="nw-card" style="background:{GENRE_GRADIENTS.get(genre, DEFAULT_GRADIENT)};">
  <div class="nw-card-icon">{GENRE_ICONS.get(genre, '🎬')}</div>{rank_html}
  {match_line}
  <div class="nw-card-title">{html.escape(str(row["title"]))}</div>
  <div class="nw-card-meta">{meta}</div>
  <div class="nw-card-meta">{rating_line}</div>
</div>"""


def card_row(title: str, df: pd.DataFrame, ranked: bool = False, show_match: bool = False) -> None:
    """Show a titled, sideways-scrolling row of movie cards."""
    cards = "".join(
        movie_card(row, rank=i + 1 if ranked else None, show_match=show_match)
        for i, (_, row) in enumerate(df.iterrows())
    )
    st.markdown(f'<div class="nw-row-title">{title}</div><div class="nw-row">{cards}</div>', unsafe_allow_html=True)


# =============================================================================
# TOP BAR
# =============================================================================
st.markdown(
    '<div class="nw-topbar"><span class="nw-logo">NEXTWATCH</span>'
    '<span class="nw-tagline">Movie ETL Pipeline · SQLite Analytics · AI Recommender</span></div>',
    unsafe_allow_html=True,
)

# =============================================================================
# 1. DATA PIPELINE (ETL) — kept from the starter, tucked into an expander
# =============================================================================
with st.expander("⚙️ Data Pipeline: Upload & Run ETL", expanded=not DEFAULT_DB_PATH.exists()):
    st.caption("Both uploads are optional: if you skip one, the default file in data/raw/ is used.")
    up_col1, up_col2 = st.columns(2)
    with up_col1:
        uploaded_json = st.file_uploader("Upload movies JSON (data/raw/movies_raw.json)", type=["json"])
    with up_col2:
        uploaded_csv = st.file_uploader("Upload messy ratings CSV (data/raw/ratings_raw.csv)", type=["csv"])
    if st.button("Run ETL Pipeline", type="primary"):
        if uploaded_json is not None:
            movies_raw = json.loads(uploaded_json.getvalue().decode("utf-8"))
        else:
            movies_raw = json.loads((RAW_DIR / "movies_raw.json").read_text(encoding="utf-8"))
        ratings_raw = pd.read_csv(uploaded_csv) if uploaded_csv is not None else pd.read_csv(RAW_DIR / "ratings_raw.csv")

        # Check the files have the columns the ETL needs, before running it
        movie_cols = {"movie_id", "title", "genre", "release_year", "vec"}
        rating_cols = {"user_id", "movie_id", "rating", "rated_at"}
        missing_movie = movie_cols - set(pd.DataFrame(movies_raw).columns)
        missing_rating = rating_cols - set(ratings_raw.columns)
        if missing_movie or missing_rating:
            if missing_movie:
                st.error(f"Movies file is missing: {', '.join(sorted(missing_movie))}")
            if missing_rating:
                st.error(f"Ratings file is missing: {', '.join(sorted(missing_rating))}")
            st.stop()

        # Check the ratings belong to these movies (e.g. new movies + old ratings = no match)
        movie_ids = set(pd.DataFrame(movies_raw)["movie_id"])
        matched = ratings_raw["movie_id"].isin(movie_ids).mean()
        if matched < 0.5:
            st.error(
                f"Only {matched:.0%} of the ratings belong to movies in the movies file. "
                "The files don't match: upload a movies file and the ratings file made for it "
                "(e.g. movies_100.json + ratings_100.csv), or remove both uploads to use the defaults."
            )
            st.stop()
        try:
            with st.status("Running ETL Pipeline...", expanded=True) as status:
                report = run_etl(movies_raw, ratings_raw, on_step=lambda m: (st.write(m), time.sleep(0.2)))
                status.update(label="ETL Complete!", state="complete", expanded=False)
            st.success(f"Cleaned {report['raw_ratings']:,} -> {report['clean_ratings']:,} ratings!")
        except NotImplementedError as err:
            st.warning(str(err))

if not DEFAULT_DB_PATH.exists():
    st.info("Open **Data Pipeline** above and click **Run ETL Pipeline** to build `data/cleaned/movies.db`.")
    st.stop()

try:
    # Safety check: if no rating matches any movie, there is nothing to rank or chart
    if get_ranked_movies(DEFAULT_DB_PATH, genre="All", min_votes=1).empty:
        st.warning(
            "The database has movies but no matching ratings, so there is nothing to show. "
            "Open **Data Pipeline**, upload a movies file with ITS ratings file "
            "(or remove both uploads for the defaults), and run the ETL again."
        )
        st.stop()

    # =========================================================================
    # FEATURED BANNER: the best movie that has enough votes to be trusted
    # =========================================================================
    reliable_all = get_ranked_movies(DEFAULT_DB_PATH, genre="All", min_votes=50)
    if not reliable_all.empty:
        hero = reliable_all.iloc[0]
        hero_year = "" if pd.isna(hero["release_year"]) else int(hero["release_year"])
        st.markdown(
            f"""
<div class="nw-hero" style="background:{GENRE_GRADIENTS.get(hero['genre'], DEFAULT_GRADIENT)};">
  <div class="nw-hero-badge">#1 TOP RATED · 50+ VOTES</div>
  <div class="nw-hero-title">{html.escape(str(hero['title']))}</div>
  <div class="nw-hero-meta">
    <span class="nw-pill">★ {hero['avg_rating']:.2f}</span>
    <span class="nw-pill">{int(hero['vote_count'])} votes</span>
    <span class="nw-pill">{GENRE_ICONS.get(hero['genre'], '🎬')} {html.escape(str(hero['genre']))}</span>
    <span class="nw-pill">{hero_year}</span>
  </div>
</div>""",
            unsafe_allow_html=True,
        )

    # =========================================================================
    # FILTERS (genre -> SQL WHERE, min votes -> SQL HAVING)
    # =========================================================================
    f1, f2 = st.columns([1, 2])
    genre = f1.selectbox("Genre", ["All", "Sci-Fi", "Action", "Drama", "Thriller", "Comedy"])
    # Slider max = the most votes any movie has, so you can't pick an impossible number
    most_votes = int(get_ranked_movies(DEFAULT_DB_PATH, genre="All", min_votes=1)["vote_count"].max())
    min_votes = f2.slider("Min Votes (SQL HAVING COUNT(*) >=)", 1, max(most_votes, 2), min(50, most_votes))

    ranked_df = get_ranked_movies(DEFAULT_DB_PATH, genre=genre, min_votes=min_votes)
    if ranked_df.empty:
        st.warning("No movies match. Lower the Min Votes slider or pick another genre.")
    else:
        card_row(f"🏆 Top Rated · {genre} · {min_votes}+ votes", ranked_df, ranked=True)

    # =========================================================================
    # MORE LIKE THIS (NumPy cosine similarity)
    # =========================================================================
    st.markdown('<div class="nw-row-title">🎯 More Like This</div>', unsafe_allow_html=True)
    if len(ranked_df) < 2:
        st.caption("The recommender needs at least 2 movies: lower Min Votes or choose another genre.")
    else:
        chosen_title = st.selectbox("Because you watched:", ranked_df["title"].tolist())
        recs = recommend_movies(ranked_df, chosen_title, top_n=min(4, len(ranked_df) - 1))
        card_row(f"Because you watched <i>{html.escape(chosen_title)}</i>", recs, show_match=True)

    # =========================================================================
    # NOT WATCHED YET (LEFT JOIN ... IS NULL)
    # =========================================================================
    unwatched = get_unwatched_movies(DEFAULT_DB_PATH)
    if not unwatched.empty:
        card_row("👀 Nobody Has Watched These Yet", unwatched)

    # =========================================================================
    # 3 CHARTS (dark style to match the theme)
    # =========================================================================
    st.markdown('<div class="nw-row-title">📊 Insights</div>', unsafe_allow_html=True)
    all_reliable = get_ranked_movies(DEFAULT_DB_PATH, genre="All", min_votes=20)
    naive = get_ranked_movies(DEFAULT_DB_PATH, genre="All", min_votes=1)
    year_trend = get_year_trend(DEFAULT_DB_PATH)
    genre_avg = (
        all_reliable.groupby("genre", as_index=False)["avg_rating"].mean()
        .sort_values("avg_rating", ascending=False)
    )

    dark_rc = {
        "figure.facecolor": BG, "axes.facecolor": "#141418", "axes.edgecolor": "#3f3f46",
        "axes.labelcolor": "#e5e5e5", "xtick.color": "#a1a1aa", "ytick.color": "#a1a1aa",
        "text.color": "#e5e5e5", "grid.color": "#27272a",
    }
    sns.set_theme(style="darkgrid", rc=dark_rc)
    bar_col, scatter_col, line_col = st.columns(3)

    with bar_col:
        st.markdown("**1. Bar: Average Rating by Genre**")
        fig, ax = plt.subplots(figsize=(5.5, 4))
        sns.barplot(data=genre_avg, x="genre", y="avg_rating", color=ACCENT, ax=ax)
        ax.set_ylim(0, 5)  # honest axis: starts at 0, ends at the max possible rating
        ax.set_xlabel("Genre")
        ax.set_ylabel("Avg Rating (1-5)")
        ax.tick_params(axis="x", rotation=30)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Taller bar = higher average rating (movies with 20+ votes). Y-axis starts at 0.")

    with scatter_col:
        st.markdown("**2. Scatter: Votes vs Rating (low-vote trap)**")
        fig, ax = plt.subplots(figsize=(5.5, 4))
        sns.scatterplot(data=naive, x="vote_count", y="avg_rating", hue="genre", s=90, ax=ax)
        ax.axvline(min_votes, color=ACCENT, linestyle="--", label=f"Min votes = {min_votes}")
        ax.set_xlabel("Number of Votes")
        ax.set_ylabel("Avg Rating")
        ax.legend(fontsize=7, facecolor="#141418", edgecolor="#3f3f46")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Each dot is 1 movie. Dots LEFT of the red line have too few votes to trust.")

    with line_col:
        st.markdown("**3. Line: Average Rating by Release Year**")
        fig, ax = plt.subplots(figsize=(5.5, 4))
        sns.lineplot(data=year_trend, x="release_year", y="avg_rating", marker="o", linewidth=2.5, color=ACCENT, ax=ax)
        ax.set_ylim(0, 5)
        ax.set_xlabel("Release Year")
        ax.set_ylabel("Avg Rating")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Movies with an invalid year (2099) are left out of this line.")

    # =========================================================================
    # 3 EVIDENCE-BASED FINDINGS (numbers calculated live, never typed by hand)
    # =========================================================================
    st.markdown('<div class="nw-row-title">🔎 Key Findings</div>', unsafe_allow_html=True)
    naive_top = naive.iloc[0]
    # If no movie has 50+ votes (or 20+), fall back to the best movie we have
    reliable_top = reliable_all.iloc[0] if not reliable_all.empty else naive_top
    best_genre = genre_avg.iloc[0] if not genre_avg.empty else {"genre": "n/a", "avg_rating": 0.0}
    report = json.loads(DEFAULT_REPORT_PATH.read_text(encoding="utf-8")) if DEFAULT_REPORT_PATH.exists() else {}
    unwatched_names = ", ".join(html.escape(t) for t in unwatched["title"]) or "none"

    c1, c2, c3 = st.columns(3)
    c1.markdown(
        f"""<div class="nw-finding"><b>1. The low-vote trap is real</b><br><br>
With no vote minimum, <b>{html.escape(str(naive_top['title']))}</b> ranks #1 with
<b>{naive_top['avg_rating']:.2f}</b> from only <b>{naive_top['vote_count']}</b> vote(s).
With <code>HAVING COUNT(*) &gt;= 50</code>, the real #1 is <b>{html.escape(str(reliable_top['title']))}</b>
(<b>{reliable_top['avg_rating']:.2f}</b> from <b>{reliable_top['vote_count']}</b> votes).</div>""",
        unsafe_allow_html=True,
    )
    c2.markdown(
        f"""<div class="nw-finding"><b>2. Best genre</b><br><br>
Among movies with 20+ votes, <b>{html.escape(str(best_genre['genre']))}</b> has the highest
average rating at <b>{best_genre['avg_rating']:.2f}</b> / 5.</div>""",
        unsafe_allow_html=True,
    )
    c3.markdown(
        f"""<div class="nw-finding"><b>3. Catalog gaps & clean data</b><br><br>
<b>{len(unwatched)}</b> movie(s) have zero ratings ({unwatched_names}), found with <code>LEFT JOIN ... IS NULL</code>.
Cleaning removed <b>{report.get('duplicates_removed', '?')}</b> duplicate votes and
<b>{report.get('invalid_ratings_dropped', '?')}</b> impossible ratings without deleting a single movie.</div>""",
        unsafe_allow_html=True,
    )

    # Full table + audit report for anyone who wants the raw numbers
    with st.expander("📋 Full movie table & ETL audit report"):
        st.dataframe(
            ranked_df[["title", "genre", "release_year", "avg_rating", "vote_count"]],
            width="stretch",
            hide_index=True,
        )
        st.json(report)
except NotImplementedError as err:
    st.warning(str(err))
