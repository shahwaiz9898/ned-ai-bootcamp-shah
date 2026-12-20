# Week 3 · ML Playground

Open [index.html](index.html) in a browser. The lessons run offline. Pick a chapter, try a prediction and change one input at a time. **Reset** restores the current experiment.

| Chapter | Experiments | Python examples |
| --- | --- | --- |
| 01 · Foundations | [Predict a wait](index.html#foundations), [fit a line](delivery.html), [check for leakage](index.html#foundations-7) | [Delivery and student examples](../../week3/day1/01_ml_foundations/README.md) |
| 02 · Regression | [Student scores](index.html#regression), [measure errors](index.html#regression-4) | [Student Score Predictor](../../week3/day1/02_linear_regression/README.md) |
| 03 · Classification | [Pass probability](index.html#logistic), [spam filter](index.html#evaluation) | [Pass/Fail and the ten emails](../../week3/day1/03_logistic_regression/README.md) |
| 04 · Trees and forests | [Follow a decision](index.html#trees), [compare 50 trees](index.html#forest-2) | [Fictional loan applications](../../week3/day1/04_trees_and_random_forest/README.md) |
| 05 · Prepare and tune | [Missing values and scaling](index.html#features), [pipelines](index.html#pipelines), [four validation rounds](index.html#tuning) | [Employees and 20 applications](../../week3/day2/05_features_pipelines_and_tuning/README.md) |
| 06 · K-Means | [Move the centres](index.html#clustering-2), [choose k](index.html#clustering-4), [assign a new shopper](index.html#clustering-6) | [15 shoppers](../../week3/day2/06_kmeans_clustering/README.md) |
| 07 · Inference and audit | [Reload a pipeline](index.html#inference), [compare delivery zones](index.html#inspection-2) | [Saved loans and 12 delivery records](../../week3/day2/07_inference_and_responsible_ml/README.md) |
| 08 · DeliveryIQ | [Compare models](index.html#deliveryiq-2), [adjust warnings](index.html#deliveryiq-3), [inspect a new order](index.html#deliveryiq-5) | [DeliveryIQ starter](../../week3/day2/08_deliveryiq_starter/README.md) |

## Reproduce a result

Use the [Week 3 environment](../../week3/README.md). Open **Show code** and run the snippet from the folder containing the linked Python example. Some snippets use Python’s `runpy` to access functions defined in a numbered script. Follow the save or train step before loading a file. Use only locally created, trusted Joblib files.

The browser uses fitted parameters and validation results exported from the course examples. Sliders recalculate predictions locally. The K-Means controls replay fits for the selected settings. The four-shopper walk-through, unit comparison and drift simulation are teaching exercises. DeliveryIQ uses the original starter before students change its features or models.

## Refresh after changing course data

From the repository root with the Week 3 environment active, run `python playground/ml/refresh.py`. Check the resulting `examples.js` and the surrounding lesson text together. The export contains numeric model parameters, example inputs and aggregate results. It excludes customer phone numbers and sealed DeliveryIQ test outcomes.
