"""
NextWatch Starter — Step 1: ETL Pipeline (TODO)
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


def run_etl(
    movies_raw: list[dict],
    ratings_df: pd.DataFrame,
    db_path: Path = DEFAULT_DB_PATH,
    report_path: Path = DEFAULT_REPORT_PATH,
    on_step: Callable[[str], None] | None = None,
) -> dict:
    """TODO: Implement the NextWatch cleaning & SQLite loading pipeline."""
    raise NotImplementedError("TODO (Class 5): Implement run_etl() in etl.py")
