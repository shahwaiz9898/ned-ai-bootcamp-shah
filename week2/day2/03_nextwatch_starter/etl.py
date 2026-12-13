"""
NextWatch Starter — Step 1: ETL Pipeline
================================================
Complete run_etl() so it:
1. Normalizes messy genre strings (" sci-fi ", "SciFi", "ACTION" -> canonical Title Case).
2. Preserves movies with invalid future release years (> 2026) by setting release_year to None (zero silent loss).
3. Deduplicates ratings on (user_id, movie_id), keeping the latest rated_at timestamp.
4. Drops out-of-range ratings outside [1.0, 5.0].
5. Loads clean `movies` and `ratings` tables into SQLite (db_path) and saves quality_report.json (report_path).
"""

import json
import sqlite3
from pathlib import Path
from typing import Callable

import pandas as pd

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
DEFAULT_DB_PATH = CLEAN_DIR / "movies.db"
DEFAULT_REPORT_PATH = CLEAN_DIR / "quality_report.json"

GENRE_MAP = {
    "sci-fi": "Sci-Fi",
    "scifi": "Sci-Fi",
    "action": "Action",
    "drama": "Drama",
    "thriller": "Thriller",
    "comedy": "Comedy",
}


MAX_VALID_YEAR = 2026  # anything later is impossible (e.g. 2099) -> set to empty, keep the movie


def normalize_genre(raw_genre: str) -> str:
    """" sci-fi " -> "sci-fi" -> "Sci-Fi". Unknown genres fall back to Title Case."""
    key = str(raw_genre).strip().lower()
    return GENRE_MAP.get(key, key.title())


def run_etl(
    movies_raw: list[dict],
    ratings_df: pd.DataFrame,
    db_path: Path = DEFAULT_DB_PATH,
    report_path: Path = DEFAULT_REPORT_PATH,
    on_step: Callable[[str], None] | None = None,
) -> dict:
    """Clean movies + ratings WITHOUT silent data loss, load them into SQLite, and save an audit report."""

    def step(message: str) -> None:
        # on_step lets the Streamlit app show live progress; it's optional (tests don't pass it)
        if on_step:
            on_step(message)

    # ---------------- EXTRACT ----------------
    step("1. EXTRACT: Loading raw movies (JSON) and ratings (CSV)...")
    movies = pd.DataFrame(movies_raw)
    ratings = ratings_df.copy()  # never change the caller's raw data
    report = {"raw_movies": len(movies), "raw_ratings": len(ratings)}

    # ---------------- TRANSFORM: movies ----------------
    step("2. TRANSFORM: Normalizing genres (' sci-fi ', 'SciFi', 'ACTION' -> 'Sci-Fi', 'Action')...")
    clean_genre = movies["genre"].apply(normalize_genre)
    report["genres_normalized"] = int((clean_genre != movies["genre"]).sum())
    movies["genre"] = clean_genre

    step("3. TRANSFORM: Setting impossible future years (e.g. 2099) to NULL - movies are KEPT...")
    future_mask = movies["release_year"] > MAX_VALID_YEAR
    report["future_years_nulled"] = int(future_mask.sum())
    # Int64 (capital I) is Pandas' whole-number type that is allowed to hold empty values
    movies["release_year"] = movies["release_year"].astype("Int64")
    movies.loc[future_mask, "release_year"] = pd.NA

    # SQLite can't store a Python list, so save each 7-number vector as JSON text
    movies["vec_json"] = movies["vec"].apply(json.dumps)
    movies = movies.drop(columns=["vec"])
    report["clean_movies"] = len(movies)  # no movie is ever dropped

    # ---------------- TRANSFORM: ratings ----------------
    step("4. TRANSFORM: Removing duplicate votes (same user + same movie), keeping the LATEST one...")
    before = len(ratings)
    # Sort oldest -> newest, then keep="last" keeps the newest vote for each (user_id, movie_id)
    ratings = (
        ratings.sort_values("rated_at")
        .drop_duplicates(subset=["user_id", "movie_id"], keep="last")
    )
    report["duplicates_removed"] = before - len(ratings)

    step("5. TRANSFORM: Dropping out-of-range ratings (outside 1.0 - 5.0, like -1, 0, 10)...")
    valid_mask = ratings["rating"].between(1.0, 5.0)
    report["invalid_ratings_dropped"] = int((~valid_mask).sum())
    ratings = ratings[valid_mask].sort_values(["movie_id", "user_id"]).reset_index(drop=True)
    report["clean_ratings"] = len(ratings)

    # ---------------- LOAD ----------------
    step(f"6. LOAD: Writing clean `movies` and `ratings` tables into {db_path.name}...")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        # "replace" = delete the old table first, so running twice never doubles the rows
        movies.to_sql("movies", conn, if_exists="replace", index=False)
        ratings.to_sql("ratings", conn, if_exists="replace", index=False)

    # Save the cleaned ratings as CSV too, and the audit report as JSON (data/raw/ is never touched)
    ratings.to_csv(db_path.parent / "ratings_cleaned.csv", index=False)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    step("7. DONE: quality_report.json saved.")

    return report
