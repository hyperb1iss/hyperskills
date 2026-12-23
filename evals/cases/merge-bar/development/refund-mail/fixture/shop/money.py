"""Amounts are whole cents."""
SIGNS = {"USD": "$", "EUR": "€", "GBP": "£"}


def show(cents, currency):
    """-123456, "USD" becomes "-$1,234.56"."""
    sign = "-" if cents < 0 else ""
    return f"{sign}{SIGNS[currency]}{abs(cents) // 100:,}.{abs(cents) % 100:02}"
