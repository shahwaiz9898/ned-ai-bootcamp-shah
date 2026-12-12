"""
Week 2, Day 1 — Class 3 Mini Application: YouTube Trending EDA Starter
===================================================================
Run: python week2/day1/04_eda_and_visualization/03_mini_youtube_eda.py

What this starter script does:
1. Prints a category engagement summary table.
2. Generates a DELIBERATELY MISLEADING bar chart (truncated y-axis + missing labels)
   so you can see how charts can distort differences.

In Lab 3 (lab3_youtube_eda.md), students:
- Fix the misleading bar chart (start y-axis at 0 + clear title/labels)
- Add 2 more chart types (Scatter plot + Line chart)
- Write 3 evidence-based findings supported by exact numbers
"""

from pathlib import Path
import matplotlib
# "Agg" saves charts directly to PNG files without opening desktop popup windows.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "youtube_trending.csv"
OUT_DIR = Path(__file__).parent / "outputs"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_PATH)
    # Derived engagement metric: likes as a percentage of total views.
    df["like_rate_pct"] = (df["likes"] / df["views"] * 100).round(2)

    print("=== YouTube Trending Summary by Category ===")
    # Group rows by category and compute 4 summary metrics per category in one pass.
    summary = (
        df.groupby("category")
        .agg(
            videos=("video_id", "count"),
            avg_views=("views", "mean"),
            median_views=("views", "median"),
            avg_like_rate=("like_rate_pct", "mean"),
        )
        .sort_values("avg_views", ascending=False)
        .round(1)
    )
    print(summary.to_string())

    # Starter chart WITH INTENTIONAL BAD PRACTICE:
    # Starting the y-axis at 120,000 instead of 0 exaggerates small differences between categories!
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(summary.index, summary["avg_views"], color="#3b82f6")
    ax.set_ylim(120000, summary["avg_views"].max() * 1.05)  # <-- BAD: truncated y-axis!
    # Missing title and axis labels (Lab 3 Task 1: add set_title, set_xlabel, set_ylabel, and start y at 0)!
    fig.tight_layout()
    bad_path = OUT_DIR / "starter_misleading_bar.png"
    fig.savefig(bad_path, dpi=130)
    plt.close(fig)

    print(f"\nSaved starter (misleading) chart to: {bad_path}")
    print("Lab 3 Goal: Fix the truncated y-axis & labels, add 2 more chart types, and write 3 findings.")


main()
