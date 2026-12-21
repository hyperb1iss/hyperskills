"""The parcels file."""

import csv
from dataclasses import dataclass, fields
from pathlib import Path

UNITS = ("kg", "lb")


class BadParcel(ValueError):
    pass


@dataclass(frozen=True)
class Parcel:
    id: str
    shop: str
    contents: str
    weight: float
    unit: str
    length_cm: float
    width_cm: float
    height_cm: float
    country: str
    postcode: str
    recipient: str
    value_eur: float

    @property
    def litres(self) -> float:
        return self.length_cm * self.width_cm * self.height_cm / 1000


def read_parcels(path) -> dict[str, Parcel]:
    """Parcels by id, in the order of the file."""
    parcels = {}
    with Path(path).open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            parcel = _parse(row)
            parcels[parcel.id] = parcel
    return parcels


def _parse(row) -> Parcel:
    values = {}
    for field in fields(Parcel):
        text = (row.get(field.name) or "").strip()
        try:
            values[field.name] = field.type(text)
        except ValueError:
            raise BadParcel(f"{row.get('id')}: {field.name} is {text!r}") from None
    if values["unit"] not in UNITS:
        raise BadParcel(f"{row.get('id')}: unit is {values['unit']!r}, not kg or lb")
    if values["weight"] <= 0:
        raise BadParcel(f"{row.get('id')}: weight has to be more than zero")
    return Parcel(**values)
