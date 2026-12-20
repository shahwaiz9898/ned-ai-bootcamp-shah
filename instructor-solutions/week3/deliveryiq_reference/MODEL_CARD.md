# Model Card: DeliveryIQ Late-Risk Classifier v1 (Reference)

- **Intended Use:** Warn QuickBite operations and customers at checkout when an order has high risk of arriving > 30 minutes late.
- **Prediction Moment:** Immediately after checkout (only checkout-available clues allowed: `distance_km`, `item_count`, `estimated_prep_mins`, `is_rainy`, `is_peak_hour`, plus derived `estimated_total_mins`).
- **Training Data:** `data/delivery_orders.csv` (300 orders, stratified 60/20/20 split: 180 train / 60 validation / 60 sealed test, `random_state=42`).
- **Baseline & Candidate Models (Validation Set):**
  - `DummyClassifier (most_frequent)`: Precision `0.00`, Recall `0.00`, F1 `0.00`
  - `LogisticRegression`: Precision `0.60`, Recall `0.43`, F1 `0.50`
  - `DecisionTree(depth=3)` (**Winner**): Precision `0.50`, Recall `0.71`, F1 `0.59` (Sealed Test F1: `0.53`)
  - `DecisionTree(depth=5)`: Precision `0.45`, Recall `0.71`, F1 `0.56`
  - `RandomForest(100, depth=4)`: Precision `0.60`, Recall `0.43`, F1 `0.50`
- **Chosen Cutoff & Reason:** `0.35` (prioritizes catching late orders to avoid angry customers with cold food over the smaller cost of sending an occasional precautionary warning).
- **Limitations & Risks:** Small dataset (only 7 late orders in validation); real production requires subgroup fairness checks across neighborhoods and monitoring for monsoon/holiday drift.
- **When NOT to Use This Model:** Do not use ML for deterministic delivery charges (`distance_km * PKR 50`) or exact fee lookups.
