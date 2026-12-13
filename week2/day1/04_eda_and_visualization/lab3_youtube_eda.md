# Lab 3: YouTube Trending EDA & Chart Audit (Class 3)

## Problem Statement
> A Pakistani digital media agency wants to advise creators on which YouTube categories to focus on and what time of day to publish. A junior analyst shared a bar chart that zoomed the y-axis in at `120,000` instead of `0`, making Education (`~143k` avg views) look almost dead compared to Cricket (`~434k` avg views) even though Education has the highest viewer like rate (`8.7%`). Audit and fix the misleading chart, build two additional chart types, and deliver 3 evidence-based findings backed by exact numbers.

**Goal:** Fix a misleading chart, produce three distinct, properly labeled chart types, and write three evidence-based findings.
**Time Box:** 25 minutes.
**Starting Point:** Run `04_eda_and_visualization/03_mini_youtube_eda.py` and open `week2/day1/04_eda_and_visualization/outputs/starter_misleading_bar.png` in VS Code.

---

## Step-by-Step Tasks

1. Copy `week2/day1/04_eda_and_visualization/03_mini_youtube_eda.py` to `my_labs/lab3_youtube_eda.py`.
2. **Chart 1 (Fix the Bar Chart):**
   - Reset the y-axis to start at `0` (`ax.set_ylim(0, ...)`).
   - Add a clear title (`"Average Views by YouTube Category"`), x-axis label, and y-axis label.
   - Save as `my_labs/chart1_bar_views.png`.
3. **Chart 2 (Add a Scatter Plot):**
   - Plot `views` (x-axis) vs `likes` (y-axis), colored by `category`.
   - Save as `my_labs/chart2_scatter_views_likes.png`.
4. **Chart 3 (Add a Line Chart):**
   - Group by `upload_hour`, compute average `views`, and plot a line chart with markers (`marker="o"`).
   - Save as `my_labs/chart3_line_upload_hour.png`.
5. **Write 3 Evidence-Based Findings:** Print (or save in `my_labs/findings.md`) three short findings backed by **exact numbers** from your output, without claiming unproven causation.
   - *Example format:* *"Evening uploads (18:00 to 22:00) averaged X views vs Y views for daytime uploads (+Z%), though channel size or topic mix could also contribute."*

---

## Check Your Work
- Do all 3 charts have a title, x-label, y-label, and honest scale (y-axis starting at 0 for bar charts)?
- Are your 3 findings backed by exact numbers from the dataset rather than guesses?

<details>
<summary>Instructor Reference Solution (Charts 2 & 3)</summary>

```python
import seaborn as sns

sns.set_theme(style="whitegrid")

# Chart 2: Scatter Plot
fig, ax = plt.subplots(figsize=(7, 4))
sns.scatterplot(data=df, x="views", y="likes", hue="category", alpha=0.8, ax=ax)
ax.set_title("Views vs Likes by Category")
ax.set_xlabel("Views")
ax.set_ylabel("Likes")
fig.tight_layout()
fig.savefig("my_labs/chart2_scatter_views_likes.png", dpi=130)
plt.close(fig)

# Chart 3: Line Chart
by_hour = df.groupby("upload_hour", as_index=False)["views"].mean()
fig, ax = plt.subplots(figsize=(7, 4))
sns.lineplot(data=by_hour, x="upload_hour", y="views", marker="o", ax=ax)
ax.set_title("Average Views by Upload Hour")
ax.set_xlabel("Upload Hour (24h)")
ax.set_ylabel("Average Views")
ax.set_ylim(0, by_hour["views"].max() * 1.15)
fig.tight_layout()
fig.savefig("my_labs/chart3_line_upload_hour.png", dpi=130)
plt.close(fig)
```

</details>
