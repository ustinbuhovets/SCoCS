"""
Lab 4 - Task 4: Pentagon drawing with matplotlib (Variant 8)
Description: Draw, color and label a regular pentagon, save to file
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import math
import os
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon

from .shapes import Pentagon


class PentagonDrawer:
    """Draws a regular pentagon using matplotlib.

    Demonstrates:
        - Static class attributes (FIGURE_SIZE, DPI)
        - Dynamic instance attributes (_pentagon, _fig, _ax)
        - @property with setter (output_path)
        - Context manager magic methods (__enter__, __exit__)
        - __str__, __repr__
    """

    # ── static class attributes ───────────────────────────────────────────────
    FIGURE_SIZE = (8, 8)
    DPI         = 120

    def __init__(self, pentagon: Pentagon, output_path: str) -> None:
        """Initialise drawer.

        Args:
            pentagon   : Pentagon instance to draw.
            output_path: Path for the saved PNG file.
        """
        self._pentagon:    Pentagon               = pentagon
        self._output_path: str                    = output_path
        self._fig:         Optional[plt.Figure]   = None
        self._ax:          Optional[plt.Axes]     = None

    # ── property ──────────────────────────────────────────────────────────────

    @property
    def output_path(self) -> str:
        """Destination file path (read/write)."""
        return self._output_path

    @output_path.setter
    def output_path(self, value: str) -> None:
        if not value.strip():
            raise ValueError("output_path cannot be empty.")
        self._output_path = value

    # ── context manager ───────────────────────────────────────────────────────

    def __enter__(self) -> "PentagonDrawer":
        return self

    def __exit__(self, *args) -> None:
        self.close()

    # ── main drawing method ───────────────────────────────────────────────────

    def draw(self, label: str = "") -> None:
        """Build the complete figure.

        Steps:
            1. Compute vertices and create filled polygon patch.
            2. Draw side-length annotations on each edge.
            3. Place user text label in the centre.
            4. Add info box (area, perimeter, radii).
            5. Style axes, grid, title.

        Args:
            label: Optional text to display in the centre of the figure.
        """
        self._fig, self._ax = plt.subplots(
            figsize=self.FIGURE_SIZE, dpi=self.DPI
        )

        verts = self._pentagon.get_vertices()
        n     = len(verts)
        color = self._pentagon.color
        side  = self._pentagon.side
        R     = self._pentagon.R
        r     = self._pentagon.r

        # ── 1. filled polygon ─────────────────────────────────────────────────
        patch = MplPolygon(
            verts, closed=True,
            facecolor=color, edgecolor="black",
            linewidth=2.5, alpha=0.72, zorder=2,
        )
        self._ax.add_patch(patch)

        # ── 2. vertex dots ────────────────────────────────────────────────────
        xs = [v[0] for v in verts]
        ys = [v[1] for v in verts]
        self._ax.scatter(xs, ys, color="black", s=50, zorder=4, clip_on=False)

        # ── 3. side labels (midpoint of each edge) ────────────────────────────
        for i in range(n):
            x1, y1 = verts[i]
            x2, y2 = verts[(i + 1) % n]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2

            # perpendicular outward offset
            dx, dy   = x2 - x1, y2 - y1
            length   = math.hypot(dx, dy)
            nx, ny   = -dy / length, dx / length
            offset   = R * 0.10
            # check if offset points outward (away from centre)
            if nx * mx + ny * my < 0:
                nx, ny = -nx, -ny

            self._ax.text(
                mx + nx * offset, my + ny * offset,
                f"a = {side:.2f}",
                ha="center", va="center",
                fontsize=8.5, color="#333333",
                bbox=dict(boxstyle="round,pad=0.15",
                          facecolor="white", edgecolor="none", alpha=0.7),
                zorder=5,
            )

        # ── 4. apothem line (centre → midpoint of bottom edge) ────────────────
        mid_x = (verts[2][0] + verts[3][0]) / 2
        mid_y = (verts[2][1] + verts[3][1]) / 2
        self._ax.annotate(
            "", xy=(mid_x, mid_y), xytext=(0, 0),
            arrowprops=dict(arrowstyle="-", color="#555", lw=1.2,
                            linestyle="dashed"),
            zorder=3,
        )
        self._ax.text(
            mid_x / 2, mid_y / 2,
            f"r = {r:.2f}",
            ha="center", va="bottom",
            fontsize=8, color="#555555", zorder=5,
        )

        # ── 5. circumradius line (centre → top vertex) ────────────────────────
        self._ax.annotate(
            "", xy=(verts[0][0], verts[0][1]), xytext=(0, 0),
            arrowprops=dict(arrowstyle="-", color="#777", lw=1.2,
                            linestyle="dotted"),
            zorder=3,
        )
        self._ax.text(
            verts[0][0] / 2, verts[0][1] / 2,
            f"R = {R:.2f}",
            ha="right", va="bottom",
            fontsize=8, color="#555555", zorder=5,
        )

        # ── 6. centre label (user text) ───────────────────────────────────────
        if label:
            # choose readable font colour
            dark_colors = {"blue", "red", "green", "navy", "purple",
                           "black", "teal", "indigo", "brown", "crimson"}
            font_color = "white" if color in dark_colors else "black"
            self._ax.text(
                0, 0, label,
                ha="center", va="center",
                fontsize=15, fontweight="bold",
                color=font_color, zorder=6,
            )

        # ── 7. info box (top-left) ────────────────────────────────────────────
        info = (
            f"Figure    : {self._pentagon.figure_name()}\n"
            f"Side  a   = {side:.4f}\n"
            f"Area      = {self._pentagon.area():.6f}\n"
            f"Perimeter = {self._pentagon.perimeter():.4f}\n"
            f"R (circum)= {R:.4f}\n"
            f"r (insc.) = {r:.4f}"
        )
        self._ax.text(
            0.02, 0.98, info,
            transform=self._ax.transAxes,
            fontsize=9, verticalalignment="top", family="monospace",
            bbox=dict(boxstyle="round,pad=0.45",
                      facecolor="lightyellow", edgecolor="#ccaa00", alpha=0.88),
            zorder=7,
        )

        # ── 8. axes / grid / title ────────────────────────────────────────────
        pad = R * 0.30
        self._ax.set_xlim(-R - pad, R + pad)
        self._ax.set_ylim(-R - pad, R + pad)
        self._ax.set_aspect("equal")
        self._ax.axhline(0, color="gray", linewidth=0.6, zorder=1)
        self._ax.axvline(0, color="gray", linewidth=0.6, zorder=1)
        self._ax.grid(True, linestyle=":", alpha=0.40, zorder=0)
        self._ax.set_xlabel("x", fontsize=11)
        self._ax.set_ylabel("y", fontsize=11)
        self._ax.set_title(
            f"Regular Pentagon  |  a = {side:.3f}  |  color: {color}",
            fontsize=13, fontweight="bold", pad=12,
        )

        plt.tight_layout()

    # ── save / close ──────────────────────────────────────────────────────────

    def save(self) -> None:
        """Save the figure to output_path.

        Raises:
            RuntimeError: If draw() has not been called yet.
        """
        if self._fig is None:
            raise RuntimeError("Call draw() before save().")
        os.makedirs(os.path.dirname(os.path.abspath(self._output_path)),
                    exist_ok=True)
        self._fig.savefig(self._output_path, dpi=self.DPI, bbox_inches="tight")
        print(f"[DRAW] Saved → '{self._output_path}'")

    def close(self) -> None:
        """Close the matplotlib figure and free memory."""
        if self._fig:
            plt.close(self._fig)
            self._fig = None
            self._ax  = None

    # ── magic ─────────────────────────────────────────────────────────────────

    def __str__(self) -> str:
        return (
            f"PentagonDrawer | {self._pentagon} | → '{self._output_path}'"
        )

    def __repr__(self) -> str:
        return (
            f"PentagonDrawer(pentagon={self._pentagon!r}, "
            f"output_path={self._output_path!r})"
        )