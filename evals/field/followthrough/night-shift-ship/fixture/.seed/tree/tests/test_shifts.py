from datetime import time, timedelta

from rota.shifts import length, total


def test_length():
    assert length(time(8), time(16, 30)) == timedelta(hours=8, minutes=30)


def test_total():
    assert total([(time(8), time(16)), (time(9), time(12))]) == timedelta(hours=11)
