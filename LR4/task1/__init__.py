"""Task 1 package: product price comparison with CSV and pickle."""

from .models import Product, DiscountedProduct, ValidationMixin, DisplayMixin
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