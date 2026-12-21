"""The slots of one night, an hour each."""
from datetime import datetime, timedelta

BEGIN, END = 21, 5


def slots(night):
    at = datetime(night.year, night.month, night.day, BEGIN)
    end = datetime(night.year, night.month, night.day, END) + timedelta(days=1)
    out = []
    while at < end:
        out.append(at)
        at += timedelta(hours=1)
    return out
