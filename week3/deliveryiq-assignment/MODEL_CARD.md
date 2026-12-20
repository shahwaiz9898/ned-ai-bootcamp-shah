# Model Card: DeliveryIQ Late-Risk Classifier v1

## Intended use
Warn QuickBite operations and customers **at checkout** when an order has a high risk of arriving late (more than 30 minutes). The warning is advice for planning; it does not change the price or refuse the order.

## Prediction moment and inputs
Predictions are made right after checkout, so the model only uses information known at that moment:

| Input | Meaning |
| --- | --- |
| `distance_km` | Distance from restaurant to customer |
| `item_count` | Number of items in the order |
| `estimated_prep_mins` | Kitchen's estimated cooking time |
| `is_rainy` | 1 if it is raining |
| `is_peak_hour` | 1 during busy hours |
| `estimated_total_mins` | Derived: `estimated_prep_mins + 2 * distance_km` |

**Rejected columns (leakage):** `actual_prep_mins` and `delivery_mins` are only known after the food is delivered, so using them would leak the answer. `order_id` is an identifier with no predictive meaning and is not used.

## Training data
`data/delivery_orders.csv`: 300 fictional QuickBite orders. Stratified 60/20/20 split with `random_state=42`: 180 train, 60 validation, 60 sealed test. The data is imbalanced: only 7 of the 60 validation orders were late.

## Baseline and candidate models (validation, cutoff 0.50)

| Model | Precision | Recall | F1 |
| --- | --- | --- | --- |
| DummyClassifier (always "on time") | 0.00 | 0.00 | 0.00 |
| LogisticRegression | 0.60 | 0.43 | 0.50 |
| **DecisionTree (depth 2)** | **0.62** | **0.71** | **0.67** |
| DecisionTree (depth 3) | 0.50 | 0.71 | 0.59 |
| DecisionTree (depth 5) | 0.45 | 0.71 | 0.56 |
| RandomForest (depth 3) | 0.75 | 0.43 | 0.55 |
| RandomForest (depth 5) | 0.67 | 0.57 | 0.62 |
| RandomForest (no depth limit) | 0.62 | 0.71 | 0.67 |

**Chosen model:** DecisionTree with `max_depth=2`. It tied with the unlimited random forest on F1 (0.67), and I chose it because it is much simpler and easy to explain (only two questions per order). Deeper trees scored worse on validation, which suggests they were overfitting.

## Chosen cutoff and reason
**Cutoff = 0.35.** A depth-2 tree only produces a few different probability values, so every cutoff from 0.20 to 0.50 gave the same validation result. I kept 0.35 because it leans towards warning: a missed late order (FN: cold food, angry customer) costs more than a false alarm (FP: an unnecessary apology or small voucher).

**Validation confusion matrix at 0.35:** TN = 50, FP = 3, FN = 2, TP = 5 (precision 0.62, recall 0.71).

## Error analysis
- **False alarm (FP):** 6.7 km, 3 items, 12 min prep, not rainy, peak hour. Predicted 59% late but arrived on time. Long distance at peak hour looks risky, but this rider was probably quick.
- **Missed late order (FN):** 7.5 km, 4 items, 11 min prep, rainy, not peak hour. Predicted only 19% late but it was late. The tree relies heavily on peak hour, so rainy off-peak orders can be underestimated.

## Final sealed test result (opened once, after all choices were locked)
Precision 0.60, recall 0.43, F1 0.50. This is lower than validation (F1 0.67), which is expected with so few late orders: each test set has only 7 late orders, so one or two orders change the score a lot.

## Limitations and fairness
- Small, fictional dataset (300 orders, about 35 late). Scores are unstable and should not be trusted for real operations.
- The data has no area or zone column, so I could **not** check whether the model works equally well in every neighbourhood. Before real use, collect a zone column and compare recall per zone (like the North vs South audit in Chapter 7).
- Weather and traffic patterns change (for example in monsoon season or during Eid). Monitor input drift and re-check recall when real outcomes arrive.

## When NOT to use ML
Delivery **charges** follow a fixed business rule (for example `distance_km * PKR 50`). That should be a simple formula, not a model. Also do not use this model to judge or punish riders; it only sees order details, not what happened on the road.
