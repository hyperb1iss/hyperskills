"""The weekly report."""
from .table import table


def weekly(totals):
    return table([["team", "done"], *sorted(totals.items())], align=["left", "right"])
