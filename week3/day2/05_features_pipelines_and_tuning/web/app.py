"""
Week 3, Day 2, Chapter 5 Web App: Messy Loan Pipeline & Tuner (Streamlit)
=========================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run from repo root:
  streamlit run week3/day2/05_features_pipelines_and_tuning/web/app.py

WHAT THIS APP SHOWS:
- Upload `loan_pipeline.csv` (20 messy applicants with missing numbers + text cities).
- Runs leak-free ColumnTransformer + Pipeline with 4-fold StratifiedKFold CV and GridSearchCV.
- Lets you test any brand-new applicant, including leaving credit score blank or typing an
  unseen city like "Quetta" to see SimpleImputer and OneHotEncoder(handle_unknown="ignore") live!
"""

import pandas as pd
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

NUM_COLS = ["income_k", "credit"]
CAT_COLS = ["city"]
TARGET = "approved"
RANDOM_STATE = 42

st.set_page_config(page_title="Loan Pipeline & Tuner", layout="wide")
st.title("Messy Loan Pipeline & GridSearchCV Tuner")
st.caption("Upload loan_pipeline.csv -> leak-free ColumnTransformer + Pipeline -> 4-fold CV & GridSearchCV -> predict.")


def make_preprocessor() -> ColumnTransformer:
    """Build numeric (median + scaler) and categorical (most_frequent + one-hot) preprocessing paths."""
    num_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    cat_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("encode", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer([
        ("num", num_pipe, NUM_COLS),
        ("cat", cat_pipe, CAT_COLS),
    ])


def fit_pipelines(df: pd.DataFrame):
    """Compare LogisticRegression vs GridSearchCV-tuned DecisionTree on 4 stratified folds."""
    X = df[NUM_COLS + CAT_COLS]
    y = df[TARGET]
    cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=RANDOM_STATE)

    log_pipe = Pipeline([
        ("prep", make_preprocessor()),
        ("model", LogisticRegression(max_iter=1000)),
    ])
    log_f1 = float(cross_val_score(log_pipe, X, y, cv=cv, scoring="f1").mean())
    log_pipe.fit(X, y)

    tree_pipe = Pipeline([
        ("prep", make_preprocessor()),
        ("model", DecisionTreeClassifier(random_state=RANDOM_STATE)),
    ])
    param_grid = {
        "model__max_depth": [1, 2, 3, None],
        "model__min_samples_leaf": [1, 2],
    }
    search = GridSearchCV(tree_pipe, param_grid=param_grid, cv=cv, scoring="f1")
    search.fit(X, y)

    scoreboard = pd.DataFrame([
        {"Pipeline": "LogisticRegression", "4-Fold CV F1": round(log_f1, 2), "Selected Settings": "default"},
        {
            "Pipeline": "DecisionTree (GridSearchCV)",
            "4-Fold CV F1": round(float(search.best_score_), 2),
            "Selected Settings": str(search.best_params_),
        },
    ])
    return log_pipe, search, scoreboard


uploaded = st.file_uploader(
    "Upload loan_pipeline.csv (columns: income_k, credit, city, approved)",
    type=["csv"],
)
if uploaded is None:
    st.info(
        "Upload `week3/day2/05_features_pipelines_and_tuning/data/loan_pipeline.csv` above "
        "to run the leak-free Pipeline, compare 4-fold CV scores, and test a new applicant."
    )
    st.stop()

df = pd.read_csv(uploaded)
required_cols = NUM_COLS + CAT_COLS + [TARGET]
missing_cols = [col for col in required_cols if col not in df.columns]
if missing_cols:
    st.error(
        f"`{uploaded.name}` is missing required columns: `{missing_cols}`.\n\n"
        f"Expected columns: `{required_cols}` (upload `loan_pipeline.csv`).\n\n"
        f"Found columns: `{df.columns.tolist()}`"
    )
    st.stop()

log_pipe, search, scoreboard = fit_pipelines(df)

st.info(
    f"Source: `{uploaded.name}` | **{len(df)} applicants** ({int(df.isna().sum().sum())} missing cells) | "
    f"Preprocessing fits separately inside each of the 4 StratifiedKFold folds (zero leakage)."
)

st.subheader("4-Fold StratifiedKFold CV Comparison")
st.dataframe(scoreboard, width="stretch", hide_index=True)

st.divider()
st.subheader("Test a Brand-New Applicant (Even With Missing Credit or an Unseen City!)")
c1, c2, c3 = st.columns(3)
with c1:
    income_k = st.slider("Monthly income (PKR thousands)", 30, 150, 95, 5)
with c2:
    leave_credit_blank = st.checkbox("Simulate missing credit score (None)", value=False)
    credit = None if leave_credit_blank else st.slider("Credit score", 500, 820, 710, 10)
with c3:
    city = st.selectbox("City (try 'Quetta' = unseen!)", ["Karachi", "Lahore", "Islamabad", "Quetta"])

new_row = pd.DataFrame([{"income_k": income_k, "credit": credit, "city": city}])
prob = float(log_pipe.predict_proba(new_row)[0][1])
decision = "APPROVED (1)" if prob >= 0.50 else "REJECTED (0)"

m1, m2 = st.columns(2)
m1.metric("Logistic Pipeline P(approved)", f"{prob:.1%}")
m2.metric("Decision (bar = 50%)", decision)

with st.expander("View Uploaded 20-Row Messy Dataset"):
    st.dataframe(df, width="stretch", hide_index=True)
