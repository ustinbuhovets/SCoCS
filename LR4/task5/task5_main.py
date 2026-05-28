"""
Lab 4 - Task 5: Interactive menu for NumPy matrix operations (Variant 8)
Description: Generate matrix, sort by last column, compute mean two ways, show stats
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import numpy as np

from .matrix_ops import (
    RandomMatrix,
    MatrixAnalyzer,
    numpy_demo_creation,
    numpy_demo_indexing,
    numpy_demo_operations,
)


# ── Input helpers ─────────────────────────────────────────────────────────────

def _input_choice(prompt: str, valid: set) -> str:
    while True:
        c = input(prompt).strip()
        if c in valid:
            return c
        print(f"  ✗ Enter one of: {', '.join(sorted(valid))}")


def _input_int(prompt: str, lo: int = 1, hi: int = 20) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            v = int(raw)
            if lo <= v <= hi:
                return v
            print(f"  ✗ Enter a value between {lo} and {hi}.")
        except ValueError:
            print("  ✗ Enter a valid integer.")


# ── State ─────────────────────────────────────────────────────────────────────

_matrix:   RandomMatrix   = None
_analyzer: MatrixAnalyzer = None


def _require_matrix() -> bool:
    if _matrix is None:
        print("  ✗ No matrix yet. Use option 1 to generate one.")
        return False
    return True


# ── Actions ───────────────────────────────────────────────────────────────────

def _generate_matrix() -> None:
    global _matrix, _analyzer
    print("\n  ── Generate random integer matrix ──")
    n    = _input_int("  Rows    n (1-15): ", 2, 15)
    m    = _input_int("  Cols    m (2-15): ", 2, 15)
    low  = _input_int("  Min value  (-50 to 0) : ", -50, 0)
    high = _input_int("  Max value  (1 to 50)  : ", 1, 50)

    use_seed = _input_choice("  Fix random seed? (y/n): ", {"y", "n"})
    seed = None
    if use_seed == "y":
        seed = _input_int("  Seed (1-9999): ", 1, 9999)

    _matrix   = RandomMatrix(n, m, low=low, high=high, seed=seed)
    _analyzer = MatrixAnalyzer(_matrix)

    print(f"\n  ✓ {_matrix.describe()}")
    print(f"  Total elements : {len(_matrix)}  (via __len__)")
    print(f"  repr()         : {repr(_matrix)}")
    print(f"\n  Matrix A [{n}×{m}]:")
    print(_matrix)


def _show_variant_task() -> None:
    """Variant 8 main task: sort by last column desc + mean two ways."""
    if not _require_matrix():
        return

    print("\n" + "═" * 58)
    print("  VARIANT 8 TASK")
    print("  Sort matrix by DESCENDING values of the LAST COLUMN")
    print("  Compute mean of last column — two ways")
    print("═" * 58)

    # ── original last column ───────────────────────────────────────────────
    last_col = _analyzer.last_col
    print(f"\n  Last column of original matrix: {last_col}")

    # ── sorted matrix ──────────────────────────────────────────────────────
    sorted_m = _analyzer.sorted_matrix
    n, m = _matrix.shape
    print(f"\n  Matrix sorted by last column (descending)  [{n}×{m}]:")
    header = "  " + "  ".join(f"{'col '+str(j):>6}" for j in range(m))
    print(header)
    print("  " + "─" * (7 * m))
    for i, row in enumerate(sorted_m):
        mark = " ◄ last col" if True else ""
        print("  " + "  ".join(f"{v:6d}" for v in row)
              + (f"   [{row[-1]:+d}]" if True else ""))

    # ── mean two ways ──────────────────────────────────────────────────────
    last_col_sorted = sorted_m[:, -1]
    mean_np  = MatrixAnalyzer.mean_numpy(last_col_sorted)
    mean_man = MatrixAnalyzer.mean_manual(last_col_sorted)

    print(f"\n  Mean of last column (sorted):")
    print(f"    1) np.mean()      = {mean_np:>8.2f}  ← standard NumPy function")
    print(f"    2) manual formula = {mean_man:>8.2f}  ← sum/n loop")
    print(f"    Results match     : {mean_np == mean_man}")
    print("═" * 58)


def _show_statistics() -> None:
    """Show all 5 required statistical functions on the matrix."""
    if not _require_matrix():
        return

    flat = _matrix.data.flatten()
    last = _analyzer.last_col

    print("\n" + "─" * 55)
    print(_analyzer.full_stats(flat,  label="All matrix elements (flattened)"))
    print()
    print(_analyzer.full_stats(last,  label="Last column"))
    print("─" * 55)


def _show_numpy_demo_creation() -> None:
    if not _require_matrix():
        return
    n, m = _matrix.shape
    print(numpy_demo_creation(n, m))


def _show_numpy_demo_indexing() -> None:
    if not _require_matrix():
        return
    print(numpy_demo_indexing(_matrix))


def _show_numpy_demo_operations() -> None:
    if not _require_matrix():
        return
    print(numpy_demo_operations(_matrix))


def _show_oop_demo() -> None:
    """Demonstrate OOP features of the matrix classes."""
    if not _require_matrix():
        return
    print("\n  ── OOP Demo ──")
    print(f"  str()           : (matrix printed above)")
    print(f"  repr()          : {repr(_matrix)}")
    print(f"  len()           : {len(_matrix)} elements total")
    print(f"  m[0]            : {_matrix[0]}  (first row via __getitem__)")
    print(f"  m[:, -1]        : {_matrix[:, -1]}  (last col via __getitem__)")
    print(f"  shape property  : {_matrix.shape}")
    print(f"  describe()      : {_matrix.describe()}")
    print(f"  total_instances : {RandomMatrix.total_instances()}")
    print(f"  DEFAULT_RANGE   : {RandomMatrix.DEFAULT_RANGE}  (static attr)")
    print(f"  analyzer str()  : {_analyzer}")


# ── Main entry point ──────────────────────────────────────────────────────────

def run() -> None:
    """Entry point for Task 5 interactive session."""
    print("\n" + "═" * 58)
    print("   LAB 4 — TASK 5 — NumPy Matrix Operations  (Variant 8)")
    print("   Sort by last column ↓ | Mean two ways")
    print("═" * 58)

    MENU = """
  ┌──────────────────────────────────────────────────────┐
  │  1  Generate random matrix                            │
  │  2  VARIANT 8 TASK: sort + mean (two ways)           │
  │  3  Statistical functions (mean/median/corr/var/std)  │
  │  4  Demo: array creation (zeros, ones, eye…)          │
  │  5  Demo: indexing & slices                           │
  │  6  Demo: universal (element-wise) operations         │
  │  7  OOP demo (repr, len, __getitem__, static attrs)   │
  │  0  Return to main menu                               │
  └──────────────────────────────────────────────────────┘"""

    while True:
        print(MENU)
        choice = _input_choice(
            "  Choice : ",
            {"0","1","2","3","4","5","6","7"}
        )

        if   choice == "1": _generate_matrix()
        elif choice == "2": _show_variant_task()
        elif choice == "3": _show_statistics()
        elif choice == "4": _show_numpy_demo_creation()
        elif choice == "5": _show_numpy_demo_indexing()
        elif choice == "6": _show_numpy_demo_operations()
        elif choice == "7": _show_oop_demo()
        elif choice == "0": break