"""
Lab 4 - Task 6: Pandas analysis — Credit Card Fraud (Variant 8)
Description: Series, DataFrame creation, .iloc/.loc, statistical methods
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07

TASK A (Variant 8):
    Create DataFrame from first 10 rows containing only columns
    with indices 1, 3, 5 (.iloc). Add transaction_id column.

TASK B (Variant 8):
    What is the average transaction Amount for fraudulent
    operations (Class == 1)? Round to hundredths.
"""

import pandas as pd
import numpy as np
from typing import Tuple


# ─────────────────────────────────────────────────────────────────────────────
# HELPER: display — works in both Jupyter and console
# ─────────────────────────────────────────────────────────────────────────────

def display(obj, title: str = "") -> None:
    """Print a pandas object with an optional title header.

    Mimics IPython display() for console environments.

    Args:
        obj  : Any pandas Series or DataFrame.
        title: Optional section label.
    """
    if title:
        print(f"\n  ── {title} ──")
    print(obj.to_string() if isinstance(obj, (pd.Series, pd.DataFrame)) else str(obj))
    print()


# ─────────────────────────────────────────────────────────────────────────────
# TASK A — Series, DataFrame creation, .iloc / .loc
# ─────────────────────────────────────────────────────────────────────────────

class DataFrameExplorer:
    """Performs Task A operations on the Credit Card dataset.

    Demonstrates:
        - pd.Series creation from a DataFrame column
        - pd.DataFrame creation from first N rows
        - .iloc for column index selection
        - .loc for label-based access
        - Adding a new column
        - display() function
        - Static class attributes, @property, __str__, __repr__
    """

    # static class attributes
    TARGET_COL_INDICES: list = [1, 3, 5]   # columns by index (Task A spec)
    N_HEAD_ROWS:        int  = 10           # first N rows (Task A spec)

    def __init__(self, df: pd.DataFrame) -> None:
        """Initialise with a full dataset DataFrame.

        Args:
            df: Full Credit Card Fraud DataFrame.
        """
        self._df:        pd.DataFrame = df
        self._task_a_df: pd.DataFrame = pd.DataFrame()

    # --- property ---

    @property
    def full_df(self) -> pd.DataFrame:
        """Full original DataFrame (read-only)."""
        return self._df

    @property
    def task_a_df(self) -> pd.DataFrame:
        """Result DataFrame built by run_task_a() (read-only)."""
        return self._task_a_df

    # ── DataFrame info ────────────────────────────────────────────────────────

    def show_info(self) -> None:
        """Print shape, dtypes, head and describe() of the full dataset."""
        print(f"\n  Shape      : {self._df.shape[0]:,} rows × {self._df.shape[1]} columns")
        print(f"  Columns    : {list(self._df.columns)}")
        print(f"\n  dtypes:\n{self._df.dtypes.to_string()}")
        print(f"\n  HEAD (3 rows):")
        display(self._df.head(3))
        print(f"  DESCRIBE:")
        display(self._df[["Time", "Amount", "Class"]].describe().round(3))

    # ── Series demo ───────────────────────────────────────────────────────────

    def demo_series(self) -> pd.Series:
        """Create a Series from the Amount column and demonstrate operations.

        Returns:
            pd.Series of Amount values.
        """
        print("\n" + "─" * 55)
        print("  SERIES DEMO")
        print("─" * 55)

        # 1. Create Series from DataFrame column
        amount_series = pd.Series(self._df["Amount"], name="Amount")
        display(amount_series.head(8), "Series from 'Amount' column (first 8)")

        # 2. Access via .iloc (positional)
        print(f"  .iloc[0]  = {amount_series.iloc[0]:.2f}  (first element by position)")
        print(f"  .iloc[-1] = {amount_series.iloc[-1]:.2f}  (last element by position)")
        print(f"  .iloc[2:5]= {list(amount_series.iloc[2:5].round(2))}  (slice 2-4)")

        # 3. Access via .loc (label/index)
        print(f"\n  .loc[0]   = {amount_series.loc[0]:.2f}   (by index label 0)")
        print(f"  .loc[3]   = {amount_series.loc[3]:.2f}   (by index label 3)")

        # 4. Basic stats on Series
        print(f"\n  Series stats:")
        print(f"    mean()  = {amount_series.mean():.2f}")
        print(f"    median()= {amount_series.median():.2f}")
        print(f"    std()   = {amount_series.std():.2f}")
        print(f"    min()   = {amount_series.min():.2f}")
        print(f"    max()   = {amount_series.max():.2f}")

        return amount_series

    # ── TASK A ────────────────────────────────────────────────────────────────

    def run_task_a(self) -> pd.DataFrame:
        """Execute Task A: first 10 rows, cols [1,3,5] via .iloc, add id column.

        Steps:
            1. Take first 10 rows with .iloc[:10, :]
            2. Select columns at positions 1, 3, 5 with .iloc[:, [1,3,5]]
            3. Add a 'transaction_id' column

        Returns:
            Resulting pd.DataFrame (also stored in self._task_a_df).
        """
        print("\n" + "═" * 55)
        print("  TASK A — Variant 8")
        print("  DataFrame from first 10 rows, columns at index 1, 3, 5")
        print("═" * 55)

        # Step 1: first 10 rows
        first_10 = self._df.iloc[:self.N_HEAD_ROWS, :]
        print(f"\n  Step 1 — .iloc[:{self.N_HEAD_ROWS}, :]  →  shape: {first_10.shape}")
        display(first_10[["Time", "Amount", "Class"]])

        # Step 2: select columns by index position 1, 3, 5
        result = self._df.iloc[:self.N_HEAD_ROWS, self.TARGET_COL_INDICES].copy()
        selected_names = [self._df.columns[i] for i in self.TARGET_COL_INDICES]
        print(f"  Step 2 — .iloc[:10, {self.TARGET_COL_INDICES}]")
        print(f"           Selected columns: {selected_names}")
        display(result, "DataFrame after .iloc selection")

        # Step 3: add transaction_id column
        result.insert(0, "transaction_id",
                      [f"TXN-{str(i).zfill(5)}" for i in result.index])
        result = result.reset_index(drop=True)

        print("  Step 3 — Added 'transaction_id' column:")
        display(result, "Final Task A DataFrame")

        self._task_a_df = result
        return result

    # ── magic ─────────────────────────────────────────────────────────────────

    def __str__(self) -> str:
        return (
            f"DataFrameExplorer | "
            f"{self._df.shape[0]:,} rows × {self._df.shape[1]} cols"
        )

    def __repr__(self) -> str:
        return f"DataFrameExplorer(df.shape={self._df.shape})"


