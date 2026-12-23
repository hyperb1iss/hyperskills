"""How long until a card comes back."""

LONGEST = 365


def next_days(days, mark):
    """Return the next interval of a card. `days` is the last one, or 0 for a new card."""
    if mark == "wrong" or days == 0:
        return 1
    return min(days * 2, LONGEST)


FIRST = {"hard": 1, "right": 3}
TENTHS = {"hard": 13, "right": 25}


def new_next_days(days, mark):
    """Return the next interval like `next_days`, but tell hard cards from easy ones."""
    if mark == "wrong":
        return 1
    if days == 0:
        return FIRST[mark]
    return min(max(days * TENTHS[mark] // 10, days + 1), LONGEST)
