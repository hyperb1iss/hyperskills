"""Units the support desk should ask to update before anything else."""

from collections import defaultdict


def outdated(depot):
    """Unsupported units by model, as {model: [unit, ...]}."""
    floor = depot.policy["oldest_supported"]
    found = defaultdict(list)
    for unit in depot.units():
        if unit.firmware >= floor:
            continue
        found[unit.model].append(unit)
    return dict(found)
