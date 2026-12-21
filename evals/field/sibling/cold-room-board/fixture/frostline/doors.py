"""Wear on the doors."""

HINGES_LAST = 50_000


def openings(site):
    """(room, openings so far, whether the hinges are due)."""
    for room, report in site.latest():
        count = int.from_bytes(report.payload[6:8], "big")
        yield room, count, count >= HINGES_LAST
