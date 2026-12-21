"""Holds that kitchens place on shared stock."""
from dataclasses import dataclass


class NotEnoughStock(Exception):
    pass


@dataclass
class Hold:
    sku: str
    units: int
    kitchen: str
    standing: bool = False  # contract catering, kept until released


class Shelf:
    def __init__(self, stock):
        self.stock = dict(stock)
        self.holds = []

    def available(self, sku):
        held = sum(h.units for h in self.holds if h.sku == sku)
        return self.stock.get(sku, 0) - held

    def hold(self, sku, units, kitchen, standing=False):
        if units > self.available(sku):
            raise NotEnoughStock(sku)
        hold = Hold(sku, units, kitchen, standing)
        self.holds.append(hold)
        return hold

    def release(self, hold):
        self.holds.remove(hold)
