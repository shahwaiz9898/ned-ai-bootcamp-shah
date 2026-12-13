"""
NextWatch Starter — Step 2: Parameterized SQLite Queries
================================================================
Complete these 3 parameterized SQL queries against movies.db:
1. get_ranked_movies(db_path, genre, min_votes) -> INNER JOIN + GROUP BY + HAVING COUNT(*) >= ?
2. get_unwatched_movies(db_path)                -> LEFT JOIN ... WHERE r.rating IS NULL
3. get_year_trend(db_path)                      -> Avg rating by non-null release_year
"""

import sqlite3
from pathlib import Path
import pandas as pd


def get_ranked_movies(db_path: Path, genre: str = "All", min_votes: int = 50) -> pd.DataFrame:
    """
    Rank movies by average rating, but ONLY movies with enough votes.
    - INNER JOIN: keep movies that have ratings
    - GROUP BY movie: one row per movie (its average + how many votes)
    - HAVING COUNT(*) >= ?: hide movies with too few votes (fixes the "1 lucky 5-star vote" trap)
    """
    # WHERE filters single rows BEFORE grouping (genre); HAVING filters groups AFTER counting (votes)
    where_clause = "WHERE m.genre = ?" if genre != "All" else ""
    sql = f"""
        SELECT
            m.movie_id,
            m.title,
            m.genre,
            m.release_year,
            m.vec_json,
            ROUND(AVG(r.rating), 2) AS avg_rating,
            COUNT(r.rating) AS vote_count
        FROM movies m
        INNER JOIN ratings r ON m.movie_id = r.movie_id
        {where_clause}
        GROUP BY m.movie_id, m.title, m.genre, m.release_year, m.vec_json
        HAVING COUNT(r.rating) >= ?
        ORDER BY avg_rating DESC, vote_count DESC;
    """
    # The ? marks are filled in order: genre first (only if filtering), then min_votes
    params = (genre, min_votes) if genre != "All" else (min_votes,)
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(sql, conn, params=params)
    # SQLite returns years with empty values as decimals (2014.0); Int64 shows them as whole numbers
    df["release_year"] = df["release_year"].astype("Int64")
    return df


def get_unwatched_movies(db_path: Path) -> pd.DataFrame:
    """LEFT JOIN keeps ALL movies; WHERE r.rating IS NULL keeps only the ones nobody rated."""
    sql = """
        SELECT m.movie_id, m.title, m.genre, m.release_year
        FROM movies m
        LEFT JOIN ratings r ON m.movie_id = r.movie_id
        WHERE r.rating IS NULL
        ORDER BY m.movie_id;
    """
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(sql, conn)
    df["release_year"] = df["release_year"].astype("Int64")
    return df


def get_year_trend(db_path: Path) -> pd.DataFrame:
    """Average rating per release year. Movies with an empty (invalid) year are skipped."""
    sql = """
        SELECT
            m.release_year,
            ROUND(AVG(r.rating), 2) AS avg_rating,
            COUNT(r.rating) AS vote_count
        FROM movies m
        INNER JOIN ratings r ON m.movie_id = r.movie_id
        WHERE m.release_year IS NOT NULL
        GROUP BY m.release_year
        ORDER BY m.release_year ASC;
    """
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(sql, conn)
    df["release_year"] = df["release_year"].astype("Int64")
    return df
