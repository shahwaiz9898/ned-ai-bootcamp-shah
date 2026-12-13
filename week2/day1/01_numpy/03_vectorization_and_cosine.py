"""
Week 2, Day 1 — Class 1: Vectorization, Vector Basics & Cosine Similarity
=========================================================================
Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week2/day1/01_numpy/03_vectorization_and_cosine.py

Further reading:
- np.dot():         https://numpy.org/doc/stable/reference/generated/numpy.dot.html
- np.linalg.norm(): https://numpy.org/doc/stable/reference/generated/numpy.linalg.norm.html
"""

import time
import numpy as np


def demo_1_vectorized_math() -> None:
    print("=== Demo 1: Vectorized Math (Zero Loops) ===")
    # "Vectorized" means applying one math operation to EVERY number in an array at once.
    # Instead of writing `[p / 280.0 for p in prices_pkr]`, NumPy divides the whole array in one step.
    prices_pkr = np.array([49999, 54999, 134999, 249999, 299999])
    # np.round(arr, decimals) rounds every element in the array at once.
    print("Prices in PKR:", prices_pkr)
    print("Prices in USD:", np.round(prices_pkr / 280.0, 2))
    discount = prices_pkr * 0.10        # 10% of each price
    final_price = prices_pkr - discount # price after subtracting 10%
    print("10% discount: ", np.round(discount, 0))
    print("Final price:  ", np.round(final_price, 0))


def demo_2_loop_vs_numpy_benchmark() -> None:
    print("=== Demo 2: Python Loop vs NumPy Vectorized (100,000 items) ===")
    # Why does vectorization matter? Python loops check types one item at a time.
    # NumPy runs compiled C code across contiguous memory, making bulk math much faster.
    # Task: add a flat PKR 500 delivery fee to 100,000 order prices.
    n = 100_000
    py_prices = list(range(1, n + 1))
    np_prices = np.arange(1, n + 1, dtype=np.float64)

    # 1. Plain Python for-loop: add 500 to each price one by one
    # time.perf_counter() is a stopwatch (in seconds); multiply by 1000 for milliseconds.
    t0 = time.perf_counter()
    py_result = []
    for price in py_prices:
        py_result.append(price + 500)
    t_loop = (time.perf_counter() - t0) * 1000

    # 2. NumPy vectorized: add 500 to all 100,000 prices in one line
    t0 = time.perf_counter()
    np_result = np_prices + 500
    t_vec = (time.perf_counter() - t0) * 1000

    print(f"Python loop:      {t_loop:.2f} ms (first={py_result[0]:.0f})")
    print(f"NumPy vectorized: {t_vec:.2f} ms (first={np_result[0]:.0f})")
    print(f"Speedup:          ~{t_loop / max(t_vec, 0.001):.1f}x faster")


def demo_3_vector_basics_2d() -> None:
    print("=== Demo 3: Vector Basics Practical (2D [x, y] Arrows) ===")
    # A vector is just an ordered list of numbers.
    # With 2 numbers [x, y], you can picture it as an arrow from (0, 0) to (x, y) on a chart.
    # Note: ints like [3, 4] also work here, but floats (3.0, 4.0) are standard for vectors because
    # division / unit vectors produce decimals ([0.6, 0.8]) and float64 avoids accidental int truncation.
    v = np.array([3.0, 4.0])   # x = 3, y = 4
    w = np.array([1.0, 2.0])   # x = 1, y = 2

    print("Vector v:", v, "| Vector w:", w)

    # Vector addition: add matching positions (x + x, y + y).
    print("v + w =", v + w, "  ([3+1, 4+2] = [4, 6])")
    # Scalar multiplication: stretch or shrink the arrow without changing its direction.
    print("2 * v =", 2 * v, "  ([2*3, 2*4] = [6, 8])")

    # np.linalg.norm(v) ("linear algebra norm") computes the arrow's length using Pythagoras:
    #   length = sqrt(x^2 + y^2) = sqrt(3^2 + 4^2) = sqrt(9 + 16) = 5.0
    length_v = np.linalg.norm(v)
    print(f"Length of [3, 4]: sqrt(3^2 + 4^2) = sqrt(25) = {length_v:.1f}")

    # Unit vector: shrink the arrow to length = 1.0 without changing its angle/ratio.
    # [3, 4] (length 5) -> [0.6, 0.8] (length 1): both have the exact same 3:4 ratio (0.6/0.8 == 3/4).
    unit_v = v / length_v
    print(f"Unit vector of [3, 4]: {unit_v} (new length = {np.linalg.norm(unit_v):.1f})")

    # Dot product: multiply matching positions, then add them up -> (3 * 1) + (4 * 2) = 11.0.
    # It measures how much two vectors point together (overlap), scaled by both lengths.
    dot_vw = np.dot(v, w)
    print(f"Dot product [3, 4] · [1, 2]: (3*1) + (4*2) = {dot_vw:.1f}")


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """
    Measure how similar two numeric vectors are on a 0.0 (unrelated) to 1.0 (identical pattern) scale.
    Real-world uses: "More Like This" recommendations, similar products, and RAG document search.
    - np.dot(a, b): multiplies matching positions and sums them (overlap).
    - np.linalg.norm(a): computes arrow length sqrt(a0^2 + a1^2 + ...).
    - Dividing by (norm(a) * norm(b)) cancels out raw size so we compare pattern/direction only.
    """
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:  # Guard against division-by-zero if either vector is all zeros [0, 0, ...]
        return 0.0
    return float(np.dot(a, b) / denom)


def demo_4_cosine_similarity() -> None:
    print("=== Demo 4: Cosine Similarity on Phone Vectors ===")
    # Represent each phone as a 3-number feature vector: [ram_gb, battery_thousands_mah, camera_tens_mp]
    # WHY FLOATS (5.0 instead of 5000, 10.8 instead of 108)?
    #   1. Scaling: divide battery by 1000 and camera by 10 so all 3 numbers sit on a similar scale (~1 to 11),
    #      preventing raw battery (5000) from drowning out RAM (8) during cosine similarity:
    #        - RAM (GB):      no change  -> 8 GB = 8.0,   4 GB = 4.0
    #        - Battery (mAh): / 1000     -> 5000 / 1000 = 5.0,  3200 / 1000 = 3.2
    #        - Camera (MP):   / 10       -> 108 / 10 = 10.8,    12 / 10 = 1.2
    #   2. Decimals: scaled values like 3.2 and 10.8 need float64 (standard for ML vectors).
    phone_a = np.array([8.0, 5.0, 10.8])   # Redmi Note 13   (8 GB, 5000/1000=5.0, 108/10=10.8)
    phone_b = np.array([8.0, 5.0, 10.8])   # Infinix Zero 30 (same spec balance -> 100% match)
    phone_c = np.array([4.0, 3.2, 1.2])    # iPhone 13       (4 GB, 3200/1000=3.2, 12/10=1.2 -> lower match)

    print(f"Phone A vs Phone B similarity: {cosine_similarity(phone_a, phone_b) * 100:.1f}%")
    print(f"Phone A vs Phone C similarity: {cosine_similarity(phone_a, phone_c) * 100:.1f}%")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_vectorized_math()
    # demo_2_loop_vs_numpy_benchmark()
    demo_3_vector_basics_2d()
    # demo_4_cosine_similarity()


main()
