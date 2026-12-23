"""What an hour costs during an event."""
import csv
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Event:
    car_park: str
    start: datetime
    end: datetime
    pence: int


def read(file):
    """Read data/events.csv."""
    return [
        Event(row["car_park"], datetime.fromisoformat(row["start"]), datetime.fromisoformat(row["end"]), int(row["pence"]))
        for row in csv.DictReader(file)
    ]


def price_at(events, car_park, moment):
    """Pence for the hour that starts at a moment, or None when no event covers it."""
    lines = [event for event in events if event.car_park == car_park and event.start <= moment < event.end]
    return max(lines, key=lambda event: event.start).pence if lines else None
