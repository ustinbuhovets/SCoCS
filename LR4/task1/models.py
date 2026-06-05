"""
Lab 4 - Task 1: Product price comparison (Variant 8)
Description: Data models for product price tracking system
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

from abc import ABC, abstractmethod
from typing import Optional


# ─────────────────────────────────────────────
# MIXINS
# ─────────────────────────────────────────────

class ValidationMixin:
    """Mixin providing data validation helpers."""

    @staticmethod
    def validate_price(price) -> bool:
        """Return True if price is a positive number."""
        try:
            return float(price) > 0
        except (TypeError, ValueError):
            return False

    @staticmethod
    def validate_name(name) -> bool:
        """Return True if name is a non-empty string."""
        return isinstance(name, str) and len(name.strip()) > 0


class DisplayMixin:
    """Mixin that adds a display() convenience method."""

    def display(self) -> None:
        """Print string representation to stdout."""
        print(str(self))


# ─────────────────────────────────────────────
# ABSTRACT BASE CLASS
# ─────────────────────────────────────────────

class BaseItem(ABC):
    """Abstract base class for any catalog item.

    Demonstrates:
        - static (class) attribute  : _item_count, catalog_name
        - dynamic (instance) attribute: _name, _id
        - abstract method           : get_info()
        - magic methods             : __repr__, __eq__, __hash__
        - property + setter         : name
    """

    # Static (class) attributes
    _item_count: int = 0
    catalog_name: str = "General Catalog"

    def __init__(self, name: str) -> None:
        """Initialise base item and increment global counter.

        Args:
            name: Human-readable name of the item.
        """
        self._name: str = name
        BaseItem._item_count += 1
        self._id: int = BaseItem._item_count  # dynamic instance attribute

    # --- class method (static-like behaviour) ---
    @classmethod
    def get_item_count(cls) -> int:
        """Return total number of BaseItem instances ever created."""
        return cls._item_count

    # --- property + setter ---
    @property
    def name(self) -> str:
        """Product name (read/write property)."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not ValidationMixin.validate_name(value):
            raise ValueError(f"Name must be a non-empty string, got: {value!r}")
        self._name = value.strip()

    @property
    def item_id(self) -> int:
        """Auto-assigned numeric ID (read-only)."""
        return self._id

    # --- abstract method (polymorphism contract) ---
    @abstractmethod
    def get_info(self) -> str:
        """Return a formatted multiline info string."""

    # --- magic methods ---
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self._id}, name={self._name!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, BaseItem):
            return NotImplemented
        return self._name.lower() == other._name.lower()

    def __hash__(self) -> int:
        return hash(self._name.lower())


# ─────────────────────────────────────────────
# PRODUCT CLASS
# ─────────────────────────────────────────────

