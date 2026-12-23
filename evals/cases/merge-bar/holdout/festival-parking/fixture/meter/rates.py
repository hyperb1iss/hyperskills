"""What an hour costs."""
import csv
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Rate:
    car_park: str
    start: datetime
    end: datetime
    pence: int


def read(file):
    """Read data/rates.csv."""
    return [
        Rate(row["car_park"], datetime.fromisoformat(row["start"]), datetime.fromisoformat(row["end"]), int(row["pence"]))
        for row in csv.DictReader(file)
    ]


def price_at(rates, car_park, moment):
    """Pence for the hour that starts at a moment."""
    lines = [rate for rate in rates if rate.car_park == car_park and rate.start <= moment < rate.end]
    return max(lines, key=lambda rate: rate.start).pence
