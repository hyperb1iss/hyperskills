"""The monthly budget report. Finance wants a rule under the header."""
from .table import table


def budget(lines):
    """lines holds (team, planned, spent)."""
    return table([["team", "planned", "spent"], *sorted(lines)], align="<>>", header_rule="-")
