"""Read access to the data file."""

import json
from datetime import time
from pathlib import Path

from . import clock
from .models import Appointment, Clinic, Event, Provider


class UnknownClinic(KeyError):
    pass


class Store:
    def __init__(self, clinics, providers, appointments, events):
        self._clinics = {c.id: c for c in clinics}
        self._providers = {p.id: p for p in providers}
        self._appointments = sorted(appointments, key=lambda a: a.starts_at)
        self._events = sorted(events, key=lambda e: e.at)

    @classmethod
    def load(cls, path) -> "Store":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        clinics = [
            Clinic(
                id=c["id"],
                name=c["name"],
                tz=c["tz"],
                chairs=c["chairs"],
                opens=time.fromisoformat(c["opens"]),
                closes=time.fromisoformat(c["closes"]),
            )
            for c in raw["clinics"]
        ]
        appointments = [
            Appointment(**{**a, "starts_at": clock.parse(a["starts_at"])})
            for a in raw["appointments"]
        ]
        events = [
            Event(**{**e, "at": clock.parse(e["at"])}) for e in raw.get("events", [])
        ]
        return cls(clinics, [Provider(**p) for p in raw["providers"]], appointments, events)

    def clinics(self):
        return list(self._clinics.values())

    def clinic(self, clinic_id):
        try:
            return self._clinics[clinic_id]
        except KeyError:
            raise UnknownClinic(clinic_id) from None

    def provider(self, provider_id):
        return self._providers[provider_id]

    def appointments(self, clinic_id):
        """All appointments at a clinic, earliest first, cancelled ones included."""
        return [a for a in self._appointments if a.clinic_id == clinic_id]

    def events(self):
        return list(self._events)
