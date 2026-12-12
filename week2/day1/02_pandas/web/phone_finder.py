"""Pure NumPy/Pandas similarity engine for the Smart Phone Finder app."""

import numpy as np
import pandas as pd

FEATURE_COLS = ["price_pkr", "ram_gb", "storage_gb", "battery_mah", "camera_mp"]


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Return similarity between two numeric vectors on a 0.0 to 1.0 scale."""
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def normalize_matrix(matrix: np.ndarray) -> np.ndarray:
    """Scale each column to 0..1 so big numbers (price) do not drown out RAM."""
    col_min = matrix.min(axis=0)
    col_max = matrix.max(axis=0)
    span = np.where(col_max - col_min == 0, 1.0, col_max - col_min)
    return (matrix - col_min) / span


def find_similar_phones(df: pd.DataFrame, target_model: str, top_n: int = 3) -> pd.DataFrame:
    """Find top_n phones most similar to target_model using NumPy cosine similarity."""
    matches = df[df["model"].str.lower() == target_model.lower()]
    if matches.empty:
        raise ValueError(f"Phone '{target_model}' not found.")

    target_idx = matches.index[0]
    raw_matrix = df[FEATURE_COLS].to_numpy(dtype=np.float64)
    norm_matrix = normalize_matrix(raw_matrix)
    target_vec = norm_matrix[target_idx]

    scores = [
        -1.0 if idx == target_idx else cosine_similarity(target_vec, norm_matrix[idx])
        for idx in range(len(df))
    ]
    result = df.copy()
    result["match_pct"] = (np.array(scores) * 100).round(1)
    return result[result["match_pct"] >= 0].sort_values(by="match_pct", ascending=False).head(top_n)
