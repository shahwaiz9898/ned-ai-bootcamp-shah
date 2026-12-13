"""
NextWatch Starter — Step 3: NumPy Cosine Similarity Recommender
=======================================================================
Reuse your 3-line NumPy cosine similarity function from Day 1 Class 1!
"""

import json
import numpy as np
import pandas as pd


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """How similar two number lists are: 1.0 = same pattern, 0.0 = nothing in common."""
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:  # an all-zero vector would mean dividing by 0
        return 0.0
    return float(np.dot(a, b) / denom)


def recommend_movies(movies_df: pd.DataFrame, target_title: str, top_n: int = 4) -> pd.DataFrame:
    """Return the top_n movies most similar to target_title (the movie itself is excluded)."""
    matches = movies_df[movies_df["title"] == target_title]
    if matches.empty:
        raise ValueError(f"Movie '{target_title}' not found in the current list.")

    # Each movie's "vec_json" is text like "[1.0, 0.4, ...]" -> json.loads turns it back into numbers
    target_vec = np.array(json.loads(matches.iloc[0]["vec_json"]))

    others = movies_df[movies_df["title"] != target_title].copy()
    others["match_pct"] = others["vec_json"].apply(
        lambda v: round(cosine_similarity(target_vec, np.array(json.loads(v))) * 100, 1)
    )
    return others.sort_values("match_pct", ascending=False).head(top_n).reset_index(drop=True)
