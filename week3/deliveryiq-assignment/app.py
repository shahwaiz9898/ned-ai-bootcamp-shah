"""
DeliveryIQ - File 4 of 4: app.py
================================
Run (after train.py):
  streamlit run app.py

TODO 4 (done): batch CSV upload with a results table, summary counts,
a download button, and the Model Card shown in the app.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from pipeline import SAFE_FEATURES
from predict import ARTIFACT_PATH, DEFAULT_CUTOFF, load_model, score_dataframe, score_order

st.set_page_config(page_title="DeliveryIQ", layout="wide")
st.title("DeliveryIQ: QuickBite Late-Delivery Warning App")
st.caption("Loads the saved `deliveryiq_v1.joblib` pipeline and validates every order before scoring.")

if not ARTIFACT_PATH.exists():
    st.error("Model artifact not found. Run `python train.py` first.")
    st.stop()


@st.cache_resource
def get_model():
    """Load the saved joblib pipeline once per Streamlit session."""
    return load_model()


model = get_model()
threshold = st.slider("Warning probability cutoff (chosen on validation)", 0.10, 0.90, DEFAULT_CUTOFF, 0.05)

# ---------------- Single order ----------------
st.subheader("1. Score one order")
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    distance_km = st.number_input("Distance (km)", min_value=0.5, max_value=30.0, value=6.5, step=0.5)
with col2:
    item_count = st.number_input("Items", min_value=1, max_value=20, value=3, step=1)
with col3:
    estimated_prep_mins = st.number_input("Est. prep (min)", min_value=2, max_value=60, value=11, step=1)
with col4:
    is_rainy = st.selectbox("Rainy?", [0, 1], index=1)
with col5:
    is_peak_hour = st.selectbox("Peak hour?", [0, 1], index=1)

result = score_order(
    {
        "distance_km": distance_km,
        "item_count": item_count,
        "estimated_prep_mins": estimated_prep_mins,
        "is_rainy": is_rainy,
        "is_peak_hour": is_peak_hour,
    },
    threshold=threshold,
    model=model,
)

label = "WARN: High Late Risk" if result["warn_late"] else "On Time (No Warning)"
m1, m2 = st.columns(2)
m1.metric("Predicted Late Probability", f"{result['prob_late']:.1%}")
m2.metric(f"Decision (cutoff = {threshold:.0%})", label)

# ---------------- TODO 4: batch CSV upload ----------------
st.divider()
st.subheader("2. Score many orders (CSV upload)")
st.caption(f"The CSV needs these columns: {', '.join(SAFE_FEATURES)}. Try `data/new_orders_with_errors.csv`.")

uploaded = st.file_uploader("Upload orders CSV", type=["csv"])
if uploaded is not None:
    try:
        orders = pd.read_csv(uploaded)
    except Exception as err:  # broken or empty file
        st.error(f"Could not read this file as CSV: {err}")
        st.stop()

    missing = [c for c in SAFE_FEATURES if c not in orders.columns]
    if missing:
        st.error(f"Missing columns: {missing}. Found: {orders.columns.tolist()}")
    elif orders.empty:
        st.warning("The file has no rows.")
    else:
        scored = score_dataframe(orders, threshold=threshold, model=model)
        rejected = scored["status"].str.startswith("REJECTED")
        warned = scored["warn_late"] & ~rejected

        c1, c2, c3 = st.columns(3)
        c1.metric("Orders scored", int((~rejected).sum()))
        c2.metric("Late warnings", int(warned.sum()))
        c3.metric("Rejected (bad input)", int(rejected.sum()))

        st.dataframe(scored, width="stretch", hide_index=True)
        if rejected.any():
            st.warning("Some rows were rejected before reaching the model. See the `status` column.")

        st.download_button(
            "Download results CSV",
            scored.to_csv(index=False).encode("utf-8"),
            file_name="deliveryiq_scored_orders.csv",
            mime="text/csv",
        )

# ---------------- Model card ----------------
st.divider()
model_card_path = Path(__file__).resolve().parent / "MODEL_CARD.md"
with st.expander("View Model Card"):
    st.markdown(model_card_path.read_text(encoding="utf-8"))
