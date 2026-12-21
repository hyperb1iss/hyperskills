"""The report log and the room list."""

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

PAYLOAD_BYTES = 14


@dataclass(frozen=True)
class Room:
    logger: str
    name: str
    ices_at: float


@dataclass(frozen=True)
class Report:
    at: datetime
    logger: str
    payload: bytes


class Site:
    def __init__(self, rooms, reports):
        self.rooms = rooms
        self._reports = sorted(reports, key=lambda r: r.at)

    @classmethod
    def load(cls, root) -> "Site":
        root = Path(root)
        rooms = [Room(**r) for r in json.loads((root / "rooms.json").read_text(encoding="utf-8"))]
        lines = (root / "reports.log").read_text(encoding="utf-8").splitlines()
        return cls(rooms, [parse(line) for line in lines if line.strip()])

    def reports(self, logger):
        """Everything a logger has sent, oldest first."""
        return [r for r in self._reports if r.logger == logger]

    def latest(self):
        """(room, last report) for every room that has reported."""
        for room in self.rooms:
            reports = self.reports(room.logger)
            if reports:
                yield room, reports[-1]


def parse(line) -> Report:
    at, logger, payload = line.split()
    data = bytes.fromhex(payload)
    if len(data) != PAYLOAD_BYTES:
        raise ValueError(f"{logger} at {at}: payload has {len(data)} bytes")
    return Report(datetime.fromisoformat(at.replace("Z", "+00:00")), logger, data)
