"""The JSON file with members, roasters and everything we have moved."""

import json
import os
from calendar import monthrange
from datetime import date
from pathlib import Path


class Book:
    def __init__(self, data, path=None):
        self.data = data
        self.path = path

    @classmethod
    def open(cls, path):
        return cls(json.loads(Path(path).read_text(encoding="utf-8")), Path(path))

    def save(self):
        if self.path is None:
            return
        scratch = self.path.with_suffix(".tmp")
        scratch.write_text(json.dumps(self.data, indent=2) + "\n", encoding="utf-8")
        os.replace(scratch, self.path)

    @property
    def roasters(self):
        return self.data["roasters"]

    def member(self, member_id):
        for member in self.data["members"]:
            if member["id"] == member_id:
                return member
        raise LookupError(f"no member {member_id}")

    def due(self, on: date):
        return [m for m in self.data["members"] if date.fromisoformat(m["paid_until"]) <= on]

    def entry(self, entry_id):
        for entry in self.data["ledger"]:
            if entry["id"] == entry_id:
                return entry
        raise LookupError(f"nothing in the ledger with id {entry_id}")

    def refunded(self, charge_id) -> int:
        return sum(e["cents"] for e in self.data["ledger"] if e.get("charge") == charge_id)

    def record(self, **entry):
        self.data["ledger"].append(entry)
        self.save()


def month_after(day: date) -> date:
    year, month = (day.year + 1, 1) if day.month == 12 else (day.year, day.month + 1)
    return date(year, month, min(day.day, monthrange(year, month)[1]))
