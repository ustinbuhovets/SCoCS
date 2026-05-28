"""
Lab 4 - Task 6: Interactive menu — Pandas / Credit Card Fraud (Variant 8)
Description: Load dataset, run Task A and Task B, show Pandas features
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import os
import pandas as pd

from .data_loader import load_or_generate
from .analysis import DataFrameExplorer, FraudAnalyzer, display

# ── Paths ─────────────────────────────────────────────────────────────────────
_BASE     = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
_OUT      = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
CSV_PATH  = os.path.join(_BASE, "creditcard.csv")


# ── Input helpers ─────────────────────────────────────────────────────────────

def _input_choice(prompt: str, valid: set) -> str:
    while True:
        c = input(prompt).strip().lower()
        if c in valid:
            return c
        print(f"  ✗ Enter one of: {', '.join(sorted(valid))}")


# ── State ─────────────────────────────────────────────────────────────────────

_df:       pd.DataFrame      = None
_explorer: DataFrameExplorer = None
_analyzer: FraudAnalyzer     = None


def _require_data() -> bool:
    if _df is None:
        print("  ✗ No data loaded. Use option 1 first.")
        return False
    return True


# ── Actions ───────────────────────────────────────────────────────────────────

def _load_data() -> None:
    global _df, _explorer, _analyzer
    print(f"\n  ── Load / Generate Dataset ──")
    print(f"  Expected path: {CSV_PATH}")
    print(f"  (Place the real Kaggle file there, or press Enter to use synthetic data)")
    custom = input("  Custom CSV path [Enter = default]: ").strip()
    path = custom if custom else CSV_PATH

    _df       = load_or_generate(path, n_rows=1000)
    _explorer = DataFrameExplorer(_df)
    _analyzer = FraudAnalyzer(_df)
    print(f"\n  ✓ {_explorer}")
    print(f"  ✓ {_analyzer}")


def _show_info() -> None:
    if not _require_data(): return
    _explorer.show_info()


def _demo_series() -> None:
    if not _require_data(): return
    _explorer.demo_series()


def _run_task_a() -> None:
    if not _require_data(): return
    result = _explorer.run_task_a()
    # Save to CSV
    os.makedirs(_OUT, exist_ok=True)
    out_path = os.path.join(_OUT, "task6_task_a.csv")
    result.to_csv(out_path, index=False)
    print(f"  ✓ Saved Task A result → {out_path}")


def _run_task_b() -> None:
    if not _require_data(): return
    _analyzer.run_task_b()


def _show_groupby() -> None:
    if not _require_data(): return
    _analyzer.show_groupby_stats()
    _analyzer.show_time_series_stats()


def _demo_loc_iloc() -> None:
    """Extra demo: .loc and .iloc comparison."""
    if not _require_data(): return
    print("\n  ── .loc vs .iloc demo ──")
    df = _df

    print("\n  .iloc[0:3, 0:3]  (rows 0-2, first 3 cols by position):")
    display(df.iloc[0:3, 0:3])

    print("  .loc[0:2, ['Time','Amount','Class']]  (by labels):")
    display(df.loc[0:2, ["Time", "Amount", "Class"]])

    print("  .loc[df['Class']==1, 'Amount'].head()  (boolean .loc):")
    display(df.loc[df["Class"] == 1, "Amount"].head())

    # Show all 5 required column indices demo
    print(f"\n  Columns at index 1, 3, 5:")
    print(f"    {list(df.columns[[1, 3, 5]])}")
    display(df.iloc[:5, [1, 3, 5]], "First 5 rows, cols [1,3,5]")


# ── Main entry point ──────────────────────────────────────────────────────────

def run() -> None:
    """Entry point for Task 6 interactive session."""
    print("\n" + "═" * 58)
    print("   LAB 4 — TASK 6 — Pandas / Credit Card Fraud  (Variant 8)")
    print("   Dataset: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud")
    print("═" * 58)

    MENU = """
  ┌──────────────────────────────────────────────────────────┐
  │  1  Load / generate dataset                               │
  │  2  Dataset info (shape, dtypes, head, describe)          │
  │  3  Series demo (.iloc, .loc, stats)                      │
  │  4  TASK A — DataFrame: first 10 rows, cols [1,3,5]+id   │
  │  5  TASK B — Mean Amount for fraud (Class=1)              │
  │  6  GroupBy stats + time analysis                         │
  │  7  .loc vs .iloc demo                                    │
  │  0  Return to main menu                                   │
  └──────────────────────────────────────────────────────────┘"""

    while True:
        print(MENU)
        choice = _input_choice(
            "  Choice : ",
            {"0","1","2","3","4","5","6","7"}
        )

        if   choice == "1": _load_data()
        elif choice == "2": _show_info()
        elif choice == "3": _demo_series()
        elif choice == "4": _run_task_a()
        elif choice == "5": _run_task_b()
        elif choice == "6": _show_groupby()
        elif choice == "7": _demo_loc_iloc()
        elif choice == "0": break