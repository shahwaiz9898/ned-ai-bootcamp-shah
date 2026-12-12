"""
NextWatch Starter — Step 3: NumPy Cosine Similarity Recommender (TODO)
=======================================================================
Reuse your 3-line NumPy cosine similarity function from Day 1 Class 1!
"""

import json
import numpy as np
import pandas as pd


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """TODO: Return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)), guarding denom == 0."""
    raise NotImplementedError("TODO (Class 5): Implement cosine_similarity() in recommender.py")


def recommend_movies(movies_df: pd.DataFrame, target_title: str, top_n: int = 4) -> pd.DataFrame:
    """TODO: Rank top_n movies most similar to target_title using cosine_similarity() on vec_json."""
    raise NotImplementedError("TODO (Class 5): Implement recommend_movies() in recommender.py")
