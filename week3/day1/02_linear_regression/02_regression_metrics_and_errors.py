"""
Week 3, Day 1, Chapter 2: Regression Metrics (MAE, MSE, RMSE, R^2)
==================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run:
  python week3/day1/02_linear_regression/02_regression_metrics_and_errors.py

WHAT WE ARE TRYING TO DO HERE:
- Score 3 student exam predictions (`actual=[60, 70, 80]`, `pred=[62, 70, 78]`)
  with MAE, MSE, RMSE, and R^2 so you can verify every number by hand.
- Show why MSE squares errors (catching one large miss that MAE hides).
"""

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, root_mean_squared_error


def demo_1_four_metrics_on_3_students() -> None:
    """Compute MAE, MSE, RMSE, and R^2 on 3 students + show why MSE catches one big miss."""
    print("=== Demo 1: MAE, MSE, RMSE & R^2 (Plain-English Meaning) ===")
    actual = [60, 70, 80]
    pred = [62, 70, 78]  # signed errors: +2, 0, -2

    # MAE: average size of mistakes in plain marks (lower is better).
    print(f"MAE  (average miss in marks):       {mean_absolute_error(actual, pred):.2f} marks (lower is better)")
    # MSE: like MAE but squares each error so one large miss hurts far more than small misses.
    print(f"MSE  (average squared miss):        {mean_squared_error(actual, pred):.2f} marks^2 (lower is better)")
    # RMSE: square root of MSE so the unit is back in marks.
    print(f"RMSE (square root, back in marks):  {root_mean_squared_error(actual, pred):.2f} marks (lower is better)")
    # R^2 = 1 - (my_squared_error / dumb_average_squared_error)
    # Here dumb average guess (70, 70, 70) has squared error 100+0+100 = 200; our model has 4+0+4 = 8.
    # R^2 = 1 - (8 / 200) = 0.96 -> our model eliminated 96% of the dumb-guess error!
    print(f"R^2  (vs dumb average guess 70):    {r2_score(actual, pred):.2f} (1.0 = perfect, 0.0 = dumb average, <0 = worse)")

    # Real-world MSE check: App A misses [2, 2, 2] min vs App B misses [0, 0, 6] min (1 angry customer!).
    print("\nWhy square errors? Same MAE (2.0 min), very different MSE:")
    print(f"  App A misses [2, 2, 2] -> MAE=2.00 | MSE={(2**2 + 2**2 + 2**2)/3:.2f}")
    print(f"  App B misses [0, 0, 6] -> MAE=2.00 | MSE={(0**2 + 0**2 + 6**2)/3:.2f} (3x worse because of one 6-min miss!)")


def main() -> None:
    demo_1_four_metrics_on_3_students()


if __name__ == "__main__":
    main()