# ─────────────────────────────────────────────────────────────────────────────
# TASK B — statistical analysis
# ─────────────────────────────────────────────────────────────────────────────

class FraudAnalyzer:
    """Performs Task B and broader statistical analysis on fraud data.

    Demonstrates:
        - Boolean indexing / filtering
        - groupby + aggregate
        - Statistical methods: mean, median, std, describe
        - .loc access
        - Inheritance from DataFrameExplorer concept (composition here)
        - __str__, __repr__, @property
    """

    def __init__(self, df: pd.DataFrame) -> None:
        """Initialise with dataset.

        Args:
            df: Full Credit Card Fraud DataFrame.
        """
        self._df = df

    @property
    def fraud_df(self) -> pd.DataFrame:
        """Sub-DataFrame containing only fraudulent transactions."""
        return self._df.loc[self._df["Class"] == 1]

    @property
    def legit_df(self) -> pd.DataFrame:
        """Sub-DataFrame containing only legitimate transactions."""
        return self._df.loc[self._df["Class"] == 0]

    # ── TASK B ────────────────────────────────────────────────────────────────

    def run_task_b(self) -> float:
        """Execute Task B: average Amount for Class == 1, rounded to 2 dp.

        Returns:
            Float mean amount for fraudulent transactions.
        """
        print("\n" + "═" * 55)
        print("  TASK B — Variant 8")
        print("  Average transaction Amount for fraudulent ops (Class=1)")
        print("═" * 55)

        fraud = self.fraud_df
        legit = self.legit_df

        print(f"\n  Total rows            : {len(self._df):,}")
        print(f"  Fraudulent (Class=1)  : {len(fraud):,}  "
              f"({len(fraud)/len(self._df)*100:.2f}%)")
        print(f"  Legitimate (Class=0)  : {len(legit):,}")

        # ── Answer: mean Amount for fraud ──
        mean_fraud = round(float(fraud["Amount"].mean()), 2)
        mean_legit = round(float(legit["Amount"].mean()), 2)

        print(f"\n  ► Mean Amount (fraud)  = {mean_fraud:.2f} USD")
        print(f"  ► Mean Amount (legit)  = {mean_legit:.2f} USD")
        if mean_legit != 0:
            ratio = round(mean_fraud / mean_legit, 2)
            print(f"  ► Ratio (fraud/legit)  = {ratio}×")

        # ── Additional stats for fraud Amount ──
        fa = fraud["Amount"]
        print(f"\n  Fraud Amount stats:")
        print(f"    median = {fa.median():.2f}")
        print(f"    std    = {fa.std():.2f}")
        print(f"    min    = {fa.min():.2f}")
        print(f"    max    = {fa.max():.2f}")

        display(fraud[["transaction_id" if "transaction_id" in fraud.columns
                        else "Amount", "Amount", "Class"]].head(5)
                if "transaction_id" in fraud.columns
                else fraud[["Amount", "Class"]].head(5),
                "Sample fraudulent rows")

        return mean_fraud

    # ── Extra stats demo ──────────────────────────────────────────────────────

    def show_groupby_stats(self) -> None:
        """Show mean/std of Amount grouped by Class."""
        print("\n  ── GroupBy Class — Amount stats ──")
        grouped = self._df.groupby("Class")["Amount"].agg(
            ["mean", "median", "std", "min", "max", "count"]
        ).round(2)
        grouped.index = grouped.index.map({0: "Legitimate", 1: "Fraudulent"})
        display(grouped, "Amount statistics by Class")

    def show_time_series_stats(self) -> None:
        """Show basic time-based statistics."""
        print("\n  ── Time stats ──")
        print(f"  First transaction : {self._df['Time'].min():.0f} s")
        print(f"  Last  transaction : {self._df['Time'].max():.0f} s")
        print(f"  Duration          : "
              f"{(self._df['Time'].max()-self._df['Time'].min())/3600:.1f} hours")

    # ── magic ─────────────────────────────────────────────────────────────────

    def __str__(self) -> str:
        return (
            f"FraudAnalyzer | {len(self._df):,} rows | "
            f"fraud={len(self.fraud_df)} ({len(self.fraud_df)/len(self._df)*100:.1f}%)"
        )

    def __repr__(self) -> str:
        return f"FraudAnalyzer(df.shape={self._df.shape})"