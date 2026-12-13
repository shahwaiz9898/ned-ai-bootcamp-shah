"""Pure Pandas + NumPy + SQLite service for the Karachi Housing Finder example."""

import json
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd

# Map messy raw neighborhood spellings to clean standard names
AREA_MAP = {
    "dha phase 6": "DHA Phase 6",
    "dha-6": "DHA Phase 6",
    "clifton": "Clifton",
    "pechs": "PECHS",
    "gulshan-e-iqbal": "Gulshan-e-Iqbal",
    "gulshan": "Gulshan-e-Iqbal",
    "north nazimabad": "North Nazimabad",
    "bahria town": "Bahria Town",
}

MATCH_FEATURE_COLS = ["bedrooms", "sqft", "price_crore"]


def run_housing_etl(
    areas_df: pd.DataFrame,
    raw_listings_df: pd.DataFrame,
    db_path: Path,
) -> tuple[pd.DataFrame, dict]:
    """
    Repeatable (idempotent) ETL pipeline:
      1. Deduplicate listing_id
      2. Standardize messy neighborhood names & attach area_id foreign key
      3. Drop negative prices (business rule) and extreme typos (IQR outlier rule)
      4. Keep listings with blank year_built (avoid silent data loss!)
      5. Save clean tables into SQLite (`if_exists="replace"`) + `quality_report.json`
    """
    report: dict[str, int | str] = {"raw_listings": len(raw_listings_df)}
    clean = raw_listings_df.copy()

    # Step 1: Remove exact duplicate listing_ids
    before_dedupe = len(clean)
    clean = clean.drop_duplicates(subset=["listing_id"])
    report["duplicates_removed"] = before_dedupe - len(clean)

    # Step 2: Clean messy neighborhood names and link area_id from areas_df
    clean["area_name"] = clean["area_raw"].astype(str).str.strip().str.lower().map(AREA_MAP)
    area_lookup = dict(zip(areas_df["area_name"], areas_df["area_id"]))
    clean["area_id"] = clean["area_name"].map(area_lookup)

    # Step 3: Domain rule -> drop impossible prices (<= 0)
    negative_mask = clean["price_crore"] <= 0
    report["negative_prices_dropped"] = int(negative_mask.sum())
    clean = clean[~negative_mask]

    # Step 4: IQR outlier rule -> catch extreme typos (like 999 Crore)
    q1 = clean["price_crore"].quantile(0.25)
    q3 = clean["price_crore"].quantile(0.75)
    upper_limit = q3 + 1.5 * (q3 - q1)
    outlier_mask = clean["price_crore"] > upper_limit
    report["outlier_prices_dropped"] = int(outlier_mask.sum())
    clean = clean[~outlier_mask]

    # Notice we do NOT call blind clean.dropna() — listings with blank year_built stay intact!
    report["missing_year_built_kept"] = int(clean["year_built"].isna().sum())
    report["clean_listings"] = len(clean)

    # Keep clean columns (drop raw messy area_raw)
    clean_cols = ["listing_id", "title", "area_id", "area_name", "bedrooms", "baths", "sqft", "price_crore", "year_built"]
    clean = clean[clean_cols].reset_index(drop=True)

    # Step 5: Save clean tables into SQLite (replace cleanly on every run) + audit JSON
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        areas_df.to_sql("areas", conn, if_exists="replace", index=False)
        clean.to_sql("listings", conn, if_exists="replace", index=False)

    report_path = db_path.parent / "quality_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return clean, report


def query_all_listings(db_path: Path) -> pd.DataFrame:
    """Load clean listings joined with neighborhood zone from SQLite."""
    sql = """
        SELECT
            l.listing_id,
            l.title,
            a.area_name,
            a.zone,
            l.bedrooms,
            l.baths,
            l.sqft,
            l.price_crore,
            l.year_built
        FROM listings l
        INNER JOIN areas a ON l.area_id = a.area_id
        ORDER BY l.listing_id ASC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)


def query_area_summary(db_path: Path, min_listings: int = 1) -> pd.DataFrame:
    """INNER JOIN + GROUP BY + parameterized HAVING to summarize price by neighborhood."""
    sql = """
        SELECT
            a.area_name,
            a.zone,
            COUNT(l.listing_id) AS listings,
            ROUND(AVG(l.price_crore), 2) AS avg_price_crore,
            ROUND(AVG(l.sqft), 0) AS avg_sqft
        FROM areas a
        INNER JOIN listings l ON a.area_id = l.area_id
        GROUP BY a.area_name, a.zone
        HAVING COUNT(l.listing_id) >= ?
        ORDER BY avg_price_crore DESC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=(min_listings,))


def query_empty_areas(db_path: Path) -> pd.DataFrame:
    """LEFT JOIN + IS NULL finds neighborhoods in `areas` with zero active listings."""
    sql = """
        SELECT a.area_id, a.area_name, a.zone
        FROM areas a
        LEFT JOIN listings l ON a.area_id = l.area_id
        WHERE l.listing_id IS NULL;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)


def find_similar_homes(
    listings_df: pd.DataFrame,
    target_bedrooms: int,
    target_sqft: int,
    target_price_crore: float,
    top_n: int = 5,
) -> pd.DataFrame:
    """
    Find the closest matching Karachi homes by [bedrooms, sqft, price_crore].

    WHY EUCLIDEAN DISTANCE (`np.linalg.norm(a - b)`) INSTEAD OF COSINE SIMILARITY HERE?
    - Cosine similarity ignores size/scale, so a 2-bed 1,000 sqft (1.5 Cr) flat and a
      4-bed 2,000 sqft (3.0 Cr) house would look 100% identical!
    - Min-max scaling puts bedrooms, sqft, and price onto the same 0..1 ruler, then
      `np.linalg.norm(home_vec - target_vec)` measures true distance in all 3 dimensions.
    """
    raw_matrix = listings_df[MATCH_FEATURE_COLS].to_numpy(dtype=np.float64)
    col_min = raw_matrix.min(axis=0)
    col_max = raw_matrix.max(axis=0)
    safe_span = np.where(col_max - col_min == 0, 1.0, col_max - col_min)

    # Scale both the listings matrix and the user's target home onto the exact same 0..1 ruler
    norm_matrix = (raw_matrix - col_min) / safe_span
    target_raw = np.array([float(target_bedrooms), float(target_sqft), float(target_price_crore)])
    target_norm = (target_raw - col_min) / safe_span

    # Compute Euclidean distance from each home to the user's target using np.linalg.norm()
    distances = [float(np.linalg.norm(norm_matrix[i] - target_norm)) for i in range(len(listings_df))]

    # Convert distance into an intuitive 0..100% match score (max distance across 3 scaled features = sqrt(3))
    max_dist = float(np.sqrt(len(MATCH_FEATURE_COLS)))
    match_scores = [round(max(0.0, 1.0 - d / max_dist) * 100, 1) for d in distances]

    ranked = listings_df.copy()
    ranked["match_pct"] = match_scores
    return ranked.sort_values(by="match_pct", ascending=False).head(top_n)
