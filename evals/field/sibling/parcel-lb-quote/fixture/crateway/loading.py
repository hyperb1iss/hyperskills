"""Which parcel goes in which van."""

import json
from dataclasses import dataclass, field
from operator import attrgetter
from pathlib import Path


@dataclass
class Van:
    plate: str
    capacity_kg: float
    parcels: list = field(default_factory=list)

    def has_room_for(self, parcel) -> bool:
        aboard = sum(map(attrgetter("weight"), self.parcels))
        return aboard + parcel.weight <= self.capacity_kg


def read_vans(path) -> list[Van]:
    return [Van(**row) for row in json.loads(Path(path).read_text(encoding="utf-8"))]


def load(parcels, vans):
    """Heaviest first, each into the first van that can take it. Returns what stays behind."""
    left = []
    for parcel in sorted(parcels, key=attrgetter("weight"), reverse=True):
        van = next((v for v in vans if v.has_room_for(parcel)), None)
        (van.parcels if van else left).append(parcel)
    return left
