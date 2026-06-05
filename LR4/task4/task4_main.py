"""
Lab 4 - Task 4: Interactive menu — Regular Pentagon (Variant 8)
Description: Input, validate, draw and save a regular pentagon
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import os

from .shapes import Pentagon, FigureColor, GeometricFigure
from .drawing import PentagonDrawer

# ── Paths ─────────────────────────────────────────────────────────────────────
_OUT      = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
PLOT_PATH = os.path.join(_OUT, "task4_pentagon.png")
INFO_PATH = os.path.join(_OUT, "task4_pentagon_info.txt")


# ── Input / validation helpers ────────────────────────────────────────────────

def _input_choice(prompt: str, valid: set) -> str:
    """Loop until one of the valid choices is entered."""
    while True:
        c = input(prompt).strip().lower()
        if c in valid:
            return c
        print(f"  ✗ Enter one of: {', '.join(sorted(valid))}")


def _input_positive_float(prompt: str) -> float:
    """Loop until a positive float is entered."""
    while True:
        raw = input(prompt).strip().replace(",", ".")
        try:
            v = float(raw)
            if v > 0:
                return v
            print("  ✗ Value must be greater than zero.")
        except ValueError:
            print("  ✗ Please enter a valid number (e.g. 5 or 3.14).")


def _input_color() -> str:
    """Show palette and accept any non-empty color string."""
    palette = sorted(FigureColor.NAMED_COLORS)
    print("\n  Available named colors:")
    row = ""
    for i, c in enumerate(palette):
        row += f"  {c:<12}"
        if (i + 1) % 6 == 0:
            print(row); row = ""
    if row:
        print(row)
    print("  (You may also type any valid matplotlib color, e.g. '#FF5733')")
    while True:
        color = input("  Enter color: ").strip().lower()
        if color:
            return color
        print("  ✗ Color cannot be empty.")


def _input_label() -> str:
    """Accept optional centre label (Enter = skip)."""
    raw = input("  Centre label (press Enter to skip): ").strip()
    return raw


# ── Pentagon creation ─────────────────────────────────────────────────────────

def _create_pentagon() -> Pentagon:
    """Prompt user for side and color, return a validated Pentagon."""
    print("\n  ── Create Pentagon ──")
    side  = _input_positive_float("  Side length a : ")
    color = _input_color()
    try:
        p = Pentagon(side, color)
        print(f"\n  ✓ Created: {p}")
        return p
    except ValueError as exc:
        print(f"  ✗ Error: {exc}")
        return _create_pentagon()   # retry


# ── Actions ───────────────────────────────────────────────────────────────────

def _show_info(pentagon: Pentagon) -> None:
    """Print full formatted info block."""
    print()
    print(pentagon.get_info())
    print(f"\n  Total figures created: {GeometricFigure.total_figures()}")


def _draw_and_save(pentagon: Pentagon) -> None:
    """Draw the pentagon, display summary, save PNG."""
    label = _input_label()
    os.makedirs(_OUT, exist_ok=True)

    with PentagonDrawer(pentagon, PLOT_PATH) as drawer:
        print("  Drawing …")
        drawer.draw(label=label)
        drawer.save()

    abs_path = os.path.abspath(PLOT_PATH)
    print(f"\n  ✓ Figure saved!")
    print(f"  ► Full path: {abs_path}")


def _save_info_to_file(pentagon: Pentagon) -> None:
    """Write get_info() output to a text file."""
    os.makedirs(_OUT, exist_ok=True)
    content = (
        "Lab 4 — Task 4 — Regular Pentagon Info\n"
        + "=" * 42 + "\n"
        + pentagon.get_info() + "\n"
    )
    with open(INFO_PATH, "w", encoding="utf-8") as fh:
        fh.write(content)
    print(f"  ✓ Info saved to: {INFO_PATH}")


def _change_color(pentagon: Pentagon) -> None:
    """Change color of an existing pentagon."""
    new_color = _input_color()
    pentagon.color = new_color
    print(f"  ✓ Color changed to: {pentagon.color}")


def _demo_oop(pentagon: Pentagon) -> None:
    """Print a short OOP demo: magic methods, comparisons, FigureColor."""
    print("\n  ── OOP Demo ──")
    p2 = Pentagon(pentagon.side * 1.5, "red")
    p3 = Pentagon(pentagon.side, "green")

    print(f"  str(p1)  : {pentagon}")
    print(f"  repr(p1) : {repr(pentagon)}")
    print(f"  p1 == p3 (same side): {pentagon == p3}")
    print(f"  p1 <  p2 (smaller side): {pentagon < p2}")
    print(f"  p1 >  p2: {pentagon > p2}")
    print(f"\n  FigureColor repr : {repr(pentagon.color_obj)}")
    print(f"  Is named color   : {pentagon.color_obj.is_named}")
    print(f"  figure_name()    : {Pentagon.figure_name()}")
    print(f"  total_figures()  : {GeometricFigure.total_figures()}")
    print(f"  instance_count   : {Pentagon._figure_count}")


# ── Main entry point ──────────────────────────────────────────────────────────

def run() -> None:
    """Entry point for Task 4 interactive session."""
    print("\n" + "═" * 56)
    print("   LAB 4 — TASK 4 — Regular Pentagon  (Variant 8)")
    print("   Build a regular pentagon with side a")
    print("═" * 56)

    # Create initial pentagon
    pentagon = _create_pentagon()

    MENU = """
  ┌──────────────────────────────────────────────────────┐
  │  1  Show figure info (parameters, area, perimeter)    │
  │  2  Draw & save figure (PNG)                          │
  │  3  Save info to text file                            │
  │  4  Change color                                      │
  │  5  Create new pentagon                               │
  │  6  OOP demo (magic methods, comparisons)             │
  │  0  Return to main menu                               │
  └──────────────────────────────────────────────────────┘"""

    while True:
        print(MENU)
        choice = _input_choice("  Choice : ", {"0","1","2","3","4","5","6"})

        if   choice == "1": _show_info(pentagon)
        elif choice == "2": _draw_and_save(pentagon)
        elif choice == "3": _save_info_to_file(pentagon)
        elif choice == "4": _change_color(pentagon)
        elif choice == "5": pentagon = _create_pentagon()
        elif choice == "6": _demo_oop(pentagon)
        elif choice == "0": break