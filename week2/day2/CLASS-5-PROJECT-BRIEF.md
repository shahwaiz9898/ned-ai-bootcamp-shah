# Class 5 Project Brief: NextWatch — Reproducible Data Quality & Insights Pipeline

**Delivery:** TA-led Integration Sprint (Sunday afternoon, ~2.5 hours)
**Starter Repo:** `week2/day2/03_nextwatch_starter/`

---

## User Story
> *"As a streaming product team, we receive messy raw movie catalogs and user rating logs every week. We need a repeatable Python ETL pipeline that cleans and validates the data without silent data loss, stores it in SQLite, exposes low-vote ranking traps with SQL, and powers an interactive Streamlit Movie Recommender and EDA dashboard."*

## Required Acceptance Criteria (PSEB Module 2 Aligned)
1. **Raw vs Cleaned Separation:** `data/raw/` remains untouched; cleaned outputs live in `data/cleaned/` (`movies.db`, `quality_report.json`, `ratings_cleaned.csv`).
2. **Documented Cleaning & Validation (`etl.py`):**
   - Standardize messy genre labels (`" sci-fi "`, `"SciFi"`, `"ACTION"`).
   - Set invalid future years (`2099`) to `NULL` instead of silently deleting movies.
   - Deduplicate `(user_id, movie_id)` keeping the latest `rated_at` timestamp.
   - Drop out-of-range ratings outside `[1.0, 5.0]` and log exact before/after counts.
3. **SQLite Joins & `HAVING` (`queries.py`):**
   - Parameterized `INNER JOIN + GROUP BY + HAVING COUNT(*) >= ?` powering the `Min Votes` slider.
   - `LEFT JOIN` query surfacing the 2 unwatched catalog movies.
4. **AI Recommender (`recommender.py`):** NumPy cosine similarity returning Top 4 matches for any selected movie.
5. **Interactive Streamlit Dashboard (`app.py`):** Upload/Run ETL button with live status, genre & min-votes filters, >= 3 distinct charts (Bar, Scatter, Line), and **3 written evidence-based findings**.
6. **README & Demo:** Push to GitHub with setup/run instructions and present a 2-minute live demo.

## Optional Stretch Goals
- Pass all automated `pytest` checks (`tests/test_nextwatch.py`).
- Add a FastAPI `/recommend/{title}` endpoint reusing Week 1 Day 2.
- Swap in your own domain dataset (books, phones, cricket players, restaurants) using the exact same pipeline.

## Grading Rubric (PSEB Official Weights)
- **Correctness & Reproducibility:** 25%
- **Cleaning & Validation Decisions:** 20%
- **Analysis & Visualization (3 Charts + 3 Findings):** 20%
- **Dashboard Usability & Filters:** 15%
- **Code Organization & README:** 10%
- **Explanation & Live Demo:** 10%
