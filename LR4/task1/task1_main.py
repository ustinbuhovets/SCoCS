"""
Lab 4 - Task 1: Interactive menu
Description: User interface for the product price comparison system
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import os
from typing import List

from .models import Product, DiscountedProduct
from .csv_handler import CSVHandler
from .pickle_handler import PickleHandler
from .operations import (
    find_products_with_price_increase,
    search_by_name_exact,
    search_by_name_partial,
    sort_by_price_change_percent,
    sort_by_new_price,
    sort_by_name,
    print_price_increase_report,
    print_all_products,
)

# ── File paths ────────────────────────────────────────────────────────────────
_BASE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
CSV_PATH    = os.path.join(_BASE, "products.csv")
PICKLE_PATH = os.path.join(_BASE, "products.pkl")

# ── Sample data (loaded on first run) ────────────────────────────────────────
SAMPLE_PRODUCTS: List[Product] = [
    Product("Laptop",        85000.00, 95000.00),
    Product("Smartphone",   45000.00, 43000.00),
    Product("Headphones",    8500.00,  9200.00),
    Product("Keyboard",      3200.00,  3200.00),
    Product("Monitor",      32000.00, 37500.00),
    Product("Mouse",         1500.00,  1350.00),
    Product("USB-C Hub",     4200.00,  4800.00),
    DiscountedProduct("Webcam", 6000.00, 6500.00, discount_percent=10.0),
]


# ── Input helpers ─────────────────────────────────────────────────────────────

def _input_float(prompt: str) -> float:
    """Prompt user until a valid positive float is entered."""
    while True:
        raw = input(prompt).strip().replace(",", ".")
        try:
            value = float(raw)
            if value > 0:
                return value
            print("  ✗ Price must be greater than zero.")
        except ValueError:
            print("  ✗ Please enter a valid number (e.g. 1500.00).")


def _input_str(prompt: str) -> str:
    """Prompt user until a non-empty string is entered."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  ✗ Input cannot be empty.")


def _input_choice(prompt: str, valid: set) -> str:
    """Prompt user until one of the valid choices is entered."""
    while True:
        choice = input(prompt).strip().lower()
        if choice in valid:
            return choice
        print(f"  ✗ Please enter one of: {', '.join(sorted(valid))}")


# ── Sub-menus ─────────────────────────────────────────────────────────────────

def _menu_add_product(products: List[Product]) -> None:
    """Interactive flow: add a new product to the list."""
    print("\n  ── Add product ──")
    name      = _input_str("  Name           : ")
    old_price = _input_float("  Old price      : ")
    new_price = _input_float("  New price      : ")

    kind = _input_choice(
        "  Type (p=plain / d=discounted) : ", {"p", "d"}
    )
    try:
        if kind == "d":
            disc = _input_float("  Discount %     : ")
            product = DiscountedProduct(name, old_price, new_price, disc)
        else:
            product = Product(name, old_price, new_price)
        products.append(product)
        print(f"\n  ✓ Added: {product}")
    except ValueError as exc:
        print(f"  ✗ Error: {exc}")


def _menu_search(products: List[Product]) -> None:
    """Interactive product search."""
    print("\n  ── Search ──")
    kind = _input_choice("  Search type (e=exact / p=partial) : ", {"e", "p"})
    query = _input_str("  Query : ")

    if kind == "e":
        result = search_by_name_exact(products, query)
        if result:
            print(f"\n{result.get_info()}")
        else:
            print(f"  ✗ No product named '{query}' found.")
    else:
        results = search_by_name_partial(products, query)
        if results:
            print(f"\n  Found {len(results)} match(es):")
            for p in results:
                print(f"    {p}")
        else:
            print(f"  ✗ No products matching '{query}'.")


def _menu_sort(products: List[Product]) -> None:
    """Interactive sort and display."""
    print("\n  ── Sort ──")
    key = _input_choice(
        "  Sort by (1=% change / 2=price / 3=name) : ", {"1", "2", "3"}
    )
    if key == "1":
        lst = sort_by_price_change_percent(products)
        print("\n  Sorted by price change % (descending):")
    elif key == "2":
        lst = sort_by_new_price(products)
        print("\n  Sorted by new price (ascending):")
    else:
        lst = sort_by_name(products)
        print("\n  Sorted alphabetically:")

    for p in lst:
        print(f"    {p}")


def _menu_save(products: List[Product], handler_type: str) -> None:
    """Save to CSV or pickle depending on handler_type ('csv'/'pkl')."""
    if handler_type == "csv":
        CSVHandler(CSV_PATH).save(products)
    else:
        PickleHandler(PICKLE_PATH).save(products)


def _menu_load(handler_type: str) -> List[Product]:
    """Load from CSV or pickle."""
    if handler_type == "csv":
        return CSVHandler(CSV_PATH).load()
    return PickleHandler(PICKLE_PATH).load()


# ── Main menu ─────────────────────────────────────────────────────────────────

def run() -> None:
    """Entry point for Task 1 interactive session."""
    print("\n" + "═" * 55)
    print("   LAB 4 — TASK 1 — Product Price Tracker  (Variant 8)")
    print("═" * 55)
    print(f"   Catalog     : {Product.catalog_name}")
    print(f"   Total items : {Product.get_item_count()}")
    print("═" * 55)

    # Initialise with sample data
    products: List[Product] = list(SAMPLE_PRODUCTS)

    MENU = """
  ┌─────────────────────────────────────────────┐
  │  1  Show all products                        │
  │  2  Show products with price INCREASE        │
  │  3  Add a product                            │
  │  4  Search a product                         │
  │  5  Sort products                            │
  │  6  Save  (CSV)                              │
  │  7  Load  (CSV)                              │
  │  8  Save  (pickle)                           │
  │  9  Load  (pickle)                           │
  │  0  Return to main menu                      │
  └─────────────────────────────────────────────┘"""

    while True:
        print(MENU)
        choice = _input_choice("  Choice : ", {"0","1","2","3","4","5","6","7","8","9"})

        if choice == "1":
            print_all_products(products)

        elif choice == "2":
            print_price_increase_report(products)

        elif choice == "3":
            _menu_add_product(products)

        elif choice == "4":
            _menu_search(products)

        elif choice == "5":
            _menu_sort(products)

        elif choice == "6":
            _menu_save(products, "csv")

        elif choice == "7":
            products = _menu_load("csv")

        elif choice == "8":
            _menu_save(products, "pkl")

        elif choice == "9":
            products = _menu_load("pkl")

        elif choice == "0":
            break