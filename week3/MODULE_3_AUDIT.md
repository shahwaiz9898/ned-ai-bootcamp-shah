# Module 3 · Curriculum audit and teaching map

Reviewed against the original **Module 3 - Daily Plan.html**, rows 2–8 of the weekend curriculum export. The plan allocates one week to four trainer-led classes and one TA-led project. [Saturday](day1/README.md) covers Classes 1–2. [Sunday](day2/README.md) covers Classes 3–5. The twelve chapter folders support those five sessions. Folder 13 contains the integration project.

**Finding** · All five sessions have teaching material, practical work and a defined assessment. The planned topics are distributed across the weekend. In particular, introduce the preparation terms in Class 1 and revisit the implementations in Classes 3–4. Use the short route below during class. The 88 playground screens and full mini projects are a practice library.

## Class 1 · Workflow and preparation

| Plan item | Where to demonstrate it | Student evidence |
| --- | --- | --- |
| AI, ML, deep learning and use cases | [AI map](../playground/ml/index.html#foundations) | Classify the expert system, price line and kitchen recogniser. Explain how each got its rules. |
| Frame a question, identify tabular features and labels, distinguish supervised and unsupervised learning | [Clues](../playground/ml/index.html#foundations-3), [Tasks](../playground/ml/index.html#foundations-4) and [shopper examples](day2/08_kmeans/README.md) | Give the unit, decision time, target and two features. Contrast predicting a label with finding groups. |
| Split, leakage, heuristics, meaningful baseline and target balance | [Leakage Detective](day1/01_ml_foundations/README.md) and [ChurnGuard exploration](day2/13_churnguard_starter/explore.py) | Record the A–H split, validation MAE and a rejected shortcut. Count positive and negative examples before trusting accuracy. |
| Numerical and categorical preparation, estimators, transformers and pipelines | [Chapter 1 vocabulary](day1/01_ml_foundations/README.md#which-part-is-ai), [numbers](../playground/ml/index.html#pipelines-3), [names](../playground/ml/index.html#pipelines-4) | Trace a missing size and a neighbourhood to a numeric row. Identify which rows teach the transformation. |

**TA checkpoint** · Use the supplied [data dictionary](day2/13_churnguard_starter/data/README.md) to confirm a 30-day question, inputs available at prediction time, split, baseline and proposed metric. Collect a short problem statement, dataset description and leakage note.

## Class 2 · Regression, classification and evaluation

| Plan item | Evidence | Student check |
| --- | --- | --- |
| Linear and logistic regression, trees and forests | [PlotPrice](day1/02_linear_regression/README.md), [BudgetCheck](day1/03_logistic_regression/README.md), [LoanLens](day1/04_decision_trees/README.md), [HomeVote](day1/06_random_forest/README.md) | Explain when the answer is a number or class and why a threshold changes decisions. |
| MAE, MSE, RMSE and R² | [Three-flat slider](../playground/ml/index.html#regression-6), [PlotPrice dashboard](day1/02_linear_regression/web/app.py) | Explain a negative R² and identify the units of each error. |
| Accuracy, precision, recall, F1, confusion matrix, imbalance and metric choice | [Model Arena](day1/05_model_evaluation/README.md) | Explain a false positive and a false negative in context. Show why the most accurate rule can be unhelpful. |
| Generalisation, underfitting, overfitting, cross-validation and error analysis | [Compare](../playground/ml/index.html#regression-5), [depth](../playground/ml/index.html#trees-6), [fold rotation](../playground/ml/index.html#tuning-2) and [notebook](Module_3_Companion.ipynb) | Compare training and validation, then inspect signed errors for the locked winner. |

**Assessment** · Submit a completed [Jupyter or Colab notebook](README.md#run-the-class-2-notebook). The worked run compares a median rule, line and depth-two tree on identical validation rows, then tests adding bedrooms. Only the selected rule scores the five test rows. It reports metrics and inspects errors in both directions. Students write their own interpretation.

## Class 3 · Feature engineering, clustering and improvement

| Plan item | Evidence | Student check |
| --- | --- | --- |
| Missing values, categorical encoding, normalization, standardization, domain features and feature selection | [FeatureLab](day2/07_feature_engineering/README.md), [Select](../playground/ml/index.html#features-9) and [same-split experiment](day2/07_feature_engineering/02b_select_features.py) | Derive age at listing and compare a useful, duplicate and arbitrary input. Explain what changed on validation. |
| ColumnTransformer and Pipeline | [Pipeline Studio](day2/10_pipelines/README.md) | Fit preparation separately inside each fold. Trace one raw row through both branches. |
| K-Means, K choice and interpretation | [ShopperIQ](day2/08_kmeans/README.md) | Move cluster centres, compare elbow and silhouette, and state a limitation. A segment ID cannot predict an outcome by itself. |
| Hyperparameters, reproducibility, cross-validation, grid and randomized search | [Sample](../playground/ml/index.html#tuning-6), [practice script](day2/09_model_tuning/02_kfold_grid.py), [Model Tuner](day2/09_model_tuning/README.md) | Count fits, compare to the median on identical folds and record seed, budget and selected settings. |
| Feature importance with caveats, model persistence | [Shuffle a clue](../playground/ml/index.html#inspection-2) and [Joblib save](day2/11_model_inference/01_train_and_save.py) | Explain why a shuffled column can hurt a score without proving causation. Save the fitted preparation and model. |

**Assessment** · Submit a reproducible pipeline and comparison. Record a feature hypothesis and a model-improvement hypothesis, the change made, before/after validation metric and decision. Include a cautious cluster interpretation if submitting a grouping analysis.

## Class 4 · Reproducibility, responsible use and inference

| Plan item | Evidence | Student check |
| --- | --- | --- |
| Seeds, experiment records, versioned artifacts | [Model Inspector](day2/12_model_inspector/README.md) and [audit functions](day2/12_model_inspector/inspector.py) | Replay a seed, check data fingerprints and package versions, explain which results changed. |
| Pipeline persistence, fresh-session batch inference, schema validation and deployment considerations | [PricePoint](day2/11_model_inference/README.md) and [batch script](day2/11_model_inference/02_load_and_predict.py) | Run scripts 01 and 02 separately and verify the matching price. Reject invalid input before prediction. Explain startup versus request work. |
| Input and performance drift | [Input mix](../playground/ml/index.html#inspection-4), [delayed outcomes](../playground/ml/index.html#inspection-5) and [diagnosis](../playground/ml/index.html#inspection-6) | Report the change in inputs immediately. Withhold claims about current error until actual outcomes arrive. |
| Bias, fairness, representativeness, privacy, explainability, model limits and when to avoid ML | [Group errors](../playground/ml/index.html#inspection-3), [privacy and model-use exercise](day2/12_model_inspector/README.md#before-using-a-model-decide-whether-you-need-one) | Compare sample sizes, question unsupported uses and remove identifiers. Choose a direct validation rule when one suffices. |
| Model documentation | [Card builder](../playground/ml/index.html#inspection-7) and [dashboard export](day2/12_model_inspector/web/app.py) | Explain intended use, metric, limitations, groups and monitoring. |

**Assessment** · Show the saved file, fresh-process predictions and a short model card. Bring a working [ChurnGuard baseline](day2/13_churnguard_starter/README.md) and a metric choice to the TA session.

## Class 5 · End-to-end tabular project

The trainer supplies the [starter](day2/13_churnguard_starter/README.md), [fictional data](day2/13_churnguard_starter/data/accounts.csv), [dictionary](day2/13_churnguard_starter/data/README.md), [acceptance criteria and rubric](day2/CLASS-5-PROJECT-BRIEF.md). The starter intentionally runs only the majority rule. [Student checkpoints](day2/13_churnguard_starter/checkpoints.py) assess the missing work. Keep the [instructor reference](../instructor-solutions/week3/churnguard_reference/README.md) separate.

| Required evidence | Verification point |
| --- | --- |
| User story, target timing, leakage-aware split and preprocessing | [Student guide](day2/13_churnguard_starter/README.md) steps 1–3 and [training harness](day2/13_churnguard_starter/train.py) |
| Baseline, at least two learned models, metrics, error analysis and limitations | Steps 4–6, validation CSV, locked confusion counts and one false alarm and miss |
| Saved model, repeatable inference on new records and usable Streamlit results | [Fresh-process scorer](day2/13_churnguard_starter/predict.py), [dashboard](day2/13_churnguard_starter/web/app.py) and [tests](day2/13_churnguard_starter/tests/test_churnguard.py) |
| Organised GitHub repository, README, evaluation summary, model card and demo | [Submission guide](day2/13_churnguard_starter/PORTFOLIO_TEMPLATE.md) and [example model card](../instructor-solutions/week3/churnguard_reference/MODEL_CARD.md) |
| Stretch options | [FastAPI](day2/13_churnguard_starter/churn_api.py), cross-validation and tuning in the harness, [clustering comparison](day2/13_churnguard_starter/segments.py) |

The marking weights match the source plan in order. Data and framing 20%, pipeline and reproducibility 20%, evaluation 20%, app 15%, code and documentation 10%, responsible use and demo 15%. Total 100%.

## Verification and scope

- Verified locally with Python 3.12. The companion notebook executed from a fresh Jupyter kernel with all 19 cells, two Matplotlib charts and a matching prediction after reload. Colab itself was not tested.
- Checked all 88 playground screens at 1,360 and 375 pixels, including the new controls and chapter navigation. The Week 3 test run passed 88 tests. All nine instructor reference checks passed separately. The notebook also ran in an empty directory with its saved outputs cleared.
- This audit covers the supplied curriculum, examples and assessment scaffolding. Students still need to implement their own workshop functions, justify decisions, publish their own work and present it. Actual class timing and student learning require a classroom run.
