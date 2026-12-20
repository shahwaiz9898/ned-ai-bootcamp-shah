"""
Week 3, Day 2, Chapter 5: Imputing, Encoding & Scaling (8-Row Messy Table)
==========================================================================
First-time setup (install packages once in your active .venv):
  pip install -r week3/requirements.txt

Run ONE focused demo at a time (uncomment the next demo inside main()):
  python week3/day2/05_features_pipelines_and_tuning/01_imputing_encoding_scaling.py

WHAT PROBLEM WE ARE SOLVING & WHAT WE ARE TRYING TO ACHIEVE:
- Real-world tables are messy in 3 ways that break ML models:
    1. Missing numbers (`None` / `NaN`) -> models crash if you pass blank cells.
    2. Text categories (`"Karachi"`, `"Lahore"`) -> models only understand numbers.
    3. Mixed number scales (`age` ~30 vs `salary_pkr` ~150,000) -> big numbers drown out small ones.
- Scikit-learn solves all 3 with **Transformers** that learn statistics from TRAINING rows via `.fit()`:
    * SimpleImputer   -> learns the middle value (`statistics_`) to fill missing numbers.
    * OneHotEncoder   -> learns seen text categories (`categories_`) and turns them into 0/1 columns.
    * StandardScaler  -> learns training average (`mean_`) and spread (`scale_`) to put columns on the same scale.
- Demo 1: Fill missing numbers (`SimpleImputer`) and turn text cities into 0/1 columns (`OneHotEncoder`).
- Demo 2: Put `age` and `salary_pkr` on the same scale (`StandardScaler` vs `MinMaxScaler`) and learn
          which models actually need scaling.
"""

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, StandardScaler

# Turn off scientific notation (e.g. show 80000 instead of 8.0e+04) so output is easy to read:
np.set_printoptions(suppress=True)

# Small 8-row messy employee dataset you can read completely in one glance:
EMPLOYEES = pd.DataFrame([
    {"age": 24,   "salary_pkr": 80_000,  "city": "Karachi"},
    {"age": 28,   "salary_pkr": 120_000, "city": "Lahore"},
    {"age": None, "salary_pkr": 150_000, "city": "Karachi"},    # missing age!
    {"age": 35,   "salary_pkr": None,    "city": "Islamabad"},  # missing salary!
    {"age": 42,   "salary_pkr": 260_000, "city": "Lahore"},
    {"age": 31,   "salary_pkr": 140_000, "city": "Karachi"},
    {"age": 26,   "salary_pkr": 95_000,  "city": "Islamabad"},
    {"age": 38,   "salary_pkr": 210_000, "city": "Lahore"},
])


def demo_1_impute_and_encode() -> None:
    """Fill missing numeric values with SimpleImputer and turn text cities into 0/1 columns."""
    print("=== Demo 1: SimpleImputer (Fill Blanks) & OneHotEncoder (Text -> 0/1) ===")

    # 1) SimpleImputer:
    #    - What goes in:  2D table of numeric columns (`EMPLOYEES[["age", "salary_pkr"]]`) with blanks.
    #    - What happens:  .fit_transform() finds the median of each column and fills blanks with it.
    #    - What comes out: a clean 2D array with zero missing values (saved medians live in `imputer.statistics_`).
    imputer = SimpleImputer(strategy="median")
    clean_nums = imputer.fit_transform(EMPLOYEES[["age", "salary_pkr"]])
    print(f"Learned medians (imputer.statistics_): age={imputer.statistics_[0]:.0f}, salary_pkr={imputer.statistics_[1]:,.0f}")
    print("First 4 rows after filling blanks (comparing untouched vs fixed rows):")
    for idx in range(4):
        orig_age = EMPLOYEES.loc[idx, "age"]
        orig_sal = EMPLOYEES.loc[idx, "salary_pkr"]
        new_age, new_sal = clean_nums[idx]
        if pd.isna(orig_age):
            note = f"(age was None -> filled with median {new_age:.0f})"
        elif pd.isna(orig_sal):
            note = f"(salary_pkr was None -> filled with median {new_sal:,.0f})"
        else:
            note = "(untouched, had no blanks)"
        print(f"  Row {idx + 1}: age={new_age:.0f}, salary_pkr={new_sal:,.0f}  {note}")

    # 2) OneHotEncoder:
    #    - What goes in:  2D text column (`EMPLOYEES[["city"]]`).
    #    - What happens:  creates one 0/1 column per unique city (Islamabad, Karachi, Lahore).
    #    - sparse_output=False: return a normal readable table (array) instead of a compressed memory format.
    #    - handle_unknown="ignore": if a brand-new city ("Quetta") arrives later, output [0, 0, 0] instead of crashing!
    encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
    encoded = encoder.fit_transform(EMPLOYEES[["city"]])
    print("\nLearned categories (encoder.categories_):", encoder.categories_[0].tolist())
    print("First 3 rows turned into 0/1 columns:\n", encoded[:3])

    # Test a brand-new city that was NEVER seen during .fit():
    unseen_city = pd.DataFrame([{"city": "Quetta"}])
    print("Unseen city ('Quetta') safely becomes:", encoder.transform(unseen_city)[0].tolist())


