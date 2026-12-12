"""
NextWatch Starter — Step 2: Parameterized SQLite Queries (TODO)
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
    """TODO: Join movies + ratings, filter by genre and HAVING COUNT(r.rating) >= min_votes."""
    raise NotImplementedError("TODO (Class 5): Implement get_ranked_movies() in queries.py")


def get_unwatched_movies(db_path: Path) -> pd.DataFrame:
    """TODO: Use LEFT JOIN to return movies with zero ratings."""
    raise NotImplementedError("TODO (Class 5): Implement get_unwatched_movies() in queries.py")


def get_year_trend(db_path: Path) -> pd.DataFrame:
    """TODO: Return average rating per valid release_year (ORDER BY release_year ASC)."""
    raise NotImplementedError("TODO (Class 5): Implement get_year_trend() in queries.py")
