# NextWatch — Class 5 Starter Repo

## Problem Statement
> A streaming service receives messy weekly movie catalog (`movies_raw.json`) and user rating logs (`ratings_raw.csv`). Right now, broken genres (`" sci-fi "`, `"ACTION"`), an impossible future release year (`2099`), 140 duplicate user votes, and invalid ratings (`-1`, `0`, `10`) are corrupting their charts, while movies with just **1** lucky 5-star vote hijack the #1 spot on their leaderboard.
>
> Build a repeatable Python ETL pipeline that cleans and audits the data into SQLite without losing valid movies, fixes the low-vote ranking trap with SQL `HAVING`, surfaces unwatched movies with `LEFT JOIN`, powers a NumPy cosine-similarity "More Like This" recommender, and presents 3 honest charts + 3 evidence-based findings in Streamlit.

## Data Dictionary (`data/raw/`)
- `movies_raw.json`: `movie_id`, `title`, `genre` (contains whitespace/casing typos), `release_year` (contains invalid `2099`), `vec` (7-number genre/mood feature vector).
- `ratings_raw.csv`: `user_id`, `movie_id`, `rating` (contains out-of-range `-1`, `0`, `10` and 140 duplicate user votes), `rated_at`.

## Quick Start
```bash
# Activate week2/.venv first
pytest -v week2/day2/03_nextwatch_starter/tests/test_nextwatch.py
streamlit run week2/day2/03_nextwatch_starter/app.py
```

## Build Order
1. Implement `run_etl()` in `etl.py` (keep `data/raw/` untouched; write `data/cleaned/movies.db` + `quality_report.json`).
2. Implement `get_ranked_movies()`, `get_unwatched_movies()`, and `get_year_trend()` in `queries.py`.
3. Implement `cosine_similarity()` and `recommend_movies()` in `recommender.py`.
4. Verify all 3 `pytest` tests pass, then finish `app.py` with 3 clean charts (Bar, Scatter, Line) and 3 written evidence-based findings.
