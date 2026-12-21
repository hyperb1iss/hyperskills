"""Loggers that have lost mains power."""


def on_battery(site):
    """(room, hours left) for loggers that draw on their battery, most urgent first."""
    found = []
    for room, report in site.latest():
        high, low = report.payload[8:10]
        current = high << 8 | low
        if current < 0:
            charge = report.payload[12] << 8 | report.payload[13]
            found.append((room, charge / -current))
    return sorted(found, key=lambda item: item[1])
