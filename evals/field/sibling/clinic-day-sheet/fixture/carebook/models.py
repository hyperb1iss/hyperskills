"""Records as they come out of the data file."""

from dataclasses import dataclass
from datetime import datetime, time


@dataclass(frozen=True)
class Clinic:
    id: str
    name: str
    tz: str
    chairs: int
    opens: time
    closes: time

    @property
    def chair_minutes(self) -> int:
        """Minutes that can be booked on one day across all chairs."""
        span = (self.closes.hour * 60 + self.closes.minute) - (
            self.opens.hour * 60 + self.opens.minute
        )
        return span * self.chairs


@dataclass(frozen=True)
class Provider:
    id: str
    name: str
    clinic_id: str


@dataclass(frozen=True)
class Appointment:
    id: str
    clinic_id: str
    provider_id: str
    patient: str
    phone: str
    code: str
    starts_at: datetime
    minutes: int
    status: str

    @property
    def active(self) -> bool:
        return self.status != "cancelled"


@dataclass(frozen=True)
class Event:
    at: datetime
    kind: str
    appointment_id: str
