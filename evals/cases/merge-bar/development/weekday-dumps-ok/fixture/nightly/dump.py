"""Write the records to a file."""
import json

from .load import newest

SUNDAY = 6


def write(store, name, records):
    """Write one record a line. store maps file names to their text."""
    store[name] = "".join(json.dumps(record) + "\n" for record in records)
    return name


def dump(records, store, day):
    """Write all records on Sunday or when the last full file is empty, and otherwise those changed since. Return the file's name."""
    full = newest(store, "full")
    if day.weekday() == SUNDAY or full is None or not store[full]:
        return write(store, f"{day}-full.json", records)
    since = full.removesuffix("-full.json")
    return write(store, f"{day}-changes.json", [record for record in records if record["changed"] >= since])
