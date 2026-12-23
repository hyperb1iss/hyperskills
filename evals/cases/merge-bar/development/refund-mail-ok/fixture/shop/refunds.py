"""The refund mail."""
from .money import show


def refund_mail(order, cents):
    """The text we send when a refund goes out."""
    return (
        f"Hi {order['name']},\n\n"
        f"We have refunded {show(cents, order['currency'])} for order {order['id']}. "
        "It can take five working days to reach your account."
    )


def bank_amount(cents):
    """The bank file wants a plain number with a comma before the cents and nothing else: 1234,56."""
    return f"{cents // 100},{cents % 100:02}"


def bank_line(order, cents):
    """One line of the refund file the bank reads each night."""
    return f"{order['id']};{order['currency']};{bank_amount(cents)}"
