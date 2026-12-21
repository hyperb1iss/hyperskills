"""Hand-off of the appointment event log to the state registry."""

import json
from itertools import groupby
from pathlib import Path

from .clock import parse, stamp


class Rejected(ValueError):
    """The registry's loader would refuse this file."""


def write_bundles(store, out_dir):
    """Write one `events-<day>.ndjson` per UTC day and return the paths.

    The registry picks a day's file up just after 00:00 UTC and refuses it when
    an event in it falls outside that UTC day; `check` applies the same rule.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for day, events in groupby(store.events(), key=lambda e: e.at.date()):
        path = out_dir / f"events-{day}.ndjson"
        with path.open("w", encoding="utf-8") as fh:
            for e in events:
                row = {"at": stamp(e.at), "kind": e.kind, "appointment": e.appointment_id}
                fh.write(json.dumps(row) + "\n")
        check(path)
        paths.append(path)
    return paths


def check(path):
    day = path.stem.removeprefix("events-")
    for line in path.read_text(encoding="utf-8").splitlines():
        at = parse(json.loads(line)["at"])
        if at.date().isoformat() != day:
            raise Rejected(f"{path.name}: event at {stamp(at)} is not on {day}")
