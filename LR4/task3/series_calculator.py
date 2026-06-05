"""
Lab 4 - Task 3: arcsin(x) series expansion + statistical analysis (Variant 8)
Description: Classes for computing arcsin via Taylor series and sequence statistics
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07

Formula: arcsin(x) = sum_{n=0}^{inf} (2n)! / (4^n * (n!)^2 * (2n+1)) * x^(2n+1)
         = x + x^3/6 + 3*x^5/40 + ...    |x| <= 1
"""

import math
from abc import ABC, abstractmethod
from collections import Counter
from typing import List, Tuple, Dict


# ─────────────────────────────────────────────
# MIXIN — statistics
# ─────────────────────────────────────────────

class StatisticsMixin:
    """Mixin providing standard statistical operations on a list of floats.

    Demonstrates mixin pattern — no __init__, pure utility methods.
    """

    @staticmethod
    def mean(data: List[float]) -> float:
        """Arithmetic mean of the sequence.

        Args:
            data: Non-empty list of numbers.

        Returns:
            Mean value.
        """
        if not data:
            raise ValueError("Cannot compute mean of empty sequence")
        return sum(data) / len(data)

    @staticmethod
    def median(data: List[float]) -> float:
        """Median of the sequence.

        For even-length sequences returns the average of two middle elements.

        Args:
            data: Non-empty list of numbers.

        Returns:
            Median value.
        """
        if not data:
            raise ValueError("Cannot compute median of empty sequence")
        s = sorted(data)
        n = len(s)
        mid = n // 2
        return s[mid] if n % 2 == 1 else (s[mid - 1] + s[mid]) / 2

    @staticmethod
    def mode(data: List[float], precision: int = 6) -> List[float]:
        """Mode(s) of the sequence (value(s) that appear most often).

        Values are rounded to `precision` decimal places before counting
        to avoid floating-point artefacts.

        Args:
            data     : Non-empty list of numbers.
            precision: Rounding precision for comparison.

        Returns:
            List of mode value(s).
        """
        if not data:
            raise ValueError("Cannot compute mode of empty sequence")
        rounded = [round(v, precision) for v in data]
        counter = Counter(rounded)
        max_count = max(counter.values())
        return [k for k, cnt in counter.items() if cnt == max_count]

    @staticmethod
    def variance(data: List[float]) -> float:
        """Population variance of the sequence.

        Args:
            data: Non-empty list of numbers.

        Returns:
            Variance value.
        """
        if not data:
            raise ValueError("Cannot compute variance of empty sequence")
        m = sum(data) / len(data)
        return sum((x - m) ** 2 for x in data) / len(data)

    @staticmethod
    def std_deviation(data: List[float]) -> float:
        """Population standard deviation (square root of variance).

        Args:
            data: Non-empty list of numbers.

        Returns:
            Standard deviation value.
        """
        return math.sqrt(StatisticsMixin.variance(data))

    @classmethod
    def full_stats(cls, data: List[float]) -> Dict[str, object]:
        """Compute all five statistics at once.

        Args:
            data: Non-empty list of numbers.

        Returns:
            Dictionary with keys: mean, median, mode, variance, std_deviation.
        """
        return {
            "mean":          cls.mean(data),
            "median":        cls.median(data),
            "mode":          cls.mode(data),
            "variance":      cls.variance(data),
            "std_deviation": cls.std_deviation(data),
        }


# ─────────────────────────────────────────────
# ABSTRACT BASE — mathematical series
# ─────────────────────────────────────────────

