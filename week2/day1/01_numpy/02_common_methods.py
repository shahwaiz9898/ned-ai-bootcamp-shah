"""
Week 2, Day 1 — Class 1: Top NumPy Methods You Will Use Every Week
==================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/01_numpy/02_common_methods.py

Remember: in 2D shapes like (2, 3), the first number is ROWS and the second is COLUMNS.
Further reading: https://numpy.org/doc/stable/reference/routines.html
"""

import numpy as np


def demo_1_zeros_and_ones() -> None:
    print("=== Demo 1: np.zeros & np.ones ===")
    # WHY USE THESE?
    # Pre-allocate an empty grid/table before filling it with real data
    # (e.g., a blank black image of 0s, an empty score matrix, or starting ML weights).
    # Shape (2, 3) = 2 rows x 3 columns = 6 elements total.
    # Default dtype is float (0.0); pass dtype=int when you want whole numbers.
    print("np.zeros((2, 3)):\n", np.zeros((2, 3)))
    print("np.ones((2, 3), dtype=int):\n", np.ones((2, 3), dtype=int))


def demo_2_arange_and_linspace() -> None:
    print("=== Demo 2: np.arange & np.linspace ===")
    # np.arange(start, stop, step) = "array range" (just like Python's range(), but returns a NumPy array).
    # Use arange when you know the STEP SIZE (e.g., every 2 units). Stops BEFORE the end value (10).
    print("np.arange(0, 10, 2): ", np.arange(0, 10, 2))

    # np.linspace(start, stop, count) = "linearly spaced" numbers.
    # Use linspace when you know HOW MANY evenly spaced points you want (not the step size).
    # Unlike arange, linspace INCLUDES the end value (1.0).
    # Real-world use cases:
    # - Creating smooth x-axis points for plotting a curve (e.g., 100 points from 0 to 10)
    # - Testing ML probability thresholds (0%, 25%, 50%, 75%, 100% -> [0.0, 0.25, 0.5, 0.75, 1.0])
    # - Splitting a price/score range into equal buckets (bins) for histograms
    print("np.linspace(0, 1, 8):", np.linspace(0, 1, 8))


def demo_3_reshape() -> None:
    print("=== Demo 3: arr.reshape(rows, cols) ===")
    # WHY RESHAPE?
    # Data often arrives as a flat 1D list of numbers (e.g., 784 pixel values),
    # and you need to fold it into a 2D table/image (e.g., 28x28) without changing the values.
    # Rule: rows * cols MUST equal the total number of items (2 * 3 == 6).
    flat = np.arange(6)        # [0, 1, 2, 3, 4, 5] -> 6 items in 1D
    grid = flat.reshape(2, 3)  # Fold into 2 rows x 3 columns:
                               #   [[0, 1, 2],   <- Row 0
                               #    [3, 4, 5]]   <- Row 1
    print("1D flat:", flat)
    print("Reshaped to (2, 3):\n", grid)


def demo_4_stats_and_axis() -> None:
    print("=== Demo 4: mean, median, std & axis=0 vs axis=1 ===")
    # Shape is (3, 3) -> (rows, cols):
    #   axis=0 is the ROW axis (index 0 of shape) -> moves DOWN each column
    #   axis=1 is the COL axis (index 1 of shape) -> moves ACROSS each row
    # Rule: whichever axis you pass gets COLLAPSED (averaged away)!
    scores = np.array([
    #   English  Math  Science
        [80,     90,   85],  # Row 0: Student 1
        [70,     75,   80],  # Row 1: Student 2
        [95,     92,   98],  # Row 2: Student 3
    ])
    # mean   = average of all 9 numbers (765 / 9 = 85.0)
    # median = middle value when all 9 numbers are sorted ([70,75,80,80, 85, 90,92,95,98] -> 85.0)
    # std    = standard deviation (how spread out the numbers are from the average)
    print("Overall mean:", round(float(scores.mean()), 1), "| median:", float(np.median(scores)), "| std:", round(float(scores.std()), 1))

    # axis=0 collapses ROWS (goes vertically down each column -> 1 average per subject):
    #   English: (80 + 70 + 95) / 3 = 81.7
    #   Math:    (90 + 75 + 92) / 3 = 85.7
    #   Science: (85 + 80 + 98) / 3 = 87.7
    #   Result:  [81.7, 85.7, 87.7]
    print("Per-subject average (axis=0, down columns):", scores.mean(axis=0).round(1))

    # axis=1 collapses COLUMNS (goes horizontally across each row -> 1 average per student):
    #   Student 1: (80 + 90 + 85) / 3 = 85.0
    #   Student 2: (70 + 75 + 80) / 3 = 75.0
    #   Student 3: (95 + 92 + 98) / 3 = 95.0
    #   Result:    [85.0, 75.0, 95.0]
    print("Per-student average (axis=1, across rows): ", scores.mean(axis=1).round(1))


def demo_5_argmax_and_where() -> None:
    print("=== Demo 5: np.argmax, np.argmin & np.where ===")
    prices = np.array([49999, 249999, 54999, 299999, 134999])

    # argmax / argmin return the INDEX (position) of the largest / smallest item, NOT the value itself.
    # Real-world use case: finding WHICH phone/movie got the highest similarity score,
    # or WHICH class an AI model predicted with the highest probability.
    max_idx = int(np.argmax(prices))
    min_idx = int(np.argmin(prices))
    print("prices:", prices)
    print(f"argmax -> index {max_idx} (PKR {prices[max_idx]:,})")
    print(f"argmin -> index {min_idx} (PKR {prices[min_idx]:,})")

    # np.where(condition, value_if_true, value_if_false)
    # Fast, loop-free if/else applied to every item in the array at once (like ternary `cond ? a : b`).
    print("np.where (< 150k):", np.where(prices < 150000, "Budget", "Flagship"))


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_zeros_and_ones()
    # demo_2_arange_and_linspace()
    # demo_3_reshape()
    # demo_4_stats_and_axis()
    demo_5_argmax_and_where()


main()
