# Chapter 6: Unsupervised Learning & K-Means Clustering

Discover customer groups without a target column (`y`), scale features so big numbers (PKR) do not drown out small ones (order count), choose `k` by inspecting plain-English group habits, and interpret clusters cautiously.

## Files in This Folder

| File | What it does |
| --- | --- |
| `01_kmeans_basics.py` | 2 focused demos (run one at a time): Demo 1 = scale + group 15 shoppers into `k=3` buckets; Demo 2 = compare `k=2, 3, 4` in plain English. |
| `02_mini_shopper_segments.py` | End-to-end CLI mini-project (`--demo` or interactive): loads `data/shoppers.csv`, lets you pick `k`, and assigns any brand-new shopper to a group. |
| `data/shoppers.csv` | The 15-shopper dataset (`monthly_spend_pkr`, `orders_90d`) used by the CLI mini-project and Streamlit web app. |
| `web/app.py` | Interactive Streamlit web app: upload `shoppers.csv`, slide `k` (`2..5`) on a live scatter chart, read group averages, and assign a new shopper. |
| `lab6_shopper_clusters.md` | Short 15-minute hands-on practice tasks. |

## Quick Run Commands

```bash
# First-time setup (once in your active .venv):
pip install -r week3/requirements.txt

# 1. Run the class demos (uncomment Demo 1 or Demo 2 in main()):
python week3/day2/06_kmeans_clustering/01_kmeans_basics.py

# 2. Run the CLI mini-project (quick demo or interactive):
python week3/day2/06_kmeans_clustering/02_mini_shopper_segments.py --demo
python week3/day2/06_kmeans_clustering/02_mini_shopper_segments.py

# 3. Launch the Streamlit Shopper Segmenter web app (upload data/shoppers.csv):
streamlit run week3/day2/06_kmeans_clustering/web/app.py
```
