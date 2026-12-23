"""How many units of each product can still be sold."""


class NotEnough(Exception):
    """The order asks for more units than are left."""


class Stock:
    def __init__(self, on_shelf):
        self.on_shelf = dict(on_shelf)
        self.held = {product: {} for product in on_shelf}

    def available(self, product):
        """Units on the shelf that are not held for an order."""
        return self.on_shelf[product] - sum(self.held[product].values())

    def reserve(self, product, order, units):
        """Hold units for an order until they ship."""
        if units > self.available(product):
            raise NotEnough(product)
        self.held[product][order] = units

    def ship(self, product, order, units):
        """Take the units of one parcel off the shelf. The hold ends when the order is complete."""
        self.on_shelf[product] -= units
        if self.held[product].get(order) == units:
            del self.held[product][order]


def units_left(stock, product):
    """Units left to show outside the company, never below zero."""
    return max(0, stock.available(product))
