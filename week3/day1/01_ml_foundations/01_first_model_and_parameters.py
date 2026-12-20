r"""
Week 3, Day 1, Chapter 1: Your First ML Model & Learned Parameters
==================================================================
First-time setup (install Week 3 packages once before running):
  # If you already have an active .venv (from Week 1 or Week 2):
  pip install -r week3/requirements.txt

  # Or create a fresh Week 3 environment (from repo root):
  python3 -m venv week3/.venv
  source week3/.venv/bin/activate        # Windows PowerShell: week3\.venv\Scripts\Activate.ps1
  pip install -r week3/requirements.txt

Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week3/day1/01_ml_foundations/01_first_model_and_parameters.py

WHAT WE ARE TRYING TO DO HERE:
- Start as small as possible: just 3 pizza orders (1 km -> 12 min, 3 km -> 16 min, 5 km -> 20 min).
- Let scikit-learn's LinearRegression learn TWO parameters from those 3 rows:
    * Parameter 1: weight w (travel rate in min/km) -> model.coef_[0]
    * Parameter 2: bias b   (fixed wait in minutes) -> model.intercept_
- Then add 2 noisy orders to see why real-world data rarely fits one perfect straight line.
"""

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error


def demo_1_first_fit() -> None:
    """Fit a straight line on 3 tiny pizza orders and inspect both learned parameters."""
    print("=== Demo 1: Your First .fit() (3 Orders -> 2 Learned Parameters) ===")

    # What goes in?
    # - X must be a 2D table (list of rows, 1 column = distance in km).
    # - y is a 1D list of known answers (actual wait in minutes).
    X = [[1], [3], [5]]
    y = [12, 16, 20]

    # .fit(X, y) learns the best weight (w) and bias (b) from the training rows.
    model = LinearRegression()
    model.fit(X, y)

    # Trailing underscores (_) mark values learned during .fit():
    # - coef_ is short for "coefficients" (one learned weight per feature); [0] grabs the 1st feature's weight.
    # - intercept_ is the learned bias (predicted wait at 0 km).
    #   Formula to calculate bias in linear regression: b = avg(y) - w * avg(x)
    #   Here avg(x) = (1+3+5)/3 = 3, avg(y) = (12+16+20)/3 = 16, w = 2 -> b = 16 - (2 * 3) = 10.0!
    print(f"Parameter 1 - weight w (model.coef_[0]):   {model.coef_[0]:.2f} min/km")
    print(f"Parameter 2 - bias b   (model.intercept_): {model.intercept_:.2f} minutes")

    # .predict() reuses those fixed parameters on brand-new inputs (still 2D!):
    new_orders = [[0], [4], [6]]
    preds = model.predict(new_orders)
    for row, minutes in zip(new_orders, preds):
        # Each row is a 1-item list like [4], so row[0] pulls out the number 4.
        print(f"  Predict {row[0]} km -> {minutes:.1f} minutes")


def demo_2_noisy_orders() -> None:
    """Add 2 realistic noisy orders so no single straight line can hit every point."""
    print("=== Demo 2: Real-World Noise Breaks the Perfect Line ===")

    # Same 3 quiet orders + 2 noisy orders (3 km in rain = 19 min, 5 km clear = 18 min).
    X = [[1], [3], [5], [3], [5]]
    y = [12, 16, 20, 19, 18]

    model = LinearRegression()
    model.fit(X, y)
    preds = model.predict(X)

    # Compare our earlier rule (2 * distance + 10) against the fitted line using MSE.
    old_preds = []
    for row in X:
        distance = row[0]  # each row is a 1-item list like [3], so row[0] gets the number 3
        old_preds.append(2 * distance + 10)
    # MSE (Mean Squared Error) is like MAE, except each error is squared so one big mistake
    # hurts much more than small mistakes (and + / - errors don't cancel). Lower is better (0.00 = perfect).
    # Same bias formula here: avg(x)=3.4, avg(y)=17.0, w=1.607 -> b = 17.0 - (1.607 * 3.4) = 11.54.
    print(f"Original rule (2.00x + 10.00) -> MSE = {mean_squared_error(y, old_preds):.2f}")
    print(f"Fitted line   ({model.coef_[0]:.2f}x + {model.intercept_:.2f}) -> MSE = {mean_squared_error(y, preds):.2f} (lower is better!)")
    print(f"New 4 km prediction: {model.predict([[4]])[0]:.2f} minutes")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    demo_1_first_fit()
    # demo_2_noisy_orders()


if __name__ == "__main__":
    main()
