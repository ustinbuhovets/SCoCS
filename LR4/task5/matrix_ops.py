"""
Lab 4 - Task 5: NumPy matrix operations (Variant 8)
Description: Generate random integer matrix, sort by last column (desc),
             compute mean two ways; demonstrate NumPy array features and stats.
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import numpy as np
from abc import ABC, abstractmethod
from typing import Tuple


# ─────────────────────────────────────────────
# ABSTRACT BASE
# ─────────────────────────────────────────────

class BaseMatrix(ABC):
    """Abstract base class for matrix wrappers.

    Demonstrates:
        - ABC with abstractmethod
        - Static class attribute (_instance_count)
        - Dynamic attributes (_data, _n, _m)
        - @property with getter/setter (data)
        - Magic methods: __str__, __repr__, __len__, __getitem__
    """

    _instance_count: int = 0

    def __init__(self, n: int, m: int) -> None:
        """Initialise with dimensions.

        Args:
            n: Number of rows.
            m: Number of columns.
        """
        if n <= 0 or m <= 0:
            raise ValueError(f"Dimensions must be positive, got ({n}, {m})")
        BaseMatrix._instance_count += 1
        self._n: int         = n
        self._m: int         = m
        self._data: np.ndarray = np.empty((n, m), dtype=int)

    @classmethod
    def total_instances(cls) -> int:
        """Return total matrices ever created."""
        return cls._instance_count

    # --- property ---

    @property
    def data(self) -> np.ndarray:
        """Underlying NumPy ndarray (read/write)."""
        return self._data

    @data.setter
    def data(self, value: np.ndarray) -> None:
        if not isinstance(value, np.ndarray):
            raise TypeError("data must be a numpy ndarray")
        if value.shape != (self._n, self._m):
            raise ValueError(
                f"Shape mismatch: expected ({self._n},{self._m}), "
                f"got {value.shape}"
            )
        self._data = value

    @property
    def shape(self) -> Tuple[int, int]:
        """Matrix shape as (rows, cols)."""
        return self._n, self._m

    # --- abstract methods ---

    @abstractmethod
    def generate(self) -> None:
        """Fill the matrix with values."""

    @abstractmethod
    def describe(self) -> str:
        """Return a short human-readable description."""

    # --- magic methods ---

    def __str__(self) -> str:
        rows = []
        for row in self._data:
            rows.append("  " + "  ".join(f"{v:5d}" for v in row))
        return "\n".join(rows)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(n={self._n}, m={self._m})"

    def __len__(self) -> int:
        """Return total number of elements."""
        return self._n * self._m

    def __getitem__(self, key):
        """Delegate indexing to the underlying ndarray."""
        return self._data[key]


# ─────────────────────────────────────────────
# MIXIN — pretty printing
# ─────────────────────────────────────────────

class PrintMixin:
    """Mixin that adds bordered matrix printing."""

    def print_matrix(self, title: str = "") -> None:
        """Print the matrix with a titled border.

        Args:
            title: Optional header string.
        """
        if title:
            print(f"\n  ── {title} ──")
        print(self)      # calls __str__ of the owner class


# ─────────────────────────────────────────────
# CONCRETE CLASS — random integer matrix
# ─────────────────────────────────────────────

class RandomMatrix(BaseMatrix, PrintMixin):
    """Integer matrix filled with random values in [low, high].

    Demonstrates:
        - super().__init__()
        - np.random.randint (array creation)
        - Static class attribute (DEFAULT_RANGE)
        - Polymorphic generate() and describe()
    """

    DEFAULT_RANGE: Tuple[int, int] = (-20, 20)   # static class attribute

    def __init__(
        self,
        n: int,
        m: int,
        low: int  = DEFAULT_RANGE[0],
        high: int = DEFAULT_RANGE[1],
        seed: int = None,
    ) -> None:
        """Initialise and immediately generate the matrix.

        Args:
            n   : Rows.
            m   : Columns.
            low : Minimum random value (inclusive).
            high: Maximum random value (inclusive).
            seed: Optional random seed for reproducibility.
        """
        super().__init__(n, m)          # super()
        self._low:  int = low
        self._high: int = high
        self._seed: int = seed
        self.generate()

    def generate(self) -> None:
        """Fill matrix using np.random.randint (Демонстрация np.random)."""
        rng = np.random.default_rng(self._seed)
        self._data = rng.integers(self._low, self._high + 1, size=(self._n, self._m))

    def describe(self) -> str:
        """Short description of the matrix."""
        return (
            f"RandomMatrix {self._n}×{self._m}  "
            f"range=[{self._low}, {self._high}]  "
            f"seed={self._seed}"
        )

    def __repr__(self) -> str:
        return (
            f"RandomMatrix(n={self._n}, m={self._m}, "
            f"low={self._low}, high={self._high}, seed={self._seed})"
        )


# ─────────────────────────────────────────────
# ANALYZER — Variant 8 task + statistics
# ─────────────────────────────────────────────

class MatrixAnalyzer:
    """Performs all required analyses on a BaseMatrix.

    Variant 8 task:
        - Sort rows by DESCENDING values of the LAST COLUMN.
        - Compute mean of last-column elements two ways:
            1) np.mean()
            2) Manual formula: sum / count

    Also demonstrates all required NumPy statistical functions:
        mean, median, corrcoef, var, std

    Demonstrates:
        - Composition (holds a reference to BaseMatrix)
        - @property (sorted_matrix, last_col)
        - Static methods (mean_manual, mean_numpy)
        - Magic: __str__, __repr__
    """

    def __init__(self, matrix: BaseMatrix) -> None:
        """Initialise analyser with a matrix.

        Args:
            matrix: Any BaseMatrix instance.
        """
        self._matrix: BaseMatrix        = matrix
        self._sorted: np.ndarray | None = None

    # --- properties ---

    @property
    def last_col(self) -> np.ndarray:
        """Last column of the ORIGINAL matrix as 1-D array."""
        return self._matrix.data[:, -1]

    @property
    def sorted_matrix(self) -> np.ndarray:
        """Rows sorted by last column descending (cached)."""
        if self._sorted is None:
            self._sorted = self._sort_by_last_col_desc()
        return self._sorted

    # ── VARIANT 8: sort by last column descending ─────────────────────────────

    def _sort_by_last_col_desc(self) -> np.ndarray:
        """Sort matrix rows by last column in descending order.

        Uses np.argsort on the last column, then reverses.

        Returns:
            New ndarray with rows reordered.
        """
        last_col = self._matrix.data[:, -1]
        # argsort gives ascending indices; [::-1] reverses to descending
        order = np.argsort(last_col)[::-1]
        return self._matrix.data[order]

    # ── VARIANT 8: mean two ways ──────────────────────────────────────────────

    @staticmethod
    def mean_numpy(arr: np.ndarray) -> float:
        """Mean via np.mean() — standard NumPy function.

        Args:
            arr: 1-D array.

        Returns:
            Float mean, rounded to 2 decimal places.
        """
        return round(float(np.mean(arr)), 2)

    @staticmethod
    def mean_manual(arr: np.ndarray) -> float:
        """Mean via manual formula: sum(x_i) / n — programming the formula.

        Args:
            arr: 1-D array.

        Returns:
            Float mean, rounded to 2 decimal places.
        """
        total = 0.0
        count = 0
        for value in arr:          # explicit loop (no NumPy aggregation)
            total += float(value)
            count += 1
        return round(total / count, 2)

    # ── ALL REQUIRED STATS ────────────────────────────────────────────────────

    def full_stats(self, arr: np.ndarray, label: str = "") -> str:
        """Compute and format all five required statistical measures.

        Functions demonstrated: mean, median, corrcoef, var, std.

        Args:
            arr  : 1-D array to analyse.
            label: Optional label for the header line.

        Returns:
            Multi-line formatted string.
        """
        # corrcoef needs two arrays; compare arr with its reversed version
        corr_matrix = np.corrcoef(arr, arr[::-1])
        corr_val    = corr_matrix[0, 1]

        lines = []
        if label:
            lines.append(f"  Statistics for: {label}")
            lines.append("  " + "─" * 40)
        lines.append(f"  np.mean()    = {np.mean(arr):.4f}")
        lines.append(f"  np.median()  = {np.median(arr):.4f}")
        lines.append(f"  np.var()     = {np.var(arr):.4f}")
        lines.append(f"  np.std()     = {np.std(arr):.4f}")
        lines.append(f"  np.corrcoef(arr, arr[::-1])[0,1] = {corr_val:.4f}")
        return "\n".join(lines)

    # ── magic ─────────────────────────────────────────────────────────────────

    def __str__(self) -> str:
        return f"MatrixAnalyzer for {repr(self._matrix)}"

    def __repr__(self) -> str:
        return f"MatrixAnalyzer(matrix={repr(self._matrix)})"


# ─────────────────────────────────────────────
# NumPy DEMO — array creation & indexing
# ─────────────────────────────────────────────

def numpy_demo_creation(n: int, m: int) -> str:
    """Demonstrate NumPy array creation functions.

    Shows: np.array(), np.zeros(), np.ones(), np.arange(),
           np.linspace(), np.eye(), np.random.

    Args:
        n: Rows for shaped arrays.
        m: Cols for shaped arrays.

    Returns:
        Formatted multi-line string with all demos.
    """
    lines = ["\n  ══ a) Array Creation ══"]

    # 1. np.array() from list
    lst = [[i * m + j for j in range(m)] for i in range(n)]
    a = np.array(lst)
    lines.append(f"\n  np.array(list)  shape={a.shape}  dtype={a.dtype}")
    lines.append(str(a))

    # 2. np.zeros / np.ones
    z = np.zeros((2, 3), dtype=int)
    o = np.ones((2, 3),  dtype=int)
    lines.append(f"\n  np.zeros((2,3)): {z}")
    lines.append(f"  np.ones((2,3)) : {o}")

    # 3. np.arange / np.linspace
    ar = np.arange(0, 10, 2)
    ls = np.linspace(0, 1, 5)
    lines.append(f"\n  np.arange(0,10,2)    : {ar}")
    lines.append(f"  np.linspace(0,1,5)   : {np.round(ls, 3)}")

    # 4. np.eye
    eye = np.eye(3, dtype=int)
    lines.append(f"\n  np.eye(3):\n{eye}")

    return "\n".join(lines)


def numpy_demo_indexing(matrix: BaseMatrix) -> str:
    """Demonstrate NumPy indexing and slicing.

    Shows: scalar index, row/col slices, boolean mask, fancy indexing.

    Args:
        matrix: Any BaseMatrix instance.

    Returns:
        Formatted string with index examples.
    """
    A = matrix.data
    n, m = A.shape
    lines = ["\n  ══ b) Indexing & Slices ══"]

    lines.append(f"\n  A[0, 0]           = {A[0, 0]}           (scalar)")
    lines.append(f"  A[0, :]           = {A[0, :]}   (first row)")
    lines.append(f"  A[:, -1]          = {A[:, -1]}   (last column)")
    lines.append(f"  A[0:2, 0:2]       =\n{A[0:2, 0:2]}    (2×2 top-left slice)")

    mask = A > 0
    positives = A[mask]
    lines.append(f"\n  A[A > 0] (boolean mask) — {len(positives)} elements: {positives[:8]}…")

    # fancy indexing
    rows = np.array([0, n - 1])
    lines.append(f"\n  A[[0, {n-1}], :]  (fancy rows):\n{A[rows, :]}")

    return "\n".join(lines)


def numpy_demo_operations(matrix: BaseMatrix) -> str:
    """Demonstrate universal (element-wise) NumPy operations.

    Shows: arithmetic, abs, power, where, sum/min/max per axis.

    Args:
        matrix: Any BaseMatrix instance.

    Returns:
        Formatted string with operation examples.
    """
    A = matrix.data.astype(float)
    lines = ["\n  ══ c) Universal (element-wise) operations ══"]

    lines.append(f"\n  A * 2  (first row): {(A * 2)[0, :]}")
    lines.append(f"  A + 10 (first row): {(A + 10)[0, :]}")
    lines.append(f"  np.abs(A) first row: {np.abs(A)[0, :]}")
    lines.append(f"  np.power(A, 2) first row: {np.power(A, 2)[0, :]}")
    lines.append(f"\n  np.sum(A, axis=0)  (col sums): {np.sum(A, axis=0)}")
    lines.append(f"  np.sum(A, axis=1)  (row sums): {np.sum(A, axis=1)}")
    lines.append(f"  np.max(A)          = {np.max(A)}")
    lines.append(f"  np.min(A)          = {np.min(A)}")
    lines.append(f"  np.where(A>0, A, 0) first row: {np.where(A > 0, A, 0)[0, :]}")

    return "\n".join(lines)