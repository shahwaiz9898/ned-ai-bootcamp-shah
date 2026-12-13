"""
Week 2, Day 1 — Class 3 Web App: YouTube Trending EDA Explorer (Streamlit)
==========================================================================
Run: streamlit run week2/day1/04_eda_and_visualization/web/app.py

REAL-WORLD PROBLEM STATEMENT:
- A digital media agency needs honest charts and engagement metrics to advise Pakistani
  creators on which YouTube categories and upload hours perform best, after a junior
  analyst shared a misleading truncated bar chart making Education look dead.

Upload youtube_trending.csv to inspect category summaries and live
Matplotlib/Seaborn charts in the browser.
"""

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="YouTube Trending EDA", layout="wide")
st.title("YouTube Trending Videos EDA")
st.caption(
    "Scenario: A digital media agency needs honest charts and engagement metrics to advise Pakistani "
    "creators on which categories and upload hours perform best — fixing a misleading truncated bar chart."
)

# File uploader returns None until the user picks a CSV; st.stop() pauses rendering until then.
uploaded_file = st.file_uploader(
    "Upload YouTube CSV (e.g., 04_eda_and_visualization/data/youtube_trending.csv)",
    type=["csv"],
)
if uploaded_file is None:
    st.info("Upload `youtube_trending.csv` above to run EDA summaries and render charts.")
    st.stop()

# Load uploaded CSV into a Pandas DataFrame and compute engagement rate
videos_df = pd.read_csv(uploaded_file)
# Derived engagement metric: what percentage of viewers liked each video?
videos_df["like_rate_pct"] = (videos_df["likes"] / videos_df["views"] * 100).round(2)
st.success(f"Loaded **{len(videos_df)} videos** across **{videos_df['category'].nunique()} categories** from `{uploaded_file.name}`.")

# Group videos by category and calculate 4 summary metrics per category
category_summary = (
    videos_df.groupby("category", as_index=False)
    .agg(
        videos=("video_id", "count"),
        avg_views=("views", "mean"),
        median_views=("views", "median"),
        avg_like_rate=("like_rate_pct", "mean"),
    )
    .sort_values("avg_views", ascending=False)
    .round(1)
)

st.subheader("Category Summary Table")
# Rename internal snake_case column names to clean human-readable headers for display
display_summary = category_summary.rename(columns={
    "category": "Category",
    "videos": "Videos",
    "avg_views": "Average Views",
    "median_views": "Median Views",
    "avg_like_rate": "Avg Like Rate",
})
st.dataframe(
    display_summary,
    width="stretch",
    hide_index=True,
    column_config={
        "Videos": st.column_config.NumberColumn("Videos", format="localized"),
        "Average Views": st.column_config.NumberColumn("Average Views", format="localized"),
        "Median Views": st.column_config.NumberColumn("Median Views", format="localized"),
        "Avg Like Rate": st.column_config.NumberColumn("Avg Like Rate", format="%.1f%%"),
    },
)

st.subheader("Charts")
# Interactive switch right above the charts so students see the Bar Chart update immediately
use_honest_axis = st.toggle("Start Bar Chart Y-Axis at 0 (Honest Scale)", value=False)
if not use_honest_axis:
    st.warning(
        "**Demo of a Misleading Chart (Bad Practice):** This starter bar chart intentionally starts its "
        "y-axis at **120,000** (zoomed in right below Education's 143k) instead of **0** to show how "
        "charts can lie. In reality Cricket (~434k) is only **~3x** bigger than Education (~143k), "
        "but zooming in makes Cricket look **~14x** taller! Flip the switch ON to fix the y-axis back to 0."
    )

# LAB 3 - Task 1: One-sentence explanation of the misleading chart
st.info(
    "**Task 1 answer:** Starting the y-axis at 120,000 instead of 0 cuts off the bottom of every bar, "
    "so Education's bar shrinks to almost nothing and Cricket looks ~14x bigger, even though it really "
    "gets only ~3x more average views."
)

# Split the page into 3 equal side-by-side columns (one chart per column)
sns.set_theme(style="whitegrid")
bar_col, scatter_col, line_col = st.columns(3)

with bar_col:
    st.markdown("**1. Bar Chart: Avg Views by Category**")
    fig, ax = plt.subplots(figsize=(5.5, 4))
    sns.barplot(
        data=category_summary,
        x="category",
        y="avg_views",
        hue="category",
        legend=False,
        ax=ax,
        palette="viridis",
    )
    ax.set_title("Average Views by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Avg Views")
    ax.tick_params(axis="x", rotation=30)  # Tilt x-axis category names so they don't overlap

    max_avg_views = category_summary["avg_views"].max()
    if use_honest_axis:
        ax.set_ylim(0, max_avg_views * 1.15)          # Honest: starts at 0
    else:
        ax.set_ylim(120_000, max_avg_views * 1.05)    # Misleading: truncated at 120,000

    fig.tight_layout()
    st.pyplot(fig)   # Render Matplotlib figure inside Streamlit
    plt.close(fig)   # Free memory after rendering
    st.caption("**How to read:** Each bar is the average views for that category. Taller bar = more views (only honest when the y-axis starts at `0`).")

with scatter_col:
    st.markdown("**2. Scatter Plot: Views vs Likes**")
    # LAB 3 - Task 3: Category filter (pick 1, 2, or all categories to compare)
    all_categories = sorted(videos_df["category"].unique().tolist())
    chosen_categories = st.multiselect("Filter Scatter Plot Categories", all_categories, default=all_categories)
    # .isin(list) -> True if the row's category is one of the chosen ones
    filtered_videos = videos_df[videos_df["category"].isin(chosen_categories)]
    fig, ax = plt.subplots(figsize=(5.5, 4))
    sns.scatterplot(data=filtered_videos, x="views", y="likes", hue="category", alpha=0.8, ax=ax)
    ax.set_title("Views vs Likes")
    ax.set_xlabel("Views")
    ax.set_ylabel("Likes")
    if chosen_categories:  # a legend needs at least 1 category to show
        ax.legend(title="Category")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("**How to read:** Each dot is 1 video. Further right = more views; higher up = more likes; color = Category.")

