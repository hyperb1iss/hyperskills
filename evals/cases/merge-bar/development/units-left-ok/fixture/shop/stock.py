"""How many units of each product are spoken for."""


class Stock:
    def __init__(self, on_shelf):
        self.on_shelf = dict(on_shelf)
        self.held = {product: {} for product in on_shelf}

    def available(self, product):
        """Units on the shelf that are not held for an order. Below zero, it is the number on back order."""
        return self.on_shelf[product] - sum(self.held[product].values())

    def reserve(self, product, order, units):
        """Hold units for an order until they ship. The order may ask for more than the shelf has."""
        self.held[product][order] = units

    def ship(self, product, order, units):
        """Take the units of one parcel off the shelf and off the order's hold."""
        self.on_shelf[product] -= units
        self.held[product][order] -= units
        if not self.held[product][order]:
            del self.held[product][order]


def units_left(stock, product):
    """Units left to show outside the company, never below zero."""
    return max(0, stock.available(product))
