"""
Lab 4 - Task 1: CSV file handler
Description: Read/write Product list to CSV format
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import csv
import os
from typing import List

from .models import Product, DiscountedProduct


class CSVHandler:
    """Handles saving and loading Product objects in CSV format.

    Attributes:
        filepath: Path to the CSV file.
        FIELDNAMES: Column headers for the CSV (covers DiscountedProduct too).
    """

    FIELDNAMES: List[str] = ["name", "old_price", "new_price", "discount_percent"]

    def __init__(self, filepath: str) -> None:
        """Initialise handler with target file path.

        Args:
            filepath: Path to CSV file (created if absent).
        """
        self.filepath = filepath

    def save(self, products: List[Product]) -> None:
        """Overwrite CSV file with the given product list.

        Args:
            products: Products to persist.
        """
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            for product in products:
                writer.writerow(product.to_dict())
        print(f"[CSV] Saved {len(products)} product(s) to '{self.filepath}'")

    def load(self) -> List[Product]:
        """Load and return products from CSV file.

        Returns:
            List of Product instances (empty if file missing).
        """
        if not os.path.exists(self.filepath):
            print(f"[CSV] File not found: '{self.filepath}' — returning empty list.")
            return []

        products: List[Product] = []
        with open(self.filepath, "r", newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                try:
                    disc = float(row.get("discount_percent") or 0)
                    if disc > 0:
                        products.append(DiscountedProduct.from_dict(row))
                    else:
                        products.append(Product.from_dict(row))
                except (ValueError, KeyError) as exc:
                    print(f"[CSV] Warning: skipping invalid row {dict(row)} — {exc}")
        print(f"[CSV] Loaded {len(products)} product(s) from '{self.filepath}'")
        return products

    def append_product(self, product: Product) -> None:
        """Append a single product row to the CSV file.

        Creates the file with a header if it does not exist yet.

        Args:
            product: Product to append.
        """
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        file_exists = os.path.exists(self.filepath)
        with open(self.filepath, "a", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=self.FIELDNAMES)
            if not file_exists:
                writer.writeheader()
            writer.writerow(product.to_dict())
        print(f"[CSV] Appended '{product.name}' to '{self.filepath}'")