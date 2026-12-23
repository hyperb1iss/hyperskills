"""The cart page."""
from .money import show


def total_line(cart):
    return f"Total: {show(sum(item['cents'] for item in cart['items']), cart['currency'])}"
