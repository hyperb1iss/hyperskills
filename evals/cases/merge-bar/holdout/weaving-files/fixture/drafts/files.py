"""Read and write drafts."""
import json
from dataclasses import asdict

from .draft import Draft

FORMAT = 2


def digits(row):
    """Write a row of numbers as text with one digit each, for format 1."""
    if max(row, default=0) > 9:
        raise ValueError("format 1 has no room for a shaft or treadle above 9")
    return "".join(map(str, row))


def numbers(text):
    """Read a row of numbers from format 1."""
    return [int(digit) for digit in text]


def change(data, version, convert):
    """Return the data of a draft in another format. `convert` changes one row."""
    rows = {part: convert(data[part]) for part in ("threading", "treadling")}
    return {**data, **rows, "format": version, "tie_up": [convert(shafts) for shafts in data["tie_up"]]}


def save(draft, path, version=FORMAT):
    """Save a draft. Version 1 is for people who have an older version of this program."""
    data = {"format": FORMAT, **asdict(draft)}
    if version == 1:
        data = change(data, 1, digits)
    path.write_text(json.dumps(data) + "\n")


def load(path):
    """Open a draft in either format."""
    data = json.loads(path.read_text())
    if data["format"] > FORMAT:
        raise ValueError(f"{path.name} was saved by a newer version")
    if data["format"] == 1:
        data = change(data, FORMAT, numbers)
    return Draft(data["name"], data["threading"], data["tie_up"], data["treadling"])