class BaseSeries(ABC):
    """Abstract base class for infinite series representations.

    Enforces that every concrete series implements:
        - compute_term(n, x)    : nth term value
        - compute_sum(x, eps)   : partial sum until convergence
        - math_value(x)         : exact value via math module
    """

    # Static (class) attribute shared by all series
    series_family: str = "Mathematical Series"

    @abstractmethod
    def compute_term(self, n: int, x: float) -> float:
        """Return the nth term of the series at point x.

        Args:
            n: Term index (0-based).
            x: Evaluation point.

        Returns:
            Float term value.
        """

    @abstractmethod
    def compute_sum(self, x: float, eps: float) -> Tuple[float, int]:
        """Sum terms until |term_n| < eps or max_terms reached.

        Args:
            x  : Evaluation point.
            eps: Convergence threshold.

        Returns:
            Tuple (partial_sum, terms_used).
        """

    @abstractmethod
    def math_value(self, x: float) -> float:
        """Exact function value via Python's math module.

        Args:
            x: Evaluation point.

        Returns:
            Exact float value.
        """

    @classmethod
    def get_family(cls) -> str:
        """Return the series family name (class method on static attr)."""
        return cls.series_family


# ─────────────────────────────────────────────
# CONCRETE SERIES — arcsin (Variant 8)
# ─────────────────────────────────────────────

