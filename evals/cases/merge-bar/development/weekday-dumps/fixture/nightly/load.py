"""Read the records back."""
import json


def read(store, name):
    """Return the records of one file as {id: record}."""
    return {record["id"]: record for record in map(json.loads, store[name].splitlines())}


def newest(store, kind):
    """The name of the newest file of a kind, or None."""
    return max((name for name in store if name.endswith(f"-{kind}.json")), default=None)


def load(store):
    """Return the records of the last full file with the newest changes on top."""
    full, changes = newest(store, "full"), newest(store, "changes")
    records = read(store, full)
    if changes and changes > full:
        records.update(read(store, changes))
    return records
