# Model Card: Delivery Late-Warning Audit Model (Sample)

- **Intended Use:** Warn operations at checkout when an order has high risk of arriving late (`actual_late = 1`).
- **Inputs Used (Safe Features):** `distance_km` and `is_rainy` (PII column `customer_phone` dropped before training).
- **Training Data:** `data/audit_orders.csv` (12 sample orders across North and South zones).
- **Key Metric & Fairness Audit:**
  - Overall Recall: `67%`
  - Subgroup Recall: North = `100%`, South = `33%` (unfair gap! Do **not** deploy to production until South recall is investigated and improved).
- **Input Validation Rules:** Reject any order with `distance_km <= 0`, `distance_km > 50`, or `is_rainy` outside `{0, 1}` before calling `.predict_proba()`.
- **Limitations & Risks:** Tiny 12-row teaching dataset; real production needs hundreds of orders per zone, regular monitoring for monsoon data drift, and a sealed test set.
- **When NOT to Use This Model:** Do not use ML for exact deterministic policies like `delivery_fee = distance_km * PKR 50`.
