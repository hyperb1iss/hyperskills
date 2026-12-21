"""The slots of one night, an hour each, while it is dark."""
from datetime import datetime, timedelta

from domeslots.twilight import DARK


def slots(night):
    begin, end = DARK[night.month]
    at = datetime(night.year, night.month, night.day, begin)
    end = datetime(night.year, night.month, night.day, end) + timedelta(days=1)
    out = []
    while at < end:
        out.append(at)
        at += timedelta(hours=1)
    return out
