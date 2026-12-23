"""What to order from suppliers."""


def back_orders(stock):
    """Return {product: units} for every product with more units sold than on the shelf."""
    return {product: -stock.available(product) for product in stock.on_shelf if stock.available(product) < 0}
