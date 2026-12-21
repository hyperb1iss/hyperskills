"""Shift hours. Shifts are pairs of clock times."""
from datetime import timedelta


def _clock(t):
    return timedelta(hours=t.hour, minutes=t.minute)


def length(start, end):
    return _clock(end) - _clock(start)


def total(shifts):
    return sum((length(start, end) for start, end in shifts), timedelta())
