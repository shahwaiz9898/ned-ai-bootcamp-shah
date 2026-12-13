"""
Week 2, Day 1 — Class 3: Questions-First EDA & Descriptive Statistics
======================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/04_eda_and_visualization/01_eda_stats_basics.py

WHAT IS EDA (EXPLORATORY DATA ANALYSIS)?
- Before building charts or AI models, you ask concrete questions about your data
  (e.g., "Which category gets the most views? Which gets the highest like rate?")
  and answer them using summary statistics, grouping, and correlations.
"""

from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "youtube_trending.csv"


def format_hour_12h(hour: int) -> str:
    """Convert 24-hour clock int into 12-hour AM/PM text (e.g., 12 -> '12 PM', 20 -> '8 PM')."""
    if hour == 0:
        return "12 AM"
    if hour < 12:
        return f"{hour} AM"
    if hour == 12:
        return "12 PM"
    return f"{hour - 12} PM"


def label_upload_slot(hour: int) -> str:
    """
    Convert 24-hour clock times into two readable slots:
      - 18:00 to 22:00 = 6:00 PM to 10:00 PM (Evening)
      - 09:00 to 15:00 = 9:00 AM to  3:00 PM (Daytime)
    """
    if hour >= 18:  # 18 in 24-hour clock = 6:00 PM (22 = 10:00 PM)
        return "Evening (6PM-10PM)"
    return "Daytime (9AM-3PM)"  # 9 = 9:00 AM, 15 = 3:00 PM


def load_youtube_data() -> pd.DataFrame:
    videos_df = pd.read_csv(DATA_PATH)
    # like_rate_pct = percentage of viewers who hit Like: (likes / views) * 100.
    # Rationale: raw likes favor huge categories (Cricket); dividing by views measures
    # engagement quality per 100 viewers so big and small categories compare fairly.
    videos_df["like_rate_pct"] = (videos_df["likes"] / videos_df["views"] * 100).round(2)
    # upload_hour in the CSV is 24-hour clock time (12 = 12 PM, 20 = 8 PM).
    # Create readable 12-hour upload_time and Daytime/Evening upload_slot columns:
    videos_df["upload_time"] = videos_df["upload_hour"].apply(format_hour_12h)
    videos_df["upload_slot"] = videos_df["upload_hour"].apply(label_upload_slot)
    return videos_df


def print_sample_rows(videos_df: pd.DataFrame, columns: list[str], count: int = 5) -> None:
    """Print a compact preview of the exact columns used in the current demo."""
    print(f"\nSample data (first {count} of {len(videos_df)} videos):\n" + videos_df[columns].head(count).to_string(index=False))


def demo_1_descriptive_stats() -> None:
    print("=== Demo 1: Mean vs Median, Std, Min, Max ===")
    videos_df = load_youtube_data()
    numeric_cols = ["views", "likes", "comments", "duration_min", "like_rate_pct"]
    print_sample_rows(videos_df, ["video_id"] + numeric_cols)

    # .agg([...]) computes multiple summary statistics on every numeric column in one table.
    # Always compare mean (average) vs median (middle value):
    # if mean >> median, real outliers (a few viral videos) are pulling the average up.
    # Unlike typos, we KEEP real viral outliers and report median alongside mean!
    summary_stats = videos_df[numeric_cols].agg(["mean", "median", "std", "min", "max"])
    print("\nDescriptive statistics:\n" + summary_stats.round(1).to_string())


def demo_2_groupby_summary() -> None:
    print("=== Demo 2: groupby() — Views vs Engagement by Category ===")
    videos_df = load_youtube_data()
    print_sample_rows(videos_df, ["video_id", "category", "views", "likes", "like_rate_pct"])

    # groupby("category") groups rows by category (just like SQL GROUP BY).
    # .agg(new_column=("source_column", "stat")) calculates clean per-category metrics.
    category_summary = (
        videos_df.groupby("category")
        .agg(
            videos=("video_id", "count"),
            median_views=("views", "median"),
            avg_like_rate=("like_rate_pct", "mean"),
        )
        .sort_values(by="median_views", ascending=False)
        .round(1)
    )
    print("\nSummary by category (sorted by median views):\n" + category_summary.to_string())


def demo_3_value_counts_and_crosstab() -> None:
    print("=== Demo 3: value_counts() & pd.crosstab() ===")
    videos_df = load_youtube_data()
    print_sample_rows(videos_df, ["video_id", "category", "upload_time", "upload_slot"])

    # value_counts(): counts how many videos belong to EACH single category
    category_counts = videos_df["category"].value_counts()
    print("\nVideos per category (value_counts):\n" + category_counts.to_string())

    # pd.crosstab(rows, cols): builds a 2D count table comparing TWO categories together
    category_vs_slot = pd.crosstab(videos_df["category"], videos_df["upload_slot"])
    print("\nCross-tab (Category vs Upload Slot):\n" + category_vs_slot.to_string())


def demo_4_correlation() -> None:
    print("=== Demo 4: Correlation (.corr()) — Which Numbers Move Together? ===")
    videos_df = load_youtube_data()

    # WHY DO WE NEED CORRELATION IN EDA? (What problem does it solve?)
    # When a table has many numeric columns, you want a fast way to spot which factors are
    # actually linked (and which ones have ZERO impact) BEFORE building charts or ML models.
    #
    # HOW TO READ .corr() (-1.0 to +1.0 scale):
    #   +1.0 -> move UP together strongly   (e.g., more views -> more likes)
    #    0.0 -> NO relationship at all      (e.g., video length vs views = -0.01)
    #   -1.0 -> move OPPOSITE strongly      (e.g., higher price -> fewer sales)
    # Ignore the `1.00` cells where a column meets itself (views vs views = 1.00, likes vs likes = 1.00):
    # every column obviously matches itself 100%; read the OTHER cells to compare two different columns!
    # Note: .corr() needs numbers, so we use numeric upload_hour (24h clock: 12=12PM, 20=8PM).
    numeric_cols = ["views", "likes", "comments", "upload_hour", "duration_min"]
    print_sample_rows(videos_df, ["video_id", "views", "likes", "comments", "upload_time", "duration_min"])

    correlation_matrix = videos_df[numeric_cols].corr().round(2)
    print("\nCorrelation matrix (compare each row with each column):\n" + correlation_matrix.to_string())

    # Pull 3 concrete takeaways so the grid is easy to interpret:
    views_vs_likes = correlation_matrix.loc["views", "likes"]
    views_vs_hour = correlation_matrix.loc["views", "upload_hour"]
    views_vs_duration = correlation_matrix.loc["views", "duration_min"]

    print("\nHow to read this matrix:")
    print(f"  1. views vs likes        = {views_vs_likes:+.2f}  -> strong positive link (popular videos get both)")
    print(f"  2. views vs upload_hour  = {views_vs_hour:+.2f}  -> moderate positive link (evening uploads get more views)")
    print(f"  3. views vs duration_min = {views_vs_duration:+.2f}  -> ~0 (longer videos do NOT get more views!)")
    print("\nRule: Correlation != Causation (high views <-> likes does not prove likes caused the views).")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_descriptive_stats()
    # demo_2_groupby_summary()
    # demo_3_value_counts_and_crosstab()
    demo_4_correlation()


main()
