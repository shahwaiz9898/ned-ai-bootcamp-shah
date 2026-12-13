# Week 2: Data Analysis & Engineering

Weekend 2 teaching package for the PSEB / NED University AI Engineering Bootcamp (Saturday & Sunday, 9:00 AM to 5:00 PM).

---

## Learning Objectives
By the end of Week 2, you will be able to:
- Load, inspect, filter, and transform structured datasets (CSV & JSON) with **NumPy** and **Pandas**, including vectorized math and cosine similarity.
- Profile messy real-world datasets, apply documented cleaning and validation rules (duplicates, missing values, messy strings, dates, IQR outliers) without silent data loss, and generate before/after data-quality reports.
- Run questions-first **Exploratory Data Analysis (EDA)** using descriptive statistics, `groupby`, `crosstab`, correlation, and at least three clean **Matplotlib / Seaborn** visualizations backed by evidence-based findings.
- Query and join relational tables in **SQLite** (`INNER JOIN`, `LEFT JOIN`, `GROUP BY`, `HAVING`, parameterized queries) and automate a repeatable Python **ETL pipeline** (`data/raw/` -> clean/validate -> `data/cleaned/` + SQLite).
- Assemble all four skills into an interactive **Streamlit** application (**NextWatch**: Upload messy data -> live ETL loader -> SQLite -> Movie Recommender + Analytics).

---

## Where This Learning Applies & What You Can Build
Movies (**NextWatch**) are just our class example. Every data and AI product uses the exact same pipeline you build this weekend (`Raw Messy Data -> Clean & Validate -> SQLite -> Vector Similarity / Analytics -> Interactive UI`). By Sunday evening, you will be capable of building:
- **Recommendation apps:** Movie recommenders (Netflix), product similarity finders (PriceOye / Daraz), or content/video recommenders (YouTube).
- **Matching & search tools:** Phone/laptop spec matchers, resume-to-job matchers, scholarship finders, or Zameen/Airbnb property matchers using NumPy vector similarity.
- **Data quality & trust pipelines:** Catching duplicate orders, fake 5-star reviews, invalid prices, or broken clinic/sensor records before they corrupt analytics or ML models.
- **Automated ETL & BI dashboards:** Turning messy raw CSV/JSON exports into a clean SQLite database with live interactive Streamlit filters and charts for any domain (e-commerce, cricket stats, personal finance, operations).

---

## Bigger Picture: AI Engineering & Microsoft Azure AI-103
- **Why data engineering is 80% of real AI work:** Bad data silently breaks everything downstream. In **Module 3 (Machine Learning)**, messy types, uncleaned outliers, and leaky columns ruin model accuracy. In **Module 6 (RAG)**, duplicate or noisy source documents cause LLM hallucinations. And the 3-line NumPy **cosine similarity** you write in Class 1 is the exact mathematical engine behind **embeddings and vector search** in Modules 5, 6, and 7.
- **Azure AI-103 alignment:** The *Microsoft Certified: Azure AI Apps and Agents Developer Associate (AI-103)* certification requires preparing, validating, indexing, and grounding data before feeding it to Azure AI Search, Azure AI Foundry models, and AI agents. Week 2 builds the core data-preparation, validation, schema-checking, and repeatable pipeline discipline that AI-103 solutions depend on.

---

## Weekend Flow: 4 Mini Applications -> 1 Complete App

| Day | Class | Focus | Mini Application | Core Skill Unlocked |
|---|---|---|---|---|
| **Sat (Day 1)** | Class 1 | NumPy & Pandas Foundations | **Smart Phone Finder** (`02_pandas/03_mini_phone_finder.py`) | CSV/JSON loading + vectorized math + NumPy cosine similarity |
| **Sat (Day 1)** | Class 2 | Data Cleaning, Quality & Validation | **Food Delivery Orders Cleaner** (`03_data_cleaning/03_mini_orders_cleaner.py`) | Dedupe, string/date/range cleaning + `quality_report.json` |
| **Sat (Day 1)** | Class 3 | EDA & Visualization | **YouTube Trending EDA** (`04_eda_and_visualization/03_mini_youtube_eda.py`) | Stats, `groupby`, 3 clean charts + evidence-based findings |
| **Sun (Day 2)** | Class 4 | SQL Joins & Repeatable ETL | **Store ETL CLI** (coming in `day2/`) | SQLite `INNER`/`LEFT JOIN`, `HAVING`, automated ETL |
| **Sun (Day 2)** | Class 5 (TA) | Integration Sprint | **NextWatch** (Streamlit + SQLite + Recommender) | Combine all 4 skills into a resume-ready GitHub app |

---

