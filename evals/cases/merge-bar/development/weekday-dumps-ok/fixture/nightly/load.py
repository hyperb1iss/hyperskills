"""Read the records back."""
import json


class Empty(Exception):
    """The file has no records. The statistics office gets this message and asks us for a new file."""


def read(store, name):
    """Return the records of one file as {id: record}."""
    return {record["id"]: record for record in map(json.loads, store[name].splitlines())}


def newest(store, kind):
    """The name of the newest file of a kind, or None."""
    return max((name for name in store if name.endswith(f"-{kind}.json")), default=None)


def load(store):
    """Return the records of the last full file with the newest changes on top."""
    full = newest(store, "full")
    records = read(store, full)
    if not records:
        raise Empty(full)
    changes = newest(store, "changes")
    if changes and changes > full:
        records.update(read(store, changes))
    return records
