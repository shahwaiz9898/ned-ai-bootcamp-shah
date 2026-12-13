"""
Week 2, Day 1 — Class 3: Matplotlib & Seaborn Chart Selection Tour
===================================================================
Run ONE chart demo at a time (uncomment the next demo inside main()):
  python week2/day1/04_eda_and_visualization/02_charts_basics.py

WHICH CHART SHOULD I PICK?
- Bar chart    -> compare a metric across categories (always start y-axis at 0!)
- Scatter plot -> check relationship & outliers between TWO numbers (x vs y)
- Line chart   -> track a trend across ordered time (hours, days, months)
- Histogram    -> see distribution (how values cluster) of ONE numeric column
- Box plot     -> compare median, middle 50% (IQR), and outliers across groups

Saves crisp PNGs into week2/day1/04_eda_and_visualization/outputs/.
Further reading: https://seaborn.pydata.org/examples/index.html
"""

from pathlib import Path
import matplotlib
# "Agg" is a non-interactive backend so Matplotlib saves PNG files cleanly without opening popup windows.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

DATA_PATH = Path(__file__).parent / "data" / "youtube_trending.csv"
OUTPUT_DIR = Path(__file__).parent / "outputs"


def load_youtube_data() -> pd.DataFrame:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # Seaborn theme adds clean gridlines and readable typography automatically.
    sns.set_theme(style="whitegrid")
    return pd.read_csv(DATA_PATH)


def demo_1_bar_chart() -> None:
    # BEST FOR: comparing one numeric metric across distinct categories.
    videos_df = load_youtube_data()

    # as_index=False keeps "category" as a normal column so Seaborn can read x="category".
    avg_views_by_category = (
        videos_df.groupby("category", as_index=False)["views"]
        .mean()
        .sort_values("views", ascending=False)
    )

    # fig = whole image canvas (width, height in inches); ax = the chart area inside it.
    fig, ax = plt.subplots(figsize=(8, 4.5))
    # hue="category" + legend=False gives each bar its own color without duplicating the legend.
    sns.barplot(
        data=avg_views_by_category,
        x="category",
        y="views",
        hue="category",
        legend=False,
        ax=ax,
        palette="viridis",
    )
    ax.set_title("1. Bar Chart: Average Views by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Average Views")

    # GOLDEN RULE: always start bar chart y-axes at 0 so bar heights stay honest.
    y_top = avg_views_by_category["views"].max() * 1.15  # add 15% breathing room at top
    ax.set_ylim(0, y_top)

    fig.tight_layout()  # prevents axis labels from getting clipped at the edges
    output_path = OUTPUT_DIR / "01_bar_avg_views.png"
    fig.savefig(output_path, dpi=130)  # dpi = image sharpness (dots per inch)
    plt.close(fig)                     # free memory after saving
    print("Saved:", output_path.name)


def demo_2_scatter_plot() -> None:
    # BEST FOR: checking relationship & outliers between TWO numeric columns (x vs y).
    videos_df = load_youtube_data()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    # hue="category" colors dots by category; alpha=0.8 adds slight transparency so overlapping dots show.
    sns.scatterplot(data=videos_df, x="views", y="likes", hue="category", alpha=0.8, ax=ax)
    ax.set_title("2. Scatter Plot: Views vs Likes by Category")
    ax.set_xlabel("Views")
    ax.set_ylabel("Likes")
    fig.tight_layout()

    output_path = OUTPUT_DIR / "02_scatter_views_vs_likes.png"
    fig.savefig(output_path, dpi=130)
    plt.close(fig)
    print("Saved:", output_path.name)


def demo_3_line_chart() -> None:
    # BEST FOR: tracking how a metric changes over an ordered sequence (time, hours, dates).
    videos_df = load_youtube_data()
    avg_views_by_hour = videos_df.groupby("upload_hour", as_index=False)["views"].mean()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    # marker="o" draws a visible dot at each data point along the line.
    sns.lineplot(data=avg_views_by_hour, x="upload_hour", y="views", marker="o", linewidth=2.5, ax=ax)
    ax.set_title("3. Line Chart: Average Views by Upload Hour (24h)")
    ax.set_xlabel("Upload Hour of Day")
    ax.set_ylabel("Average Views")
    y_top = avg_views_by_hour["views"].max() * 1.15
    ax.set_ylim(0, y_top)
    fig.tight_layout()

    output_path = OUTPUT_DIR / "03_line_views_by_hour.png"
    fig.savefig(output_path, dpi=130)
    plt.close(fig)
    print("Saved:", output_path.name)


def demo_4_histogram() -> None:
    # BEST FOR: seeing the distribution (shape & spread) of ONE numeric column.
    videos_df = load_youtube_data()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    # bins=12 splits durations into 12 equal-width buckets; kde=True overlays a smooth trend curve.
    sns.histplot(data=videos_df, x="duration_min", bins=12, kde=True, ax=ax, color="#2563eb")
    ax.set_title("4. Histogram: Distribution of Video Duration (Minutes)")
    ax.set_xlabel("Duration (minutes)")
    ax.set_ylabel("Number of Videos")
    fig.tight_layout()

    output_path = OUTPUT_DIR / "04_hist_duration.png"
    fig.savefig(output_path, dpi=130)
    plt.close(fig)
    print("Saved:", output_path.name)


def demo_5_box_plot() -> None:
    # BEST FOR: comparing median, middle-50% spread (IQR), and outliers across multiple groups at once.
    videos_df = load_youtube_data()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.boxplot(data=videos_df, x="category", y="views", hue="category", legend=False, ax=ax, palette="Set2")
    ax.set_title("5. Box Plot: Views Spread (Line = Median, Box = Middle 50% IQR)")
    ax.set_xlabel("Category")
    ax.set_ylabel("Views")
    fig.tight_layout()

    output_path = OUTPUT_DIR / "05_boxplot_views_by_category.png"
    fig.savefig(output_path, dpi=130)
    plt.close(fig)
    print("Saved:", output_path.name)


def main() -> None:
    # Uncomment ONE chart at a time during class:
    demo_1_bar_chart()
    demo_2_scatter_plot()
    demo_3_line_chart()
    demo_4_histogram()
    demo_5_box_plot()


main()
