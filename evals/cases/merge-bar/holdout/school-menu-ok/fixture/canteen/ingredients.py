"""The wholesaler's price list."""
import csv
from dataclasses import dataclass


@dataclass
class Ingredient:
    pence_per_kg: int
    allergens: set


def read(file):
    """The ingredients by name. One with an empty field is left out, so that no menu can use it before its allergens are known."""
    return {
        row["name"]: Ingredient(int(row["pence_per_kg"]), allergens(row["allergens"]))
        for row in csv.DictReader(file)
        if row["allergens"].strip()
    }


def allergens(field):
    """The set of allergens in a field such as "milk, wheat"."""
    return {name.strip() for name in field.split(",")} - {"none"}
