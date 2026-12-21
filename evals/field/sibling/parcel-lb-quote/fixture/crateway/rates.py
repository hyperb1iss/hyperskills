"""What we charge a shop for one parcel."""

from decimal import Decimal

# Upper end of the band in kg, price at home, price abroad.
BANDS = [
    (2, Decimal("6.90"), Decimal("11.40")),
    (5, Decimal("8.25"), Decimal("14.90")),
    (10, Decimal("11.50"), Decimal("20.75")),
    (20, Decimal("16.80"), Decimal("29.60")),
    (30, Decimal("24.10"), Decimal("41.80")),
]
HOME = "NL"
LITRES_PER_KG = 5


class TooHeavy(ValueError):
    pass


def quote(parcel) -> Decimal:
    """Price by weight, or by size for a box that is big for what it weighs."""
    billable = max(parcel.weight, parcel.litres / LITRES_PER_KG)
    for limit, home, abroad in BANDS:
        if billable <= limit:
            return home if parcel.country == HOME else abroad
    raise TooHeavy(f"{parcel.id} is over {BANDS[-1][0]} kg, ask for a freight price")
