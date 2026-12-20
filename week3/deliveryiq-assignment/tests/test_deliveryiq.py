"""Unit tests for DeliveryIQ."""

import sys
from pathlib import Path

import pandas as pd
import pytest
from pydantic import ValidationError

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import pipeline  # noqa: E402
import predict  # noqa: E402
import train  # noqa: E402

GOOD_ORDER = {"distance_km": 6.8, "item_count": 3, "estimated_prep_mins": 11, "is_rainy": 1, "is_peak_hour": 1}


@pytest.fixture(scope="module")
def scoreboard():
    """Train once for all tests in this file."""
    return train.train_and_save()


def test_train_saves_model_and_compares_baseline(scoreboard):
    """train.py saves the model and compares the baseline against 2+ real models."""
    assert train.ARTIFACT_PATH.exists()
    assert "DummyClassifier" in scoreboard["Model"].tolist()
    assert len(scoreboard) >= 3


def test_fresh_predict_returns_probability(scoreboard):
    """A freshly loaded model returns a probability between 0 and 1."""
    res = predict.score_order(GOOD_ORDER, threshold=0.35)
    assert 0.0 <= res["prob_late"] <= 1.0


def test_domain_feature_uses_checkout_info_only():
    """TODO 1: estimated_total_mins = prep + 2 * distance."""
    df = pipeline.add_domain_features(pd.DataFrame([GOOD_ORDER]))
    assert df.loc[0, "estimated_total_mins"] == pytest.approx(11 + 2 * 6.8)


def test_invalid_order_rejected():
    """Pydantic rejects negative distance before reaching the model."""
    with pytest.raises(ValidationError):
        predict.score_order({**GOOD_ORDER, "distance_km": -5.0})


def test_batch_rejects_bad_rows_without_crashing(scoreboard):
    """TODO 3: bad rows are marked REJECTED, good rows are still scored."""
    df = pd.DataFrame([
        GOOD_ORDER,
        {**GOOD_ORDER, "distance_km": -5.0},
        {**GOOD_ORDER, "item_count": 0},
        {**GOOD_ORDER, "estimated_prep_mins": None},
    ])
    scored = predict.score_dataframe(df)
    assert scored["status"].tolist()[0] == "OK"
    assert all(s.startswith("REJECTED") for s in scored["status"].tolist()[1:])