class Product(BaseItem, ValidationMixin, DisplayMixin):
    """Concrete product with old and new prices.

    Demonstrates:
        - Inherits BaseItem + two mixins
        - super() in __init__
        - Properties with setters for old_price / new_price
        - Computed properties: price_change, price_change_percent, has_price_increase
        - Magic comparison operators: __lt__, __gt__, __str__
        - Static class attribute: catalog_name
        - Class method: from_dict()
    """

    catalog_name: str = "Product Price Catalog"  # override static attr

    def __init__(self, name: str, old_price: float, new_price: float) -> None:
        """Initialise product.

        Args:
            name      : Product name.
            old_price : Price before change.
            new_price : Price after change.

        Raises:
            ValueError: If any argument fails validation.
        """
        if not self.validate_name(name):
            raise ValueError(f"Invalid product name: {name!r}")
        if not self.validate_price(old_price):
            raise ValueError(f"Old price must be positive, got: {old_price}")
        if not self.validate_price(new_price):
            raise ValueError(f"New price must be positive, got: {new_price}")

        super().__init__(name)                  # calls BaseItem.__init__
        self._old_price: float = float(old_price)
        self._new_price: float = float(new_price)

    # --- properties ---

    @property
    def old_price(self) -> float:
        """Previous price."""
        return self._old_price

    @old_price.setter
    def old_price(self, value: float) -> None:
        if not self.validate_price(value):
            raise ValueError(f"Invalid price: {value}")
        self._old_price = float(value)

    @property
    def new_price(self) -> float:
        """Current price."""
        return self._new_price

    @new_price.setter
    def new_price(self, value: float) -> None:
        if not self.validate_price(value):
            raise ValueError(f"Invalid price: {value}")
        self._new_price = float(value)

    @property
    def price_change(self) -> float:
        """Absolute price difference (new - old)."""
        return round(self._new_price - self._old_price, 2)

    @property
    def price_change_percent(self) -> float:
        """Relative price change in percent."""
        return round((self._new_price - self._old_price) / self._old_price * 100, 2)

    @property
    def has_price_increase(self) -> bool:
        """True if the price went up."""
        return self._new_price > self._old_price

    # --- serialisation helpers ---

    def to_dict(self) -> dict:
        """Serialise product to plain dictionary."""
        return {
            "name":             self._name,
            "old_price":        self._old_price,
            "new_price":        self._new_price,
            "discount_percent": 0.0,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Product":
        """Deserialise product from dictionary.

        Args:
            data: Dictionary with keys name, old_price, new_price.

        Returns:
            New Product instance.
        """
        return cls(data["name"], float(data["old_price"]), float(data["new_price"]))

    # --- public methods ---

    def get_info(self) -> str:
        """Return detailed multiline product info string (polymorphic)."""
        arrow = "↑ INCREASED" if self.has_price_increase else (
            "↓ decreased" if self.price_change < 0 else "→ no change")
        return (
            f"  Name      : {self._name}\n"
            f"  Old price : {self._old_price:.2f}\n"
            f"  New price : {self._new_price:.2f}\n"
            f"  Change    : {self.price_change:+.2f}  ({self.price_change_percent:+.2f}%)  {arrow}"
        )

    # --- magic methods ---

    def __str__(self) -> str:
        sign = "+" if self.price_change >= 0 else ""
        return (
            f"[{self._id:>3}] {self._name:<30} "
            f"{self._old_price:>8.2f} -> {self._new_price:>8.2f}  "
            f"({sign}{self.price_change_percent:.1f}%)"
        )

    def __lt__(self, other: "Product") -> bool:
        return self._new_price < other._new_price

    def __le__(self, other: "Product") -> bool:
        return self._new_price <= other._new_price

    def __gt__(self, other: "Product") -> bool:
        return self._new_price > other._new_price

    def __ge__(self, other: "Product") -> bool:
        return self._new_price >= other._new_price


# ─────────────────────────────────────────────
# CHILD CLASS — demonstrates inheritance + super()
# ─────────────────────────────────────────────

class DiscountedProduct(Product):
    """Product that carries an additional manual discount.

    Inherits all Product behaviour and adds a discount_percent field.
    Demonstrates:
        - super().__init__()
        - method overriding (polymorphism)
        - extra property
    """

    def __init__(
        self,
        name: str,
        old_price: float,
        new_price: float,
        discount_percent: float = 0.0,
    ) -> None:
        """Initialise discounted product.

        Args:
            name            : Product name.
            old_price       : Price before change.
            new_price       : Price after change.
            discount_percent: Extra promotional discount (0-100).
        """
        super().__init__(name, old_price, new_price)
        if not (0.0 <= discount_percent < 100.0):
            raise ValueError("discount_percent must be in [0, 100)")
        self._discount_percent: float = discount_percent

    @property
    def discount_percent(self) -> float:
        """Extra promotional discount applied on top of new_price."""
        return self._discount_percent

    @discount_percent.setter
    def discount_percent(self, value: float) -> None:
        if not (0.0 <= value < 100.0):
            raise ValueError("discount_percent must be in [0, 100)")
        self._discount_percent = float(value)

    @property
    def final_price(self) -> float:
        """Price after applying the promotional discount."""
        return round(self._new_price * (1 - self._discount_percent / 100), 2)

    def get_info(self) -> str:
        """Extend parent info with discount line (polymorphism)."""
        base = super().get_info()
        if self._discount_percent > 0:
            return (
                base
                + f"\n  Discount  : {self._discount_percent:.1f}%"
                + f"  Final price: {self.final_price:.2f}"
            )
        return base

    def to_dict(self) -> dict:
        d = super().to_dict()
        d["discount_percent"] = self._discount_percent
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "DiscountedProduct":
        return cls(
            data["name"],
            float(data["old_price"]),
            float(data["new_price"]),
            float(data.get("discount_percent", 0.0)),
        )

    def __str__(self) -> str:
        base = super().__str__()
        if self._discount_percent:
            return f"{base}  [extra -{self._discount_percent:.0f}% → {self.final_price:.2f}]"
        return base