def demo_2_scaling_and_model_families() -> None:
    """Compare StandardScaler vs MinMaxScaler on age (~30) and salary_pkr (~150,000)."""
    print("=== Demo 2: Scaling (Put Small & Big Numbers on the Same Ruler) ===")

    # WHY DO WE NEED SCALING AT ALL?
    #   Look at our two columns:
    #     - age        is around 24 to 42        (span of ~18)
    #     - salary_pkr is around 80,000 to 260,000 (span of ~180,000 -> 10,000x bigger!)
    #   Models that measure straight-line distance (like K-Means) square those differences:
    #   a small 10,000 PKR salary gap adds 100,000,000, while a big 20-year age gap adds only 400!
    #   Without scaling, salary_pkr completely drowns out age. Scaling puts both on the same ruler.

    # First fill missing values so the scalers have clean numbers to work with:
    clean_nums = SimpleImputer(strategy="median").fit_transform(EMPLOYEES[["age", "salary_pkr"]])

    # 1) StandardScaler (the most common default in ML):
    #    - What .fit() learns: each column's average (`mean_`) and typical spread (`scale_` = std dev).
    #    - Formula .transform() applies:  (value - mean) / std
    #    - What comes out: 0.0 = average, +1.0 = one step above average, -1.0 = one step below average.
    #    - Why teams prefer it: handles occasional extreme outliers much better than MinMaxScaler.
    std_scaler = StandardScaler().fit(clean_nums)

    # 2) MinMaxScaler (0% to 100% progress bar):
    #    - What .fit() learns: the smallest (`data_min_`) and largest (`data_max_`) value in each column.
    #    - Formula .transform() applies:  (value - min) / (max - min)
    #    - What comes out: exact range 0.0 (smallest row) to 1.0 (largest row).
    #    - Watch-out: one extreme outlier (e.g. a billionaire salary) squishes everyone else near 0.00!
    mm_scaler = MinMaxScaler().fit(clean_nums)

    print(f"StandardScaler learned -> avg age={std_scaler.mean_[0]:.1f} (step={std_scaler.scale_[0]:.1f}), "
          f"avg salary={std_scaler.mean_[1]:,.0f} (step={std_scaler.scale_[1]:,.0f})")
    print(f"MinMaxScaler   learned -> age range={mm_scaler.data_min_[0]:.0f}..{mm_scaler.data_max_[0]:.0f}, "
          f"salary range={mm_scaler.data_min_[1]:,.0f}..{mm_scaler.data_max_[1]:,.0f}\n")

    std_rows = std_scaler.transform(clean_nums)
    mm_rows = mm_scaler.transform(clean_nums)
    print("Sample rows side-by-side (Original -> StandardScaler 'steps from avg' | MinMaxScaler '0%..100%'):")
    for idx in [0, 1, 2, 4]:
        age_val, sal_val = clean_nums[idx]
        s_age, s_sal = std_rows[idx]
        m_age, m_sal = mm_rows[idx]
        print(
            f"  Row {idx + 1}: age={age_val:.0f}, salary={sal_val:>7,.0f}  ->  "
            f"Standard=[{s_age:+.2f}, {s_sal:+.2f}]  |  MinMax=[{m_age:.0%}, {m_sal:.0%}]"
        )

    print("\nWhy is StandardScaler negative for Row 1 and positive for Row 5?")
    print("  StandardScaler puts the AVERAGE at 0.00 (below average = negative, above average = positive):")
    print("  - Row 1 (age=24): (24 - 31.9) / 5.7 = -7.9 / 5.7 = -1.37  (below average -> negative)")
    print("  - Row 5 (age=42): (42 - 31.9) / 5.7 = +10.1 / 5.7 = +1.77 (above average -> positive)")
    print("  Negative does NOT mean 'bad'; it just means below the group average (like -5C is below 0C).")

    # RULE: Always .fit() scalers on TRAINING rows only, then .transform() validation/test/new rows!
    print("\nWhich models actually care about scaling?")
    print("  - K-Means (distance-based):    VERY important (otherwise big numbers drown out small ones)")
    print("  - Logistic Regression:         Helpful (keeps weights balanced & training fast)")
    print("  - Decision Trees / Forests:    NOT needed (trees only check `<= cutoff`, not distances)")


def main() -> None:
    # Uncomment ONE demo at a time during class so terminal output stays clear:
    # demo_1_impute_and_encode()
    demo_2_scaling_and_model_families()


if __name__ == "__main__":
    main()
