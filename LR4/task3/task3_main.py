"""
Lab 4 - Task 3: Interactive menu for arcsin series (Variant 8)
Description: User interface for series computation and plotting
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import os
import numpy as np

from .series_calculator import ArcsinSeries
from .plotter import SeriesPlotter

# ── Paths ─────────────────────────────────────────────────────────────────────
_OUT  = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
PLOT_PATH = os.path.join(_OUT, "task3_arcsin_plot.png")


# ── Input helpers ─────────────────────────────────────────────────────────────

def _input_choice(prompt: str, valid: set) -> str:
    while True:
        c = input(prompt).strip()
        if c in valid:
            return c
        print(f"  ✗ Enter one of: {', '.join(sorted(valid))}")


def _input_float(prompt: str, lo: float = -1.0, hi: float = 1.0) -> float:
    while True:
        raw = input(prompt).strip().replace(",", ".")
        try:
            v = float(raw)
            if lo <= v <= hi:
                return v
            print(f"  ✗ Value must be in [{lo}, {hi}].")
        except ValueError:
            print("  ✗ Enter a valid number.")


def _input_int(prompt: str, lo: int = 1) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            v = int(raw)
            if v >= lo:
                return v
            print(f"  ✗ Value must be ≥ {lo}.")
        except ValueError:
            print("  ✗ Enter a valid integer.")


# ── Actions ───────────────────────────────────────────────────────────────────

def _show_table(series: ArcsinSeries) -> None:
    """Print the generated comparison table."""
    table = series.table
    if not table:
        print("  ✗ No table yet — generate one first (option 2).")
        return

    print(f"\n  {series.series_name}")
    print(f"  {'x':>8}  {'n':>5}  {'F(x)':>14}  {'Math F(x)':>14}  {'|error|':>12}")
    print("  " + "─" * 60)
    for r in table:
        print(
            f"  {r['x']:>8.4f}  {r['n']:>5d}  "
            f"{r['F(x)']:>14.10f}  {r['Math F(x)']:>14.10f}  "
            f"{r['eps']:>12.2e}"
        )
    print(f"\n  Rows in table: {len(series)}")


def _generate_table(series: ArcsinSeries) -> None:
    """Ask user for x range and step, compute table."""
    print("\n  ── Generate table ──")
    n_pts = _input_int("  Number of x points (e.g. 20): ", lo=2)
    x_values = list(np.linspace(-0.95, 0.95, n_pts))
    rows = series.generate_table(x_values)
    print(f"  ✓ Table generated: {len(rows)} rows.")
    _show_table(series)


def _show_statistics(series: ArcsinSeries) -> None:
    """Compute and display statistics for F(x) values in the table."""
    if not series.table:
        print("  ✗ Generate table first (option 2).")
        return
    fx_values = [r["F(x)"] for r in series.table]
    print(f"\n  Statistics for F(x) values ({len(fx_values)} points):")
    print(series.format_statistics(fx_values))

    math_values = [r["Math F(x)"] for r in series.table]
    print(f"\n  Statistics for Math F(x) values:")
    print(series.format_statistics(math_values))


def _compute_single(series: ArcsinSeries) -> None:
    """Compute series for a single user-supplied x value."""
    x = _input_float("  Enter x in [-1, 1]: ")
    fx, n = series.compute_sum(x)
    exact = series.math_value(x)
    print(f"\n  x         = {x}")
    print(f"  Series F(x)   = {fx:.12f}  (terms used: {n})")
    print(f"  math.asin(x)  = {exact:.12f}")
    print(f"  |Error|       = {abs(fx - exact):.2e}")

    # demo __contains__
    if x in series:
        print(f"  (x={x} is already in the table)")


def _build_and_save_plot(series: ArcsinSeries) -> None:
    """Generate table if needed, then build and save the plot."""
    if not series.table:
        print("  Generating default table (21 points)...")
        series.generate_table(list(np.linspace(-0.95, 0.95, 21)))

    plotter = SeriesPlotter(series, PLOT_PATH)
    print("  Building plot...")
    plotter.plot()
    plotter.save()
    plotter.close()
    print(f"  ✓ Plot saved to: {PLOT_PATH}")


def _show_series_info(series: ArcsinSeries) -> None:
    """Show series metadata."""
    print(f"\n  {series}")
    print(f"  Series family  : {ArcsinSeries.get_family()}")
    print(f"  Instances made : {ArcsinSeries.instance_count()}")
    print(f"  repr()         : {repr(series)}")


# ── Main entry point ──────────────────────────────────────────────────────────

def run() -> None:
    """Entry point for Task 3 interactive session."""
    print("\n" + "═" * 58)
    print("   LAB 4 — TASK 3 — arcsin(x) Series  (Variant 8)")
    print("   Formula: arcsin(x) = x + x³/6 + 3x⁵/40 + …  |x|≤1")
    print("═" * 58)

    series = ArcsinSeries(max_terms=300, eps=1e-12)

    MENU = """
  ┌──────────────────────────────────────────────────────┐
  │  1  Series info                                       │
  │  2  Generate comparison table                         │
  │  3  Compute single x value                            │
  │  4  Show statistics (mean/median/mode/var/std)        │
  │  5  Build & save plot (PNG)                           │
  │  0  Return to main menu                               │
  └──────────────────────────────────────────────────────┘"""

    while True:
        print(MENU)
        choice = _input_choice("  Choice : ", {"0","1","2","3","4","5"})

        if   choice == "1": _show_series_info(series)
        elif choice == "2": _generate_table(series)
        elif choice == "3": _compute_single(series)
        elif choice == "4": _show_statistics(series)
        elif choice == "5": _build_and_save_plot(series)
        elif choice == "0": break