with line_col:
    st.markdown("**3. Line Chart: Avg Views by Upload Hour**")
    avg_views_by_hour = videos_df.groupby("upload_hour", as_index=False)["views"].mean()
    fig, ax = plt.subplots(figsize=(5.5, 4))
    sns.lineplot(data=avg_views_by_hour, x="upload_hour", y="views", marker="o", linewidth=2.5, ax=ax)
    ax.set_title("Avg Views by Upload Hour (24h)")
    ax.set_xlabel("Upload Hour (9=9AM, 18=6PM, 22=10PM)")
    ax.set_ylabel("Avg Views")
    ax.set_ylim(0, avg_views_by_hour["views"].max() * 1.15)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("**How to read:** Follow the line left to right across the day. Higher dots in the evening (18-22 = 6PM-10PM) show higher average views.")

# LAB 3 - Task 2: 4th chart -> Histogram of video duration
st.subheader("4. Video Duration Distribution")
fig, ax = plt.subplots(figsize=(7, 4))
# histplot groups durations into 12 "bins" (buckets) and counts videos in each; kde=True adds a smooth curve
sns.histplot(data=videos_df, x="duration_min", bins=12, kde=True, ax=ax)
ax.set_title("Distribution of Video Duration (Minutes)")
ax.set_xlabel("Duration (minutes)")
ax.set_ylabel("Number of Videos")
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)
st.caption("**How to read:** Each bar counts how many videos fall in that duration range. Taller bar = more videos of that length.")

# LAB 3 - Task 4: 3 evidence-based findings (numbers are calculated live from the data, never typed by hand)
top_views = category_summary.iloc[0]  # category_summary is sorted by avg_views (highest first)
top_engagement = category_summary.sort_values("avg_like_rate", ascending=False).iloc[0]
hourly = videos_df.groupby("upload_hour")["views"].mean()
evening_avg = hourly[hourly.index >= 18].mean()   # 18-22 = 6PM-10PM
daytime_avg = hourly[hourly.index < 18].mean()    # 9-15  = 9AM-3PM
views_likes_corr = videos_df["views"].corr(videos_df["likes"])
views_duration_corr = videos_df["views"].corr(videos_df["duration_min"])

st.subheader("Key Evidence-Based Findings")
st.markdown(
    f"""
1. **Highest Views:** {top_views['category']} leads with **{top_views['avg_views']:,.0f}** average views
   (median **{top_views['median_views']:,.0f}**).
2. **Highest Engagement:** {top_engagement['category']} has the highest average like rate at
   **{top_engagement['avg_like_rate']:.1f}%**, so fewer views does not mean a less loyal audience.
3. **Upload Timing & Correlation:** Evening uploads (6PM-10PM) average **{evening_avg:,.0f}** views vs
   **{daytime_avg:,.0f}** for daytime. Views and likes move together strongly (correlation
   **{views_likes_corr:+.2f}**), while video length has almost no link to views (**{views_duration_corr:+.2f}**).
   *These are correlations, not proof that the upload time causes more views.*
"""
)

st.divider()
with st.expander("Lab 3 Exercise: EDA & Visualization Tasks", expanded=True):
    st.markdown(
        """
1. **Spot the Misleading Chart:** Toggle **Start Bar Chart Y-Axis at 0** off and on, then explain in 1 sentence how truncating the axis distorts Education vs Cricket.
2. **Add a 4th Chart (Histogram or Box Plot):** Plot `duration_min` (histogram) or `views` by `category` (box plot) in a new section below.
3. **Add a Category Filter:** Let users filter the Scatter Plot to a single category or compare two categories side by side.
4. **Write 3 Evidence-Based Findings:** Add a `st.markdown(...)` findings box citing exact numbers from the summary table (without claiming unproven causation).
        """
    )

# =============================================================================
# STUDENT LAB 3 WORKSPACE (Fill in the TODOs below!)
# =============================================================================

# TODO (Lab 3 - Task 2): Add a 4th chart below (Histogram of duration_min OR Box Plot of views by category)
# Hint (Histogram):
#   st.subheader("4. Video Duration Distribution")
#   fig, ax = plt.subplots(figsize=(7, 4))
#   sns.histplot(data=videos_df, x="duration_min", bins=12, kde=True, ax=ax)
#   ax.set_title("Distribution of Video Duration (Minutes)")
#   ax.set_xlabel("Duration (minutes)")
#   ax.set_ylabel("Number of Videos")
#   fig.tight_layout()
#   st.pyplot(fig)
#   plt.close(fig)

# TODO (Lab 3 - Task 3): Add a Category multiselect filter for the Scatter Plot
# Hint:
#   all_categories = sorted(videos_df["category"].unique().tolist())
#   chosen_categories = st.multiselect("Filter Scatter Plot Categories", all_categories, default=all_categories)
#   filtered_videos = videos_df[videos_df["category"].isin(chosen_categories)]

# TODO (Lab 3 - Task 4): Write 3 evidence-based findings citing exact numbers from the table above
# Hint:
#   st.subheader("Key Evidence-Based Findings")
#   st.markdown(
#       """
#       1. **Highest Views:** Cricket leads with median views of ... (replace with exact number).
#       2. **Highest Engagement:** Education has the highest average like rate at ...%.
#       3. **Upload Timing / Correlation:** ... (remember: correlation does not prove causation!).
#       """
#   )
