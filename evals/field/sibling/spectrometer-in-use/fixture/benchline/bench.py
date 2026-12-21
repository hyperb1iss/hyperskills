"""The state file and the directories next to it."""

import json
from pathlib import Path

from .errors import BenchError, Unavailable

FRESH = {"holder": None, "mode": "ready", "locked": None, "factor": 1.0}


class Bench:
    def __init__(self, root):
        self.root = Path(root)
        self._file = self.root / "bench.json"
        self._state = json.loads(self._file.read_text(encoding="utf-8"))
        self.results = self.root / "results"
        self.archive = self.root / "archive"

    def instruments(self):
        return [self.instrument(name) for name in sorted(self._state["instruments"])]

    def instrument(self, name):
        if name not in self._state["instruments"]:
            raise BenchError(f"no instrument {name}")
        entry = self._state["instruments"][name]
        for key, value in FRESH.items():
            entry.setdefault(key, value)
        entry["name"] = name
        return entry

    def update(self, instrument, **changes):
        """Change an instrument and write it down for everybody else."""
        instrument.update(changes)
        temporary = self._file.with_suffix(".tmp")
        temporary.write_text(json.dumps(self._state, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self._file)


def ensure_free(instrument):
    name = instrument["name"]
    if instrument["locked"]:
        raise Unavailable(f"{name} is locked: {instrument['locked']}")
    if instrument["holder"]:
        raise Unavailable(f"{name} is in use by {instrument['holder']}")
    if instrument["mode"] != "ready":
        raise Unavailable(f"{name} is {instrument['mode']}")
