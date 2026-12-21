"""Which release a unit should install next."""


def offer(depot, serial):
    """Return the version to install, or None when the unit is up to date."""
    unit = depot.unit(serial)
    latest = max((r.version for r in depot.releases(unit.channel)), default=unit.firmware)
    return latest if latest > unit.firmware else None
