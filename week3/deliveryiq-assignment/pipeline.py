"""
DeliveryIQ - File 1 of 4: pipeline.py
=====================================
Builds the leak-free preprocessing + classifier Pipeline.

TODO 1 (done): added the checkout-safe domain feature `estimated_total_mins`.
"""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Raw inputs we know at checkout (the order screen gives us these).
SAFE_FEATURES = [
    "distance_km",
    "item_count",
    "estimated_prep_mins",
    "is_rainy",
    "is_peak_hour",
]

# Extra features we CALCULATE from the safe inputs, so they are also known at checkout.
DERIVED_FEATURES = ["estimated_total_mins"]

# Everything the model actually sees.
MODEL_FEATURES = SAFE_FEATURES + DERIVED_FEATURES

TARGET_COL = "is_late"

# Rough riding speed used in the feature: about 2 minutes per km.
MINS_PER_KM = 2


def add_domain_features(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with checkout-safe derived features added."""
    out = df.copy()
    # TODO 1: estimated total time = cooking time + riding time.
    # Uses only checkout information. NOT actual_prep_mins or delivery_mins,
    # because those are only known after delivery (that would leak the answer).
    out["estimated_total_mins"] = out["estimated_prep_mins"] + MINS_PER_KM * out["distance_km"]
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