## Directory Map (Day 1)
```text
week2/
├── README.md
├── SYLLABUS.md                              # Official PSEB Module 2 daily plan (Classes 1 to 5)
├── requirements.txt                         # numpy, pandas, matplotlib, seaborn, streamlit, pytest
└── day1/                                    # Saturday: Classes 1, 2 & 3 (self-contained subject folders)
    ├── 01_numpy/                            # Class 1: NumPy Foundations
    │   ├── 01_intro_and_arrays.py           # What is NumPy, 1D/2D/3D arrays, dtype ladder, masking
    │   ├── 02_common_methods.py             # zeros/ones, arange/linspace, reshape, mean/std, argmax, where
    │   └── 03_vectorization_and_cosine.py   # Vectorized math, 2D vector basics, 100k benchmark, cosine similarity
    ├── 02_pandas/                           # Class 1: Pandas + Mini App 1
    │   ├── data/                            # phones_raw.csv, brands.json
    │   ├── 01_series_and_dataframe.py       # What is pd.Series & pd.DataFrame, shape, columns, dtypes, value_counts
    │   ├── 02_common_methods.py             # read_csv/read_json, head/info, loc/iloc, filter, sort, derived cols
    │   ├── 03_mini_phone_finder.py          # Mini App 1 (CLI): Interactive Smart Phone Finder
    │   ├── lab1_phone_finder.md             # Class 1 short exercise
    │   └── web/                             # Mini App 1 (Web UI): app.py + phone_finder.py
    ├── 03_data_cleaning/                    # Class 2: Cleaning, Validation & Mini App 2
    │   ├── data/                            # delivery_orders_raw.csv (200 messy rows)
    │   ├── 01_cleaning_basics.py            # isna, dropna, fillna, duplicated, strings, dates, numeric casting
    │   ├── 02_outliers_and_validation.py    # IQR outliers, domain rules, before/after counts, no silent drops
    │   ├── 03_mini_orders_cleaner.py        # Mini App 2 (CLI): Food Delivery Orders Cleaner
    │   ├── lab2_orders_cleaner.md           # Class 2 short exercise
    │   └── web/                             # Mini App 2 (Web UI): app.py + orders_cleaner.py
    └── 04_eda_and_visualization/            # Class 3: EDA, Charts & Mini App 3
        ├── data/                            # youtube_trending.csv (150 rows)
        ├── 01_eda_stats_basics.py           # mean/median/quantiles/std, groupby, crosstab, correlation
        ├── 02_charts_basics.py              # Bar, Scatter, Line, Histogram + plain-English Box Plot
        ├── 03_mini_youtube_eda.py           # Mini App 3 (CLI): YouTube Trending EDA
        ├── lab3_youtube_eda.md              # Class 3 short exercise
        └── web/                             # Mini App 3 (Web UI): app.py (live charts + axis toggle)
└── day2/                                    # Sunday: Classes 4 & 5 (SQL, ETL & NextWatch Sprint)
    ├── 01_sql_joins/                        # Class 4: SQLite basics, GROUP BY/HAVING, INNER vs LEFT JOIN
    ├── 02_etl_pipeline/                     # Class 4: Repeatable Store ETL CLI, Web App & lab4_sql_etl.md
    ├── 03_nextwatch_starter/                # Class 5: NextWatch Starter Repo (etl/queries/recommender/app + pytest)
    ├── 04_takehome_karachi_housing/         # Take-Home Exercise: Karachi Housing Finder starter + TODOs + pytest
    └── CLASS-5-PROJECT-BRIEF.md             # User story, acceptance criteria & PSEB rubric
```

---

## Setup & Installation
```bash
# From the repository root (or inside week2/)
python -m venv week2/.venv
source week2/.venv/bin/activate          # Windows Git Bash: source week2/.venv/Scripts/activate

pip install -r week2/requirements.txt
```

## Quick Run Commands (Day 1)
> **Tip:** Every basics script runs **one focused demo block at a time** by default. Uncomment the next `demo_*()` call inside `main()` as you walk through class.

```bash
# Basics scripts (uncomment the next demo_*() inside main() as you teach)
python week2/day1/01_numpy/01_intro_and_arrays.py
python week2/day1/01_numpy/02_common_methods.py
python week2/day1/01_numpy/03_vectorization_and_cosine.py
python week2/day1/02_pandas/01_series_and_dataframe.py
python week2/day1/02_pandas/02_common_methods.py
python week2/day1/03_data_cleaning/01_cleaning_basics.py
python week2/day1/03_data_cleaning/02_outliers_and_validation.py
python week2/day1/04_eda_and_visualization/01_eda_stats_basics.py
python week2/day1/04_eda_and_visualization/02_charts_basics.py

# Mini Application Web UIs (Streamlit — inside each subject's web/ folder)
streamlit run week2/day1/02_pandas/web/app.py
streamlit run week2/day1/03_data_cleaning/web/app.py
streamlit run week2/day1/04_eda_and_visualization/web/app.py
```
