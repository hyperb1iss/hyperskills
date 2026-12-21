from datetime import date

from domeslots.slots import slots


def hours(night):
    return [slot.hour for slot in slots(night)]


def test_an_hour_each():
    assert hours(date(2026, 10, 3)) == [21, 22, 23, 0, 1, 2, 3, 4]
