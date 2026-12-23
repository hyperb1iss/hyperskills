"""python -m meter CAR_PARK ARRIVAL DEPARTURE"""
import pathlib
import sys
from datetime import datetime

from . import events, rates, stay

DATA = pathlib.Path(__file__).parent.parent / "data"


def ticket(car_park, arrival, departure):
    """The text on the ticket."""
    with open(DATA / "rates.csv", encoding="utf-8", newline="") as file:
        known = rates.read(file)
    with open(DATA / "events.csv", encoding="utf-8", newline="") as file:
        planned = events.read(file)
    hours = stay.prices(known, planned, car_park, datetime.fromisoformat(arrival), datetime.fromisoformat(departure))
    return "\n".join([*stay.lines(hours), f"Total {sum(hours) / 100:.2f}"])


if __name__ == "__main__":
    print(ticket(*sys.argv[1:]))
