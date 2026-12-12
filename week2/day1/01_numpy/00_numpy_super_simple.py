"""NumPy SUPER SIMPLE (start here if the other files feel hard).

Run:
    python week2/day1/01_numpy/00_numpy_super_simple.py

Story: you own a small shop with 5 products.
"""

import numpy as np

# STEP 1: Make an array (a list of numbers that can do math)
prices = np.array([100, 250, 80, 400, 150])
print("1. Prices:", prices)

# STEP 2: How many products?
print("2. How many:", len(prices))

# STEP 3: Get one price ([0] = first, [-1] = last)
print("3. First price:", prices[0])
print("   Last price:", prices[-1])

# STEP 4: Do math on ALL prices at once (no loop!)
print("4. 10% discount:", prices * 0.9)
print("   Add Rs 20 delivery:", prices + 20)

# STEP 5: Quick answers
print("5. Total:", prices.sum())
print("   Average:", prices.mean())
print("   Most expensive:", prices.max())
print("   Cheapest:", prices.min())

# STEP 6: Filter (only keep what you want)
print("6. Cheap products (under 200):", prices[prices < 200])

# STEP 7: Round (useful for money)
print("7. Discount, rounded:", np.round(prices * 0.93, 2))

# STEP 8: SHAPE = "how many?"
# One shop, 5 prices in ONE line -> shape (5,)
print("\n8. One shop:", prices, "-> shape", prices.shape)

# Now you open a 2nd shop. Each ROW = one shop, each COLUMN = one product.
two_shops = np.array([
    [100, 250, 80, 400, 150],  # Shop 1
    [110, 240, 90, 380, 160],  # Shop 2
])
print("   Two shops:\n", two_shops)
print("   shape", two_shops.shape, "-> (2 shops, 5 products)")
