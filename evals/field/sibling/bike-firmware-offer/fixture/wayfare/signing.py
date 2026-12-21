"""Signed images need a bootloader that can check them."""

# The vendor's numbering, see the README.
CHECKS_SIGNATURES_SINCE = "1.2"


def unsigned(depot):
    """Units that can't take a signed image over the air."""
    return [u for u in depot.units() if u.bootloader < CHECKS_SIGNATURES_SINCE]
