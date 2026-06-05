"""
Lab 4 - Task 1: Business-logic operations
Description: Search, sort and analysis functions for Product lists
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

from typing import List, Optional

from .models import Product


# ─────────────────────────────────────────────
# FILTER / SEARCH
# ─────────────────────────────────────────────

def find_products_with_price_increase(products: List[Product]) -> List[Product]:
    """Return all products whose price has gone up.

    Args:
        products: Full product list.

    Returns:
        Filtered list with only price-increased products.
    """
    return [p for p in products if p.has_price_increase]


def search_by_name_exact(products: List[Product], name: str) -> Optional[Product]:
    """Find a product by exact name (case-insensitive).

    Args:
        products: Full product list.
        name    : Name to look up.

    Returns:
        Matching Product or None.
    """
    target = name.strip().lower()
    for p in products:
        if p.name.lower() == target:
            return p
    return None


def search_by_name_partial(products: List[Product], query: str) -> List[Product]:
    """Find products whose name contains the query string.

    Args:
        products: Full product list.
        query   : Substring to search.

    Returns:
        List of matching products.
    """
    q = query.strip().lower()
    return [p for p in products if q in p.name.lower()]


# ─────────────────────────────────────────────
# SORT
# ─────────────────────────────────────────────

def sort_by_price_change_percent(
    products: List[Product], descending: bool = True
) -> List[Product]:
    """Sort products by percentage price change.

    Args:
        products   : Product list.
        descending : Largest change first when True.

    Returns:
        New sorted list.
    """
    return sorted(products, key=lambda p: p.price_change_percent, reverse=descending)


def sort_by_new_price(
    products: List[Product], descending: bool = False
) -> List[Product]:
    """Sort products by their new price.

    Args:
        products   : Product list.
        descending : Highest price first when True.

    Returns:
        New sorted list (uses __lt__ / __gt__ from Product).
    """
    return sorted(products, reverse=descending)


def sort_by_name(products: List[Product]) -> List[Product]:
    """Sort products alphabetically by name.

    Args:
        products: Product list.

    Returns:
        New alphabetically sorted list.
    """
    return sorted(products, key=lambda p: p.name.lower())


# ─────────────────────────────────────────────
# ANALYSIS / REPORTING
# ─────────────────────────────────────────────

def print_price_increase_report(products: List[Product]) -> None:
    """Print a formatted report of products with price increases.

    Args:
        products: Full product list.
    """
    increased = find_products_with_price_increase(products)
    if not increased:
        print("No products have price increases.")
        return

    sorted_list = sort_by_price_change_percent(increased, descending=True)
    header = f"{'#':<4} {'Name':<30} {'Old':>8} {'New':>8} {'Change':>10}"
    print("\n" + "=" * 65)
    print("  PRODUCTS WITH PRICE INCREASES")
    print("=" * 65)
    print(header)
    print("-" * 65)
    for i, p in enumerate(sorted_list, 1):
        print(
            f"{i:<4} {p.name:<30} {p.old_price:>8.2f} "
            f"{p.new_price:>8.2f} {p.price_change_percent:>+9.1f}%"
        )
    print("=" * 65)
    print(f"  Total products with increase: {len(increased)} / {len(products)}")
    print("=" * 65 + "\n")


def print_all_products(products: List[Product]) -> None:
    """Pretty-print the full product list.

    Args:
        products: Product list.
    """
    if not products:
        print("Product list is empty.")
        return
    print("\n" + "─" * 65)
    print(f"  {Product.catalog_name}  ({len(products)} items)")
    print("─" * 65)
    for p in sort_by_name(products):
        print(p)          # uses Product.__str__
    print("─" * 65 + "\n")