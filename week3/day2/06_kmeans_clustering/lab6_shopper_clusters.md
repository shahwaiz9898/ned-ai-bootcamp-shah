# Lab 6: Unsupervised K-Means Shopper Segments (15 Minutes)

**Starting Point:** Run both demos in `01_kmeans_basics.py` one at a time, then test `02_mini_shopper_segments.py --demo`.

## Tasks
1. Run `python week3/day2/06_kmeans_clustering/01_kmeans_basics.py` with `demo_1_group_shoppers_and_scale()` active. Write a 3-word human name for each of the 3 groups based on their PKR spend and order averages.
2. Uncomment `demo_2_choosing_k_by_inspection()` and compare `k = 2`, `k = 3`, and `k = 4`. Explain in 1 sentence why `k = 3` makes the clearest business sense here.
3. Launch the Streamlit app (`streamlit run week3/day2/06_kmeans_clustering/web/app.py`), upload `data/shoppers.csv`, slide `k` from `2` to `5`, and test a brand-new shopper (`monthly_spend_pkr = 28000, orders_90d = 5`).
4. Write 1 cautious caveat explaining what group numbers (`0, 1, 2`) do **not** mean.
