"""
Week 3, Day 1, Chapter 4 Web App: Loan Approval Predictor (Trees & Random Forest)
===============================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run from repo root:
  streamlit run week3/day1/04_trees_and_random_forest/web/app.py

WHAT THIS APP SHOWS:
- Upload `loan_applicants.csv` (16 applicants: income_k, credit_score -> approved 0/1).
- Lets you compare DecisionTree (1 readable if/else flowchart) vs RandomForest (50 trees voting).
- Shows the exact learned Decision Tree rules, Train vs Validation F1 scores, and a live prediction
  for any brand-new loan applicant.
"""

import pandas as pd
import streamlit as st
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

FEATURES = ["income_k", "credit_score"]
TARGET = "approved"
TEST_SIZE = 0.25
RANDOM_STATE = 42

st.set_page_config(page_title="Loan Approval Predictor", layout="wide")
st.title("Loan Approval Predictor (Decision Tree & Random Forest)")
st.caption("Upload loan_applicants.csv -> stratified split -> compare 4 models -> inspect tree rules & predict.")


def train_models(df: pd.DataFrame, max_depth: int | None):
    """Split 75/25 stratified, fit 4 classifiers, and return scoreboard + fitted tree & forest."""
    X = df[FEATURES]
    y = df[TARGET]
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    models = [
        ("DummyClassifier (baseline)", DummyClassifier(strategy="most_frequent")),
        ("LogisticRegression", LogisticRegression(max_iter=1000)),
        ("DecisionTree (1 tree)", DecisionTreeClassifier(max_depth=max_depth, random_state=RANDOM_STATE)),
        ("RandomForest (50 trees)", RandomForestClassifier(n_estimators=50, random_state=RANDOM_STATE)),
    ]

    rows = []
    fitted = {}
    for name, model in models:
        model.fit(X_train, y_train)
        fitted[name] = model
        train_f1 = f1_score(y_train, model.predict(X_train), zero_division=0)
        val_f1 = f1_score(y_val, model.predict(X_val), zero_division=0)
        rows.append({
            "Model": name,
            "Train F1": round(train_f1, 2),
            "Validation F1": round(val_f1, 2),
        })

    return pd.DataFrame(rows), fitted["DecisionTree (1 tree)"], fitted["RandomForest (50 trees)"], (len(X_train), len(X_val))


uploaded = st.file_uploader(
    "Upload loan_applicants.csv (columns: income_k, credit_score, approved)",
    type=["csv"],
)
if uploaded is None:
    st.info(
        "Upload `week3/day1/04_trees_and_random_forest/data/loan_applicants.csv` above "
        "to train DecisionTree & RandomForest, view the learned rules, and test new applicants."
    )
    st.stop()

df = pd.read_csv(uploaded)
required_cols = FEATURES + [TARGET]
missing_cols = [col for col in required_cols if col not in df.columns]
if missing_cols:
    st.error(
        f"`{uploaded.name}` is missing required columns: `{missing_cols}`.\n\n"
        f"Expected columns: `{required_cols}` (upload `loan_applicants.csv`).\n\n"
        f"Found columns: `{df.columns.tolist()}`"
    )
    st.stop()

depth_choice = st.selectbox("DecisionTree max_depth (how many nested if/else levels?)", [1, 2, 3, "Unlimited"], index=1)
max_depth = None if depth_choice == "Unlimited" else int(depth_choice)

scoreboard, tree_model, forest_model, (n_train, n_val) = train_models(df, max_depth)

st.info(
    f"Source: `{uploaded.name}` | **{len(df)} applicants** "
    f"(stratified split: {n_train} train / {n_val} validation)."
)

# Live inputs for predicting a brand-new loan applicant + approval cutoff slider:
col1, col2, col3 = st.columns(3)
with col1:
    income_k = st.slider("Monthly income (PKR thousands)", 30, 150, 85, 5)
with col2:
    credit_score = st.slider("Credit score (300 to 850)", 450, 820, 710, 10)
with col3:
    cutoff = st.slider("Approval cutoff (bar for APPROVED)", 0.10, 0.90, 0.50, 0.05)

# Explicitly show the approval rule on screen (just like the Logistic Regression cutoff app):
st.caption(f"Approval rule: if P(approved) >= {cutoff:.0%} -> APPROVED (1), else REJECTED (0).")

new_applicant = pd.DataFrame([{"income_k": income_k, "credit_score": credit_score}])
tree_prob = float(tree_model.predict_proba(new_applicant)[0][1])
tree_pred = 1 if tree_prob >= cutoff else 0
forest_prob = float(forest_model.predict_proba(new_applicant)[0][1])
forest_pred = 1 if forest_prob >= cutoff else 0

m1, m2, m3 = st.columns(3)
m1.metric(
    "DecisionTree (1 tree)",
    "APPROVED (1)" if tree_pred == 1 else "REJECTED (0)",
    delta=f"P(approve) = {tree_prob:.0%}",
)
m2.metric("RandomForest Vote (% Approve)", f"{forest_prob:.0%}")
m3.metric(
    f"RandomForest Decision (bar = {cutoff:.0%})",
    "APPROVED (1)" if forest_pred == 1 else "REJECTED (0)",
)

st.subheader("Model Comparison (Same Train / Validation Split)")
st.caption(
    "Why do LogisticRegression, DecisionTree, and RandomForest all tie at 1.00 here? "
    "This 16-row table is tiny (4 validation rows) and completely clean with zero noisy exceptions. "
    "To see the live difference between a single tree and a 50-tree forest, set Monthly income = 60 and "
    "Credit score = 640 above: DecisionTree jumps sharply between 0% and 100%, while RandomForest gives a mixed committee vote."
)
st.dataframe(scoreboard, width="stretch", hide_index=True)

st.subheader(f"Learned if/else Rules (DecisionTree max_depth={depth_choice})")
approved_rows = df[df[TARGET] == 1]
if not approved_rows.empty:
    min_income = int(approved_rows["income_k"].min())
    min_credit = int(approved_rows["credit_score"].min())
    st.info(
        f"**Criteria in uploaded data:** every approved applicant has "
        f"`income_k >= {min_income}k` **AND** `credit_score >= {min_credit}`. "
        f"The tree below learns split points in the gap between rejected and approved training rows."
    )
rules = export_text(tree_model, feature_names=FEATURES, class_names=["REJECTED (0)", "APPROVED (1)"])
st.code(rules, language="text")

with st.expander("View Uploaded Dataset"):
    st.dataframe(df, width="stretch", hide_index=True)
