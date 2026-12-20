"""
DeliveryIQ Instructor Reference (Class 5 TA Sprint) - File 1 of 4: pipeline.py
==============================================================================
Completed reference implementation with checkout-safe domain feature engineering
(`estimated_total_mins`) inside a leak-free preprocessing + classifier Pipeline.
"""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

SAFE_FEATURES = [
    "distance_km",
    "item_count",
    "estimated_prep_mins",
    "is_rainy",
    "is_peak_hour",
]
MODEL_FEATURES = SAFE_FEATURES + ["estimated_total_mins"]
TARGET_COL = "is_late"


def add_domain_features(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with checkout-safe derived feature `estimated_total_mins`."""
    out = df.copy()
    # Combine kitchen prep estimate + simple 2 min/km travel estimate (available at checkout).
    out["estimated_total_mins"] = out["estimated_prep_mins"] + 2.0 * out["distance_km"]
    return out


def build_pipeline(classifier=None) -> Pipeline:
    """Wrap numeric imputation + scaling and a classifier in one leak-free Pipeline."""
    if classifier is None:
        classifier = LogisticRegression(max_iter=1000)

    numeric_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    preprocessor = ColumnTransformer([
        ("num", numeric_pipe, MODEL_FEATURES),
    ])
    return Pipeline([
        ("prep", preprocessor),
        ("model", classifier),
    ])
