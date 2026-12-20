"""
Week 3, Day 2, Chapter 7 Web App: Saved Pipeline & Fairness Audit (Streamlit)
=============================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run from repo root:
  streamlit run week3/day2/07_inference_and_responsible_ml/web/app.py

WHAT THIS APP SHOWS:
- Upload `audit_orders.csv` (12 orders across North & South zones with a PII column).
- Drops PII (`customer_phone`), saves & reloads a joblib Pipeline, shows the North vs South
  Recall gap, and lets you test the input check live (try entering -5 km!).
"""

from pathlib import Path
import joblib
import pandas as pd
import streamlit as st
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ARTIFACT_PATH = Path(__file__).resolve().parent.parent / "artifacts" / "audit_pipeline.joblib"
FEATURES = ["distance_km", "is_rainy"]
REQUIRED_COLS = ["zone", "distance_km", "is_rainy", "actual_late", "pred_late"]

st.set_page_config(page_title="Saved Pipeline & Fairness Audit", layout="wide")
st.title("Saved Pipeline, Input Validation & Fairness Audit")
st.caption("Upload audit_orders.csv -> drop PII -> save/reload joblib Pipeline -> check North vs South fairness.")

uploaded = st.file_uploader(
    "Upload audit_orders.csv (columns: customer_phone, zone, distance_km, is_rainy, actual_late, pred_late)",
    type=["csv"],
)
if uploaded is None:
    st.info(
        "Upload `week3/day2/07_inference_and_responsible_ml/data/audit_orders.csv` above "
        "to run the privacy check, subgroup fairness audit, and saved-model input validator."
    )
    st.stop()

raw_df = pd.read_csv(uploaded)
missing_cols = [col for col in REQUIRED_COLS if col not in raw_df.columns]
if missing_cols:
    st.error(
        f"`{uploaded.name}` is missing required columns: `{missing_cols}`.\n\n"
        f"Expected columns: `{REQUIRED_COLS}` (upload `audit_orders.csv`)."
    )
    st.stop()

# 1. Privacy check: drop PII before training!
safe_df = raw_df.drop(columns=["customer_phone"], errors="ignore")
st.success(f"Privacy check: dropped PII column `customer_phone`. Safe columns: `{safe_df.columns.tolist()}`")

# 2. Train once, save with joblib, and reload:
pipe = Pipeline([
    ("scale", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000)),
])
pipe.fit(safe_df[FEATURES], safe_df["actual_late"])
ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(pipe, ARTIFACT_PATH)
reloaded = joblib.load(ARTIFACT_PATH)

# 3. Subgroup Fairness Audit (North vs South):
st.subheader("Subgroup Fairness Audit (North vs South)")
overall_recall = recall_score(safe_df["actual_late"], safe_df["pred_late"])
st.metric("Overall Recall (hides the North vs South gap!)", f"{overall_recall:.0%}")
fair_rows = [
    {"Zone": zone, "Orders": len(grp), "Recall": f"{recall_score(grp['actual_late'], grp['pred_late']):.0%}"}
    for zone, grp in safe_df.groupby("zone")
]
st.dataframe(pd.DataFrame(fair_rows), width="stretch", hide_index=True)

# 4. Simple input check before calling the saved Pipeline:
st.divider()
st.subheader("Live Input Check Before .predict_proba() (Try Entering -5 km!)")
c1, c2 = st.columns(2)
with c1:
    distance_km = st.number_input("Distance (km) (must be 0 < km <= 50)", value=6.5, step=1.0)
with c2:
    is_rainy = st.selectbox("Is it raining? (1 = yes, 0 = no)", [0, 1], index=1)

if not (0 < distance_km <= 50):
    st.error("REJECTED before reaching the model: distance_km must be greater than 0 and at most 50.")
else:
    prob = float(reloaded.predict_proba(pd.DataFrame([{"distance_km": distance_km, "is_rainy": is_rainy}]))[0][1])
    st.metric("VALID Order -> Reloaded joblib Pipeline P(late)", f"{prob:.1%}")

with st.expander("View Safe (PII-Removed) Audit Dataset"):
    st.dataframe(safe_df, width="stretch", hide_index=True)

model_card_path = Path(__file__).resolve().parent.parent / "MODEL_CARD.md"
if model_card_path.exists():
    with st.expander("View Sample Model Card (MODEL_CARD.md)"):
        st.markdown(model_card_path.read_text(encoding="utf-8"))
