from datetime import date

from domeslots.slots import slots


def hours(night):
    return [slot.hour for slot in slots(night)]


def test_an_hour_each():
    assert hours(date(2026, 9, 3)) == [21, 22, 23, 0, 1, 2, 3, 4]


def test_short_nights_in_june():
    assert hours(date(2026, 6, 20)) == [23, 0, 1]


def test_long_nights_in_december():
    assert hours(date(2026, 12, 20))[0] == 18
    assert len(slots(date(2026, 12, 20))) == 12
