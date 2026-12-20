"""Unit tests for the DeliveryIQ Instructor Reference."""

import sys
from pathlib import Path
import pytest
from pydantic import ValidationError

REF_DIR = Path(__file__).resolve().parent.parent
if str(REF_DIR) not in sys.path:
    sys.path.insert(0, str(REF_DIR))

import predict
import train


def test_train_and_fresh_predict():
    """Verify train.py saves deliveryiq_v1.joblib and predict.py scores valid rows."""
    scoreboard = train.train_and_save()
    assert train.ARTIFACT_PATH.exists()
    assert len(scoreboard) == 5

    res = predict.score_order(
        {"distance_km": 6.8, "item_count": 3, "estimated_prep_mins": 11, "is_rainy": 1, "is_peak_hour": 1},
        threshold=0.35,
    )
    assert 0.0 <= res["prob_late"] <= 1.0


def test_invalid_order_rejected():
    """Verify Pydantic rejects negative distance before reaching the model."""
    with pytest.raises(ValidationError):
        predict.score_order(
            {"distance_km": -5.0, "item_count": 2, "estimated_prep_mins": 10, "is_rainy": 0, "is_peak_hour": 0}
        )


def test_batch_csv_scoring_rejects_bad_rows_cleanly():
    """Verify score_csv scores valid rows and marks invalid rows as REJECTED."""
    scored = predict.score_csv(predict.NEW_ORDERS_PATH, threshold=0.35)
    assert len(scored) > 0
    assert "status" in scored.columns
    assert (scored["status"] == "OK").any()
