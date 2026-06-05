"""
Lab 4 - Task 3: Matplotlib visualisation (Variant 8)
Description: Plot arcsin series vs math.asin with axes, legend, annotation
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import math
import os
from typing import List, Tuple

import matplotlib
matplotlib.use("Agg")          # non-interactive backend (works without display)
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

from .series_calculator import ArcsinSeries


class SeriesPlotter:
    """Handles all matplotlib visualisation for the arcsin series.

    Demonstrates class with:
        - static / class attributes (figure size, dpi, colors)
        - instance attributes  (_series, _fig, _ax)
        - properties           (output_path)
        - magic methods        (__str__, __enter__, __exit__ — context manager)
    """

    # ── static class attributes ───────────────────────────────────────────────
    FIGURE_SIZE: Tuple[int, int] = (11, 7)
    DPI:         int             = 120
    COLOR_SERIES: str            = "#E05C2A"   # orange-red  → series line
    COLOR_MATH:   str            = "#2A7AE0"   # blue        → exact math line
    COLOR_TABLE:  str            = "#2EC47A"   # green       → table scatter

    def __init__(self, series: ArcsinSeries, output_path: str) -> None:
        """Initialise plotter.

        Args:
            series     : ArcsinSeries instance (must have a populated table).
            output_path: Path where the PNG will be saved.
        """
        self._series:      ArcsinSeries = series
        self._output_path: str          = output_path
        self._fig:  plt.Figure | None   = None
        self._ax:   plt.Axes   | None   = None

    # --- property ---

    @property
    def output_path(self) -> str:
        """Path of the saved image file."""
        return self._output_path

    @output_path.setter
    def output_path(self, value: str) -> None:
        if not value.endswith((".png", ".pdf", ".svg")):
            raise ValueError("output_path must end with .png, .pdf, or .svg")
        self._output_path = value

    # --- context manager (magic methods) ---

    def __enter__(self) -> "SeriesPlotter":
        return self

    def __exit__(self, *args) -> None:
        if self._fig:
            plt.close(self._fig)

    # --- public API ---

    def plot(self, n_points: int = 400) -> None:
        """Build the full figure with two curves + table scatter + annotation.

        Args:
            n_points: Number of smooth sample points for continuous curves.
        """
        self._fig, self._ax = plt.subplots(figsize=self.FIGURE_SIZE, dpi=self.DPI)

        # ── data ─────────────────────────────────────────────────────────────
        # Smooth x range (exclude endpoints to avoid convergence issues at ±1)
        x_smooth = np.linspace(-0.98, 0.98, n_points)

        # Series curve (smooth)
        y_series = np.array([self._series.compute_sum(float(x))[0]
                              for x in x_smooth])

        # Exact math curve (smooth)
        y_math = np.array([math.asin(float(x)) for x in x_smooth])

        # Table scatter points
        table = self._series.table
        x_tab = [r["x"]       for r in table]
        y_tab = [r["F(x)"]    for r in table]
        y_ref = [r["Math F(x)"] for r in table]

        # ── draw curves ───────────────────────────────────────────────────────
        self._ax.plot(
            x_smooth, y_series,
            color=self.COLOR_SERIES, linewidth=2.5, linestyle="--",
            label="Series F(x)  [Taylor expansion]",
            zorder=3,
        )
        self._ax.plot(
            x_smooth, y_math,
            color=self.COLOR_MATH, linewidth=2, linestyle="-",
            label="Math F(x)  [math.asin]",
            zorder=2,
        )

        # ── scatter table points ───────────────────────────────────────────
        if x_tab:
            self._ax.scatter(
                x_tab, y_tab,
                color=self.COLOR_TABLE, s=55, zorder=5,
                label="Table points  [series]", edgecolors="white", linewidths=0.6,
            )

        # ── axes decoration ───────────────────────────────────────────────────
        self._ax.axhline(0, color="black", linewidth=0.8, zorder=1)
        self._ax.axvline(0, color="black", linewidth=0.8, zorder=1)

        self._ax.set_xlabel("x", fontsize=13)
        self._ax.set_ylabel("arcsin(x)", fontsize=13)
        self._ax.set_title(
            "arcsin(x) — Taylor series vs math.asin  (Variant 8)",
            fontsize=14, fontweight="bold", pad=14,
        )

        self._ax.xaxis.set_major_locator(ticker.MultipleLocator(0.25))
        self._ax.yaxis.set_major_locator(ticker.MultipleLocator(0.5))
        self._ax.grid(True, linestyle=":", alpha=0.55)

        self._ax.legend(fontsize=11, loc="upper left", framealpha=0.9)

        # ── text box: formula ─────────────────────────────────────────────────
        formula = (
            r"$\arcsin x = \sum_{n=0}^{\infty}"
            r"\frac{(2n)!}{4^n (n!)^2 (2n+1)} x^{2n+1}$"
            "\n"
            r"$= x + \frac{x^3}{6} + \frac{3x^5}{40} + \ldots \quad |x| \leq 1$"
        )
        self._ax.text(
            0.02, 0.97, formula,
            transform=self._ax.transAxes,
            fontsize=10, verticalalignment="top",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="lightyellow",
                      edgecolor="#ccaa00", alpha=0.85),
        )

        # ── annotation: max error point ───────────────────────────────────────
        if x_tab and y_tab:
            errors = [abs(r["eps"]) for r in table]
            max_idx = errors.index(max(errors))
            xp, yp = x_tab[max_idx], y_tab[max_idx]
            self._ax.annotate(
                f"Max err\n|Δ|={errors[max_idx]:.2e}",
                xy=(xp, yp),
                xytext=(xp + 0.12, yp - 0.3),
                fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color="#555"),
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                          edgecolor="#aaa", alpha=0.85),
            )

        plt.tight_layout()

    def save(self) -> None:
        """Save the current figure to output_path.

        Raises:
            RuntimeError: If plot() has not been called first.
        """
        if self._fig is None:
            raise RuntimeError("Call plot() before save().")
        os.makedirs(os.path.dirname(self._output_path), exist_ok=True)
        self._fig.savefig(self._output_path, dpi=self.DPI, bbox_inches="tight")
        print(f"[PLOT] Saved → '{self._output_path}'")

    def close(self) -> None:
        """Close the figure and free memory."""
        if self._fig:
            plt.close(self._fig)
            self._fig = None
            self._ax  = None

    # --- magic ---

    def __str__(self) -> str:
        return (
            f"SeriesPlotter for '{self._series.series_name}'  "
            f"→ '{self._output_path}'"
        )

    def __repr__(self) -> str:
        return (
            f"SeriesPlotter(series={self._series!r}, "
            f"output_path={self._output_path!r})"
        )