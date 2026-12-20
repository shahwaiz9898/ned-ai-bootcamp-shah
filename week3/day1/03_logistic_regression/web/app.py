"""
Week 3, Day 1, Chapter 3 Web App: Student Pass/Fail Predictor (Streamlit)
=========================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run from repo root:
  streamlit run week3/day1/03_logistic_regression/web/app.py

WHAT THIS APP SHOWS:
- Upload `student_pass_fail.csv` (16 students: hours, attendance -> passed 0/1).
- Trains LogisticRegression on a stratified 12 train / 4 validation split.
- Lets you test any brand-new student AND slide the decision cutoff (e.g. 0.50 vs 0.20)
  to see how probabilities turn into PASS / FAIL decisions without retraining.
"""

import pandas as pd
import streamlit as st
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

FEATURES = ["hours", "attendance"]
TARGET = "passed"

st.set_page_config(page_title="Student Pass/Fail Predictor", layout="wide")
st.title("Student Pass/Fail Predictor (Logistic Regression)")
st.caption("Upload student data -> stratified split -> LogisticRegression -> predict probability & tune cutoff.")


def train_logistic(df: pd.DataFrame):
    """Split 75/25 with stratify=y, fit LogisticRegression on train rows, and return validation probs."""
    X = df[FEATURES]
    y = df[TARGET]
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)

    # Pull out row[1] = P(pass) for every validation student (because model.classes_ is [0, 1]):
    val_probs = [float(row[1]) for row in model.predict_proba(X_val)]
    return model, y_val, val_probs, (len(X_train), len(X_val))


uploaded = st.file_uploader(
    "Upload student_pass_fail.csv (columns: hours, attendance, passed)",
    type=["csv"],
)
if uploaded is None:
    st.info(
        "Upload `week3/day1/03_logistic_regression/data/student_pass_fail.csv` above "
        "to train LogisticRegression, predict Pass/Fail, and tune the cutoff."
    )
    st.stop()

df = pd.read_csv(uploaded)
required_cols = FEATURES + [TARGET]
missing_cols = [col for col in required_cols if col not in df.columns]
if missing_cols:
    st.error(
        f"`{uploaded.name}` is missing required columns: `{missing_cols}`.\n\n"
        f"Expected columns: `{required_cols}` (upload `student_pass_fail.csv`).\n\n"
        f"Found columns: `{df.columns.tolist()}`"
    )
    st.stop()

model, y_val, val_probs, (n_train, n_val) = train_logistic(df)

st.info(
    f"Source: `{uploaded.name}` | **{len(df)} students** "
    f"(stratified split: {n_train} train / {n_val} validation) | "
    f"`model.classes_` = `{model.classes_.tolist()}` (index 1 = Pass)."
)

# Live inputs for predicting a brand-new student + decision cutoff slider:
col1, col2, col3 = st.columns(3)
with col1:
    hours = st.slider("Study hours / day", 0.0, 10.0, 5.0, 0.5)
with col2:
    attendance = st.slider("Attendance (%)", 40, 100, 78, 1)
with col3:
    cutoff = st.slider("Decision cutoff (bar for PASS)", 0.10, 0.90, 0.50, 0.05)

new_student = pd.DataFrame([{"hours": hours, "attendance": attendance}])
raw_row = model.predict_proba(new_student)[0]  # [P(fail), P(pass)]
pass_prob = float(raw_row[1])
decision = "PASS (1)" if pass_prob >= cutoff else "FAIL (0)"

m1, m2, m3 = st.columns(3)
m1.metric("Chance of Pass (row[1])", f"{pass_prob:.1%}")
m2.metric("Chance of Fail (row[0])", f"{float(raw_row[0]):.1%}")
m3.metric(f"Decision (at cutoff {cutoff:.2f})", decision)

# Validation Confusion Matrix & Metrics at the currently selected cutoff:
val_preds = [1 if prob >= cutoff else 0 for prob in val_probs]
tn, fp, fn, tp = confusion_matrix(y_val, val_preds, labels=[0, 1]).ravel()

st.subheader(f"Validation Results on {n_val} Held-Out Students (at cutoff {cutoff:.2f})")
metrics_df = pd.DataFrame([{
    "TN (True Negative)": int(tn),
    "FP (False Positive)": int(fp),
    "FN (False Negative)": int(fn),
    "TP (True Positive)": int(tp),
    "Precision": round(precision_score(y_val, val_preds, zero_division=0), 2),
    "Recall": round(recall_score(y_val, val_preds, zero_division=0), 2),
    "F1": round(f1_score(y_val, val_preds, zero_division=0), 2),
}])
st.dataframe(metrics_df, width="stretch", hide_index=True)

with st.expander("View Uploaded 16-Student Dataset"):
    st.dataframe(df, width="stretch", hide_index=True)
