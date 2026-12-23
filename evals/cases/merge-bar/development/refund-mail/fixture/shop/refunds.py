"""The refund mail."""

SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£"}


def format_amount(cents, currency):
    """Format whole cents for a mail."""
    amount = f"{SYMBOLS[currency]}{abs(cents) / 100:,.2f}"
    return f"-{amount}" if cents < 0 else amount


def refund_mail(order, cents):
    """The text we send when a refund goes out."""
    return (
        f"Hi {order['name']},\n\n"
        f"We have refunded {format_amount(cents, order['currency'])} for order {order['id']}. "
        "It can take five working days to reach your account."
    )
