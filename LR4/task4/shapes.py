"""
Lab 4 - Task 4: Geometric shapes — Regular Pentagon (Variant 8)
Description: Abstract shape hierarchy with color, area, perimeter
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import math
from abc import ABC, abstractmethod
from typing import List, Tuple


# ─────────────────────────────────────────────
# CLASS: FigureColor
# ─────────────────────────────────────────────

class FigureColor:
    """Stores and validates the display color of a geometric figure.

    Demonstrates:
        - @property with getter/setter
        - __str__, __repr__, __eq__ magic methods
    """

    # Static class attribute — a palette of named colors
    NAMED_COLORS = {
        "red", "blue", "green", "yellow", "orange", "purple",
        "pink", "cyan", "magenta", "white", "black", "gray",
        "brown", "lime", "navy", "teal", "coral", "gold",
        "violet", "indigo", "turquoise", "crimson", "salmon",
    }

    def __init__(self, color: str = "blue") -> None:
        """Initialise with a color name.

        Args:
            color: Color name string (case-insensitive).
        """
        self._color: str = color.strip().lower()

    # --- property with getter and setter ---

    @property
    def color(self) -> str:
        """Current color name (read/write)."""
        return self._color

    @color.setter
    def color(self, value: str) -> None:
        """Set color; accepts any non-empty string (matplotlib will validate)."""
        v = value.strip().lower()
        if not v:
            raise ValueError("Color name cannot be empty.")
        self._color = v

    @property
    def is_named(self) -> bool:
        """True if color is in the predefined palette."""
        return self._color in self.NAMED_COLORS

    # --- magic methods ---

    def __str__(self) -> str:
        return self._color

    def __repr__(self) -> str:
        return f"FigureColor(color={self._color!r})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, FigureColor):
            return self._color == other._color
        if isinstance(other, str):
            return self._color == other.lower()
        return NotImplemented


# ─────────────────────────────────────────────
# ABSTRACT BASE: GeometricFigure
# ─────────────────────────────────────────────

class GeometricFigure(ABC):
    """Abstract base class for all geometric figures.

    Demonstrates:
        - ABC with @abstractmethod
        - Static class counter (_figure_count)
        - Dynamic instance id (_id)
        - color property delegating to FigureColor
        - Abstract class method (figure_name)
    """

    # Static (class) attributes
    _figure_count: int = 0

    def __init__(self, color_obj: FigureColor) -> None:
        """Base constructor — records color and bumps global counter.

        Args:
            color_obj: FigureColor instance describing this figure's color.
        """
        GeometricFigure._figure_count += 1
        self._id: int             = GeometricFigure._figure_count
        self._color_obj: FigureColor = color_obj

    # --- class method on static attribute ---

    @classmethod
    def total_figures(cls) -> int:
        """Return how many GeometricFigure instances have been created."""
        return cls._figure_count

    # --- color property (delegates to FigureColor) ---

    @property
    def color(self) -> str:
        """Figure display color (read/write)."""
        return self._color_obj.color

    @color.setter
    def color(self, value: str) -> None:
        self._color_obj.color = value

    @property
    def color_obj(self) -> FigureColor:
        """Underlying FigureColor object (read-only)."""
        return self._color_obj

    # --- abstract interface ---

    @classmethod
    @abstractmethod
    def figure_name(cls) -> str:
        """Return the human-readable name of this figure type."""

    @abstractmethod
    def area(self) -> float:
        """Calculate and return the area of the figure."""

    @abstractmethod
    def perimeter(self) -> float:
        """Calculate and return the perimeter of the figure."""

    @abstractmethod
    def get_info(self) -> str:
        """Return a formatted multiline string with all figure parameters."""

    @abstractmethod
    def get_vertices(self) -> List[Tuple[float, float]]:
        """Return list of (x, y) vertex coordinates for drawing."""

    # --- shared magic methods ---

    def __str__(self) -> str:
        return (
            "{name} | color={color} | "
            "area={area:.4f} | perimeter={perim:.4f}"
        ).format(
            name    = self.figure_name(),
            color   = self.color,
            area    = self.area(),
            perim   = self.perimeter(),
        )

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self._id}, color={self.color!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GeometricFigure):
            return NotImplemented
        return abs(self.area() - other.area()) < 1e-9

    def __lt__(self, other: "GeometricFigure") -> bool:
        return self.area() < other.area()

    def __le__(self, other: "GeometricFigure") -> bool:
        return self.area() <= other.area()

    def __gt__(self, other: "GeometricFigure") -> bool:
        return self.area() > other.area()


# ─────────────────────────────────────────────
# MIXIN: regular polygon geometry helpers
# ─────────────────────────────────────────────

class RegularPolygonMixin:
    """Mixin providing geometric formulas for regular n-gons.

    Demonstrates mixin: no __init__, no state, pure helper methods.
    """

    @staticmethod
    def circumradius(side: float, n: int) -> float:
        """Circumscribed circle radius.  R = a / (2·sin(π/n))

        Args:
            side: Side length.
            n   : Number of sides.

        Returns:
            Float radius R.
        """
        return side / (2 * math.sin(math.pi / n))

    @staticmethod
    def inradius(side: float, n: int) -> float:
        """Inscribed circle radius (apothem).  r = a / (2·tan(π/n))

        Args:
            side: Side length.
            n   : Number of sides.

        Returns:
            Float radius r.
        """
        return side / (2 * math.tan(math.pi / n))

    @staticmethod
    def regular_polygon_area(side: float, n: int) -> float:
        """Area of a regular n-gon.  S = (n·a²) / (4·tan(π/n))

        Args:
            side: Side length.
            n   : Number of sides.

        Returns:
            Float area.
        """
        return (n * side ** 2) / (4 * math.tan(math.pi / n))

    @staticmethod
    def vertices_centered(side: float, n: int) -> List[Tuple[float, float]]:
        """Compute (x, y) vertices of a regular n-gon centred at origin.

        First vertex points straight up (π/2 offset).

        Args:
            side: Side length.
            n   : Number of sides.

        Returns:
            List of (x, y) tuples.
        """
        R = side / (2 * math.sin(math.pi / n))
        return [
            (
                R * math.cos(math.pi / 2 + 2 * math.pi * k / n),
                R * math.sin(math.pi / 2 + 2 * math.pi * k / n),
            )
            for k in range(n)
        ]


# ─────────────────────────────────────────────
# CONCRETE CLASS: Pentagon  (Variant 8)
# ─────────────────────────────────────────────

class Pentagon(GeometricFigure, RegularPolygonMixin):
    """Regular pentagon with side length a.

    Area formula: S = (a² / 4) · √(25 + 10√5)  ≈ 1.7205 · a²

    Demonstrates:
        - Multiple inheritance: GeometricFigure + RegularPolygonMixin
        - super().__init__() chaining
        - Static _FIGURE_NAME, _N_SIDES class attributes
        - @property with setter (side)
        - Polymorphic area(), perimeter(), get_info(), get_vertices()
        - get_info() uses str.format() as required
        - __str__, __repr__, __eq__, __lt__ magic methods
        - Class method figure_name() returning static attribute
    """

    # Static class attributes
    _FIGURE_NAME: str = "Regular Pentagon"
    _N_SIDES:     int = 5

    def __init__(self, side: float, color: str = "blue") -> None:
        """Initialise regular pentagon.

        Args:
            side : Side length a (must be > 0).
            color: Display color name.

        Raises:
            ValueError: If side <= 0.
        """
        if side <= 0:
            raise ValueError(f"Side length must be positive, got {side!r}")
        color_obj = FigureColor(color)   # create FigureColor in constructor
        super().__init__(color_obj)       # super() → GeometricFigure.__init__
        self._side: float = float(side)

    # --- class method returning static attribute ---

    @classmethod
    def figure_name(cls) -> str:
        """Return the figure type name (class method on static attr)."""
        return cls._FIGURE_NAME

    # --- property with getter + setter ---

    @property
    def side(self) -> float:
        """Side length a (read/write)."""
        return self._side

    @side.setter
    def side(self, value: float) -> None:
        if value <= 0:
            raise ValueError(f"Side must be positive, got {value!r}")
        self._side = float(value)

    # --- computed read-only properties ---

    @property
    def R(self) -> float:
        """Circumscribed circle radius."""
        return self.circumradius(self._side, self._N_SIDES)

    @property
    def r(self) -> float:
        """Inscribed circle radius (apothem)."""
        return self.inradius(self._side, self._N_SIDES)

    # --- abstract method implementations ---

    def area(self) -> float:
        """Area of regular pentagon.

        S = (a² / 4) · √(25 + 10·√5)
        """
        return (self._side ** 2 / 4) * math.sqrt(25 + 10 * math.sqrt(5))

    def perimeter(self) -> float:
        """Perimeter = 5 · a."""
        return self._N_SIDES * self._side

    def get_vertices(self) -> List[Tuple[float, float]]:
        """Return 5 vertices of the pentagon centred at origin."""
        return self.vertices_centered(self._side, self._N_SIDES)

    def get_info(self) -> str:
        """Formatted parameter string using str.format() (as required).

        Returns:
            Multi-line string with name, side, perimeter, area, color, radii.
        """
        return (
            "┌─────────────────────────────────────┐\n"
            "│  Figure      : {name:<23}│\n"
            "│  Side  a     : {side:<23.4f}│\n"
            "│  Perimeter   : {perim:<23.4f}│\n"
            "│  Area        : {area:<23.6f}│\n"
            "│  Color       : {color:<23}│\n"
            "│  Circumradius: {R:<23.4f}│\n"
            "│  Apothem (r) : {r:<23.4f}│\n"
            "└─────────────────────────────────────┘"
        ).format(
            name  = self.figure_name(),
            side  = self._side,
            perim = self.perimeter(),
            area  = self.area(),
            color = self.color,
            R     = self.R,
            r     = self.r,
        )

    # --- magic methods ---

    def __str__(self) -> str:
        return (
            "{name} | a={side:.3f} | S={area:.4f} | P={perim:.3f} | color={color}"
        ).format(
            name  = self.figure_name(),
            side  = self._side,
            area  = self.area(),
            perim = self.perimeter(),
            color = self.color,
        )

    def __repr__(self) -> str:
        return f"Pentagon(side={self._side!r}, color={self.color!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Pentagon):
            return NotImplemented
        return abs(self._side - other._side) < 1e-9

    def __hash__(self) -> int:
        return hash(round(self._side, 9))

    def __lt__(self, other: "Pentagon") -> bool:
        return self._side < other._side