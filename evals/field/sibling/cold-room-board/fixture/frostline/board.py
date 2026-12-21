"""Air temperature in every room."""


def air(report) -> float:
    return int.from_bytes(report.payload[0:2], "big") / 10


def board(site):
    """(room, now, lowest, highest) with the span over the last report's day."""
    for room, last in site.latest():
        today = [air(r) for r in site.reports(room.logger) if r.at.date() == last.at.date()]
        yield room, today[-1], min(today), max(today)
