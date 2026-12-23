"""The file partners load every hour."""
import csv

from .stock import units_left


def write(stock, prices, out):
    """Write one line for each product that has a price."""
    rows = csv.writer(out)
    rows.writerow(["product", "price", "units"])
    for product in sorted(prices):
        rows.writerow([product, prices[product], units_left(stock, product)])