class ArcsinSeries(BaseSeries, StatisticsMixin):
    """Compute arcsin(x) via its Taylor/Maclaurin series expansion.

    Series: arcsin(x) = sum_{n=0}^{inf}  (2n)! / (4^n * (n!)^2 * (2n+1)) * x^(2n+1)

    Valid for |x| <= 1.

    Demonstrates:
        - Inherits abstract BaseSeries + StatisticsMixin
        - super().__init__()
        - Static class attribute (series_family, series_name, _instance_count)
        - Dynamic instance attributes (_max_terms, _eps, _table)
        - Properties with setters (max_terms, eps)
        - Magic methods: __str__, __repr__, __len__, __iter__
        - Class method: from_precision()
        - compute_term / compute_sum / math_value (polymorphism)
    """

    series_family: str = "Inverse Trigonometric Series"   # overrides parent
    series_name:   str = "arcsin(x) Maclaurin Series"     # static class attr
    _instance_count: int = 0                               # static counter

    def __init__(self, max_terms: int = 200, eps: float = 1e-12) -> None:
        """Initialise series calculator.

        Args:
            max_terms: Maximum number of terms to sum.
            eps      : Convergence threshold (|term_n| < eps → stop).
        """
        ArcsinSeries._instance_count += 1
        self._max_terms: int   = max_terms
        self._eps:       float = eps
        self._table:     list  = []          # generated table rows

    # --- alternative constructor (class method) ---
    @classmethod
    def from_precision(cls, decimal_places: int) -> "ArcsinSeries":
        """Create calculator targeting a given decimal precision.

        Args:
            decimal_places: Desired accuracy (e.g. 6 → eps=1e-6).

        Returns:
            New ArcsinSeries instance.
        """
        return cls(eps=10 ** (-decimal_places))

    @classmethod
    def instance_count(cls) -> int:
        """Return total instances ever created (static attr demo)."""
        return cls._instance_count

    # --- properties (getters + setters) ---

    @property
    def max_terms(self) -> int:
        """Maximum number of series terms."""
        return self._max_terms

    @max_terms.setter
    def max_terms(self, value: int) -> None:
        if not isinstance(value, int) or value <= 0:
            raise ValueError(f"max_terms must be a positive integer, got {value!r}")
        self._max_terms = value

    @property
    def eps(self) -> float:
        """Convergence threshold."""
        return self._eps

    @eps.setter
    def eps(self, value: float) -> None:
        if value <= 0:
            raise ValueError(f"eps must be positive, got {value!r}")
        self._eps = float(value)

    @property
    def table(self) -> list:
        """Generated data table (read-only)."""
        return self._table

    # --- series core (implements abstract methods) ---

    def compute_term(self, n: int, x: float) -> float:
        """Compute the nth term of the arcsin Maclaurin series.

        Term_n = (2n)! / (4^n * (n!)^2 * (2n+1))  *  x^(2n+1)

        Args:
            n: Term index (0-based).
            x: Evaluation point, |x| <= 1.

        Returns:
            Float term value.
        """
        fact_2n  = math.factorial(2 * n)
        fact_n_2 = math.factorial(n) ** 2
        denom    = (4 ** n) * fact_n_2 * (2 * n + 1)
        return (fact_2n / denom) * (x ** (2 * n + 1))

    def compute_sum(self, x: float, eps: float = None) -> Tuple[float, int]:
        """Sum series terms until convergence or max_terms.

        Args:
            x  : Evaluation point, |x| <= 1.
            eps: Convergence threshold (defaults to self._eps).

        Returns:
            Tuple (partial_sum: float, terms_used: int).

        Raises:
            ValueError: If |x| > 1.
        """
        if abs(x) > 1:
            raise ValueError(f"arcsin series requires |x| <= 1, got x={x}")
        if eps is None:
            eps = self._eps

        total = 0.0
        for n in range(self._max_terms):
            term = self.compute_term(n, x)
            total += term
            if abs(term) < eps:
                return round(total, 15), n + 1
        return round(total, 15), self._max_terms

    def math_value(self, x: float) -> float:
        """Exact arcsin(x) from the math module.

        Args:
            x: Evaluation point, |x| <= 1.

        Returns:
            math.asin(x).
        """
        return math.asin(x)

    # --- table generation ---

    def generate_table(
        self,
        x_values: List[float],
        eps: float = None,
    ) -> List[Dict]:
        """Build a comparison table for a list of x values.

        Each row: { x, n, F(x), Math_F(x), error }

        Args:
            x_values: Points to evaluate (skipped if |x| > 1).
            eps     : Convergence threshold.

        Returns:
            List of row dictionaries; also stored in self._table.
        """
        if eps is None:
            eps = self._eps
        rows = []
        for x in x_values:
            if abs(x) > 1.0:
                continue
            fx, n_used = self.compute_sum(x, eps)
            math_fx    = self.math_value(x)
            error      = abs(fx - math_fx)
            rows.append({
                "x":       round(x, 4),
                "n":       n_used,
                "F(x)":    fx,
                "Math F(x)": math_fx,
                "eps":     error,
            })
        self._table = rows
        return rows

    def get_fx_values(self, x_values: List[float]) -> List[float]:
        """Return only the series F(x) values for a list of x points.

        Args:
            x_values: Evaluation points (|x| <= 1 only).

        Returns:
            List of partial sum values.
        """
        return [self.compute_sum(x)[0] for x in x_values if abs(x) <= 1.0]

    def format_statistics(self, values: List[float]) -> str:
        """Format all five statistics for the given value list.

        Uses StatisticsMixin methods (inherited).

        Args:
            values: Sequence of floats to analyse.

        Returns:
            Multi-line formatted string.
        """
        stats = self.full_stats(values)
        mode_str = ", ".join(f"{v:.6f}" for v in stats["mode"])
        return (
            f"  Mean            : {stats['mean']:.8f}\n"
            f"  Median          : {stats['median']:.8f}\n"
            f"  Mode            : [{mode_str}]\n"
            f"  Variance        : {stats['variance']:.2e}\n"
            f"  Std deviation   : {stats['std_deviation']:.2e}"
        )

    # --- magic methods ---

    def __str__(self) -> str:
        return (
            f"{self.series_name}  |  "
            f"eps={self._eps:.0e}  max_terms={self._max_terms}"
        )

    def __repr__(self) -> str:
        return f"ArcsinSeries(max_terms={self._max_terms}, eps={self._eps!r})"

    def __len__(self) -> int:
        """Return number of rows in the generated table."""
        return len(self._table)

    def __iter__(self):
        """Iterate over table rows."""
        return iter(self._table)

    def __contains__(self, x: float) -> bool:
        """Check if a given x value is already in the table."""
        return any(abs(row["x"] - x) < 1e-9 for row in self._table)