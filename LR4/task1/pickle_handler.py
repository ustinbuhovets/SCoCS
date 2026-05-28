"""
Lab 4 - Task 1: Pickle file handler
Description: Read/write Product list using Python pickle serialisation
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import os
import pickle
from typing import List

from .models import Product


class PickleHandler:
    """Handles saving and loading Product objects via pickle.

    Attributes:
        filepath: Path to the .pkl file.
    """

    def __init__(self, filepath: str) -> None:
        """Initialise handler.

        Args:
            filepath: Path to pickle file (created when saving).
        """
        self.filepath = filepath

    def save(self, products: List[Product]) -> None:
        """Serialise and overwrite the pickle file.

        Args:
            products: Products to persist.
        """
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, "wb") as fh:
            pickle.dump(products, fh)
        print(f"[PKL] Saved {len(products)} product(s) to '{self.filepath}'")

    def load(self) -> List[Product]:
        """Deserialise products from pickle file.

        Returns:
            List of Product instances (empty if file missing or corrupted).
        """
        if not os.path.exists(self.filepath):
            print(f"[PKL] File not found: '{self.filepath}' — returning empty list.")
            return []
        try:
            with open(self.filepath, "rb") as fh:
                products: List[Product] = pickle.load(fh)
            print(f"[PKL] Loaded {len(products)} product(s) from '{self.filepath}'")
            return products
        except (pickle.UnpicklingError, EOFError, Exception) as exc:
            print(f"[PKL] Error reading '{self.filepath}': {exc}")
            return []

    def append_product(self, product: Product) -> None:
        """Load existing list, append product, and save back.

        Args:
            product: Product to add.
        """
        products = self.load()
        products.append(product)
        self.save(products)
        print(f"[PKL] Appended '{product.name}'")