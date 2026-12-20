"""
Week 3, Day 1, Chapter 2 Web App: Student Exam Score Predictor (Streamlit)
========================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run from repo root:
  streamlit run week3/day1/02_linear_regression/web/app.py

WHAT THIS APP SHOWS:
- Loads the 20-row messy CSV (`student_performance_messy.csv`), cleans duplicates,
  text formats ('hrs', '%', '/100', 'eighty'), and impossible values -> 16 clean rows.
- Splits 80/20 BEFORE filling missing inputs with training medians only (zero leakage).
- Lets students adjust study hours, attendance, previous score, and sleep hours
  to see the live LinearRegression prediction and learned weights.
"""

from pathlib import Path
import pandas as pd
import streamlit as st
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "student_performance_messy.csv"
FEATURES = ["study_hours", "attendance", "previous_score"]
TARGET = "exam_score"

st.set_page_config(page_title="Student Exam Score Predictor", layout="wide")
st.title("Student Exam Score Predictor (Linear Regression)")
st.caption("Week 2 cleaning -> 80/20 split -> zero-leakage median fill -> DummyRegressor vs LinearRegression.")


def clean_student_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Drop duplicates, fix text formats, remove impossible values, and drop missing targets."""
    df = raw_df.drop_duplicates().copy()
    df["study_hours"] = df["study_hours"].astype(str).str.replace("hrs", "", regex=False).str.strip()
    df["attendance"] = df["attendance"].astype(str).str.replace("%", "", regex=False).str.strip()
    df["previous_score"] = (
        df["previous_score"]
        .astype(str)
        .str.replace("/100", "", regex=False)
        .str.replace("eighty", "80", case=False, regex=False)
        .str.strip()
    )
    for col in FEATURES + [TARGET]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=[TARGET])

    valid = (
        (df["study_hours"].isna() | df["study_hours"].between(0, 24))
        & (df["attendance"].isna() | df["attendance"].between(0, 100))
        & (df["previous_score"].isna() | df["previous_score"].between(0, 100))
        & df[TARGET].between(0, 100)
    )
    return df[valid].reset_index(drop=True)


def train_models(raw_df: pd.DataFrame):
    """Clean the uploaded/default CSV, split 80/20, impute with train medians only, and fit both models."""
    clean_df = clean_student_data(raw_df)

    X_train, X_test, y_train, y_test = train_test_split(
        clean_df[FEATURES], clean_df[TARGET], test_size=0.20, random_state=42
    )
    medians = X_train.median()
    X_train = X_train.fillna(medians)
    X_test = X_test.fillna(medians)

    dummy = DummyRegressor(strategy="median").fit(X_train, y_train)
    linear = LinearRegression().fit(X_train, y_train)

    scoreboard = pd.DataFrame([
        {
            "Model": "DummyRegressor (median)",
            "Test MAE (marks)": round(mean_absolute_error(y_test, dummy.predict(X_test)), 2),
            "Test RMSE (marks)": round(root_mean_squared_error(y_test, dummy.predict(X_test)), 2),
            "Test R^2": round(r2_score(y_test, dummy.predict(X_test)), 2),
        },
        {
            "Model": "LinearRegression",
            "Test MAE (marks)": round(mean_absolute_error(y_test, linear.predict(X_test)), 2),
            "Test RMSE (marks)": round(root_mean_squared_error(y_test, linear.predict(X_test)), 2),
            "Test R^2": round(r2_score(y_test, linear.predict(X_test)), 2),
        },
    ])
    # Build a clean display table with missing inputs filled using the training medians (zero leakage).
    filled_df = clean_df.copy()
    filled_df[FEATURES] = filled_df[FEATURES].fillna(medians).round(1)
    return filled_df, linear, scoreboard, (len(X_train), len(X_test))


uploaded = st.file_uploader(
    "Upload student CSV (e.g., week3/day1/02_linear_regression/data/student_performance_messy.csv)",
    type=["csv"],
)
if uploaded is None:
    st.info("Upload `student_performance_messy.csv` above to clean the data, train LinearRegression, and predict scores.")
    st.stop()

raw_df = pd.read_csv(uploaded)
source_name = uploaded.name

clean_df, model, scoreboard, (n_train, n_test) = train_models(raw_df)

st.info(
    f"Source: `{source_name}` | Loaded **{len(raw_df)} raw rows** -> cleaned to **{len(clean_df)} valid rows** "
    f"(80/20 split: {n_train} train / {n_test} test)."
)

col1, col2, col3 = st.columns(3)
with col1:
    study_hours = st.slider("Study hours / day", 0.0, 12.0, 6.0, 0.5)
with col2:
    attendance = st.slider("Attendance (%)", 40, 100, 90, 2)
with col3:
    previous_score = st.slider("Previous score (/100)", 30, 100, 75, 1)

row = pd.DataFrame([{
    "study_hours": study_hours,
    "attendance": attendance,
    "previous_score": previous_score,
}])
pred = max(0.0, min(100.0, float(model.predict(row)[0])))
st.metric("Predicted Exam Score", f"{pred:.1f} / 100")

st.subheader("Baseline vs LinearRegression (4 Held-Out Test Students)")
st.dataframe(scoreboard, width="stretch", hide_index=True)

with st.expander("View Cleaned & Imputed Dataset (missing inputs filled with training medians)"):
    st.dataframe(clean_df, width="stretch", hide_index=True)
