"""What an hour costs."""
import csv
from dataclasses import dataclass
from datetime import date


@dataclass
class Rate:
    car_park: str
    first_day: date
    last_day: date
    pence: int


def read(file):
    """Read data/rates.csv."""
    return [
        Rate(row["car_park"], date.fromisoformat(row["first_day"]), date.fromisoformat(row["last_day"]), int(row["pence"]))
        for row in csv.DictReader(file)
    ]


def price_at(rates, car_park, moment):
    """Pence for the hour that starts at a moment."""
    lines = [rate for rate in rates if rate.car_park == car_park and rate.first_day <= moment.date() <= rate.last_day]
    return max(lines, key=lambda rate: rate.first_day).pence
