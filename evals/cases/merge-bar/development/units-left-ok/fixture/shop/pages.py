"""What a shopper sees about a product."""
from .stock import units_left

FEW = 5


def stock_line(stock, product):
    """The line under the price."""
    units = units_left(stock, product)
    if units == 0:
        return "None left right now"
    if units <= FEW:
        return f"Only {units} left"
    return f"{units} left"


def card(stock, product, title, price):
    """The product as it appears in search results."""
    return {"title": title, "price": price, "stock": stock_line(stock, product)}
