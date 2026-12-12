"""
NextWatch ETL Pipeline (Extract -> Clean & Validate -> Load to SQLite)
======================================================================
Run from CLI:
  python instructor-solutions/week2/nextwatch_reference/etl.py

Also imported directly by app.py so both CLI and Streamlit run the exact
same repeatable cleaning & validation pipeline.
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


def run_etl(
    movies_raw: list[dict],
    ratings_df: pd.DataFrame,
    db_path: Path = DEFAULT_DB_PATH,
    report_path: Path = DEFAULT_REPORT_PATH,
    on_step: Callable[[str], None] | None = None,
) -> dict:
    """Clean raw movies & ratings, write SQLite DB + quality_report.json, and return audit report."""
    def log(msg: str) -> None:
        if on_step:
            on_step(msg)

    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    log(f"1. Extracting {len(movies_raw)} raw movies and {len(ratings_df):,} raw ratings...")
    movies_df = pd.DataFrame(movies_raw)
    ratings = ratings_df.copy()

    report: dict[str, int] = {
        "raw_movies": len(movies_df),
        "raw_ratings": len(ratings),
    }

    # Step 2: Clean messy genre strings
    raw_genres = movies_df["genre"].astype(str)
    normalized_genres = raw_genres.str.strip().str.lower().map(GENRE_MAP).fillna("Other")
    report["genres_normalized"] = int((raw_genres != normalized_genres).sum())
    movies_df["genre"] = normalized_genres
    log(f"2. Normalized {report['genres_normalized']} messy genre labels (e.g. ' sci-fi ', 'SciFi', 'ACTION').")

    # Step 3: Preserve movies with invalid future release years (> 2026 -> set NULL instead of dropping!)
    bad_years = movies_df["release_year"].notna() & (movies_df["release_year"] > 2026)
    report["future_years_nulled"] = int(bad_years.sum())
    movies_df.loc[bad_years, "release_year"] = None
    log(f"3. Preserved {report['future_years_nulled']} movie(s) with invalid year 2099 (set to NULL, zero silent loss).")

    # Store feature vector as JSON string for SQLite
    movies_df["vec_json"] = movies_df["vec"].apply(json.dumps)

    # Step 4: Deduplicate ratings by (user_id, movie_id), keeping latest rated_at
    ratings["rated_at"] = pd.to_datetime(ratings["rated_at"], format="mixed", errors="coerce")
    ratings = ratings.sort_values("rated_at")
    before_dedupe = len(ratings)
    ratings = ratings.drop_duplicates(subset=["user_id", "movie_id"], keep="last")
    report["duplicates_removed"] = before_dedupe - len(ratings)
    log(f"4. Removed {report['duplicates_removed']} duplicate user votes (kept latest timestamp).")

    # Step 5: Validate rating range [1.0, 5.0]
    ratings["rating"] = pd.to_numeric(ratings["rating"], errors="coerce")
    valid_mask = ratings["rating"].notna() & (ratings["rating"] >= 1.0) & (ratings["rating"] <= 5.0)
    report["invalid_ratings_dropped"] = int((~valid_mask).sum())
    ratings = ratings[valid_mask].copy()
    ratings["rated_at"] = ratings["rated_at"].dt.strftime("%Y-%m-%d")
    report["clean_movies"] = len(movies_df)
    report["clean_ratings"] = len(ratings)
    log(f"5. Dropped {report['invalid_ratings_dropped']} out-of-range ratings outside [1.0, 5.0].")

    # Step 6: Load clean relational tables into SQLite
    log(f"6. Loading {len(movies_df)} movies + {len(ratings):,} clean ratings into SQLite ({db_path.name})...")
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("DROP TABLE IF EXISTS ratings;")
        conn.execute("DROP TABLE IF EXISTS movies;")
        conn.execute(
            """
            CREATE TABLE movies (
                movie_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                genre TEXT NOT NULL,
                release_year INTEGER,
                vec_json TEXT NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE ratings (
                user_id TEXT NOT NULL,
                movie_id TEXT NOT NULL,
                rating REAL NOT NULL CHECK (rating >= 1.0 AND rating <= 5.0),
                rated_at TEXT,
                PRIMARY KEY (user_id, movie_id),
                FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
            );
            """
        )
        movies_df[["movie_id", "title", "genre", "release_year", "vec_json"]].to_sql(
            "movies", conn, if_exists="append", index=False
        )
        ratings[["user_id", "movie_id", "rating", "rated_at"]].to_sql(
            "ratings", conn, if_exists="append", index=False
        )

    # Save audit report and cleaned CSV snapshot
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    ratings.to_csv(CLEAN_DIR / "ratings_cleaned.csv", index=False)
    log("7. Saved quality_report.json and ratings_cleaned.csv. Pipeline complete!")
    return report


def run_cli() -> None:
    movies_raw = json.loads((RAW_DIR / "movies_raw.json").read_text(encoding="utf-8"))
    ratings_df = pd.read_csv(RAW_DIR / "ratings_raw.csv")
    report = run_etl(movies_raw, ratings_df, on_step=print)
    print("\n=== Final Quality Report ===")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run_cli()
