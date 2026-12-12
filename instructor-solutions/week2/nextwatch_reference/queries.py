"""Parameterized SQLite analytical queries for NextWatch."""

import sqlite3
from pathlib import Path
import pandas as pd


def get_ranked_movies(db_path: Path, genre: str = "All", min_votes: int = 50) -> pd.DataFrame:
    """Join movies + ratings, filter with HAVING COUNT(*) >= ?, and rank by avg rating."""
    sql = """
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
        WHERE (? = 'All' OR m.genre = ?)
        GROUP BY m.movie_id, m.title, m.genre, m.release_year, m.vec_json
        HAVING COUNT(r.rating) >= ?
        ORDER BY avg_rating DESC, vote_count DESC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=(genre, genre, min_votes))


def get_unwatched_movies(db_path: Path) -> pd.DataFrame:
    """Use LEFT JOIN to find catalog movies that have zero user ratings."""
    sql = """
        SELECT m.movie_id, m.title, m.genre, m.release_year
        FROM movies m
        LEFT JOIN ratings r ON m.movie_id = r.movie_id
        WHERE r.rating IS NULL
        ORDER BY m.title;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)


def get_year_trend(db_path: Path) -> pd.DataFrame:
    """Average rating by valid release year (for the Line Chart)."""
    sql = """
        SELECT
            m.release_year,
            ROUND(AVG(r.rating), 2) AS avg_rating,
            COUNT(r.rating) AS votes
        FROM movies m
        INNER JOIN ratings r ON m.movie_id = r.movie_id
        WHERE m.release_year IS NOT NULL
        GROUP BY m.release_year
        HAVING COUNT(r.rating) >= 20
        ORDER BY m.release_year ASC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)
