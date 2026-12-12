# Module 2 Syllabus: Data Analysis & Engineering

Official PSEB / NED University AI Engineering Bootcamp curriculum alignment for Week 2 (4 Trainer-led classes + 1 TA-led project class).

- **Day 1 (Saturday):** Classes 1, 2, and 3
- **Day 2 (Sunday):** Class 4 + Class 5 (TA-led Integration Sprint)
- **Target Certification Alignment:** Microsoft Certified: Azure AI Apps and Agents Developer Associate (**AI-103**) — Data preparation, validation, and processing foundations for Azure AI Search, Foundry models, and agent apps.

---

## Class 1 (Trainer-Led, Day 1): Data Workflow Foundations, NumPy & Pandas
- **Learning Outcomes:** Load tabular data; inspect DataFrames; select, filter, and transform columns; use NumPy and Pandas for common data tasks.
- **Topics Covered:**
  - Data analysis vs data engineering: roles and workflow
  - Structured data: rows, columns, schema, data types
  - NumPy arrays, shapes, indexing, and vectorized operations (loop vs vectorized benchmark)
  - Pandas Series and DataFrames
  - Read CSV and JSON; inspect `head()`, `info()`, `describe()`
  - Select columns and rows with `loc` / `iloc`
  - Filtering, sorting, derived columns, and type conversion
  - Reproducible scripts and clear code structure
- **Deliverable:** Script loads a dataset, performs at least three transformations, compares loop vs vectorized math, and notes dataset columns and quality issues.

## Class 2 (Trainer-Led, Day 1): Data Cleaning, Quality & Validation
- **Learning Outcomes:** Identify missing, duplicate, inconsistent, and invalid data; apply cleaning rules; validate assumptions and document data-quality decisions.
- **Topics Covered:**
  - Common data-quality issues: missing, duplicate, inconsistent values
  - Missing-value inspection and handling (`isna()`, `dropna()`, `fillna()`)
  - Duplicate detection and removal (`duplicated()`, `drop_duplicates()`)
  - String cleanup: whitespace, casing, standardized categories
  - Date parsing and numeric conversion (`pd.to_datetime()`, `pd.to_numeric()`, `astype()`)
  - Outlier detection: IQR and domain rules
  - Data validation: ranges, allowed values, required fields
  - Before/after row counts and cleaning logs; avoid silent data loss and explain assumptions
- **Deliverable:** Cleaned dataset plus a brief quality report showing issues found, actions taken, before/after counts, and remaining limitations.

## Class 3 (Trainer-Led, Day 1): Exploratory Data Analysis & Visualization
- **Learning Outcomes:** Summarize distributions and relationships; choose appropriate charts; communicate findings while distinguishing evidence from assumptions.
- **Topics Covered:**
  - Questions-first EDA and hypothesis framing
  - Descriptive statistics: mean, median, quantiles, standard deviation
  - Grouping and aggregation with `groupby()`
  - `value_counts()` and `crosstab()`
  - Correlation: interpretation and limitations (correlation != causation)
  - Histograms, bar charts, scatter plots, box plots, line charts
  - Chart selection, labels, titles, and readable scales (avoiding misleading axes)
  - Matplotlib and Seaborn basics
  - Turning observations into concise, evidence-based findings
- **Deliverable:** EDA script with summary statistics, at least three appropriate visualizations, and three evidence-based findings citing specific numbers.

## Class 4 (Trainer-Led, Day 2): SQL for Analysis, Data Joins & Simple Pipelines
- **Learning Outcomes:** Query and aggregate data with SQL; join related tables; move data between CSV/Pandas and SQLite; structure a repeatable data-preparation workflow.
- **Topics Covered:**
  - Relational tables, primary keys, and foreign keys
  - `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, `GROUP BY`, aggregates, `HAVING`
  - `INNER JOIN` and `LEFT JOIN`; `NULL` handling and common join mistakes
  - SQLite from Python with parameterized queries; reading SQL into Pandas
  - ETL/ELT concepts, reusable pipeline steps, config, logging, file paths, and data lineage
- **Deliverable:** Working SQL join and aggregation queries + a repeatable Python ETL script that reads raw data, transforms it, and writes clean outputs.

## Class 5 (TA-Led Sprint, Day 2): Project: Reproducible Data Quality & Insights Pipeline (`NextWatch`)
- **Required Deliverables:**
  - Raw input preserved separately from cleaned output (`data/raw/` vs `data/cleaned/`)
  - Reproducible cleaning and validation pipeline + data-quality summary (`quality_report.json`)
  - SQLite join / `HAVING` query powering filtered views
  - At least three visualizations + interactive Streamlit dashboard with filters
  - `README.md` with setup/run instructions + clear explanation of at least three findings
- **Optional Stretch:** `pytest` automated validation tests, FastAPI summary/recommendation endpoint, or CLI arguments (`argparse`).
- **Suggested Grading Rubric:** Correctness & reproducibility 25% | Cleaning & validation 20% | Analysis & visualization 20% | Dashboard usability 15% | Code & docs 10% | Explanation & demo 10%.
