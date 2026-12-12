"""NumPy cosine-similarity movie recommender for NextWatch."""

import json
import numpy as np
import pandas as pd


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Measure how closely two numeric vectors point in the same direction (0.0 to 1.0)."""
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def recommend_movies(movies_df: pd.DataFrame, target_title: str, top_n: int = 4) -> pd.DataFrame:
    """Return top_n movies most similar to target_title based on feature vectors."""
    matches = movies_df[movies_df["title"] == target_title]
    if matches.empty:
        return pd.DataFrame()

    target_vec = np.array(json.loads(matches.iloc[0]["vec_json"]), dtype=np.float64)
    rows = []
    for _, row in movies_df.iterrows():
        if row["title"] == target_title:
            continue
        vec = np.array(json.loads(row["vec_json"]), dtype=np.float64)
        sim_pct = round(cosine_similarity(target_vec, vec) * 100.0, 1)
        rows.append({
            "title": row["title"],
            "genre": row["genre"],
            "release_year": row["release_year"],
            "avg_rating": row["avg_rating"],
            "vote_count": row["vote_count"],
            "match_pct": sim_pct,
        })

    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).sort_values(by=["match_pct", "avg_rating"], ascending=False).head(top_n)
