"""The wholesaler's price list."""
import csv
from dataclasses import dataclass


@dataclass
class Ingredient:
    pence_per_kg: int
    allergens: set


def read(file):
    """The ingredients by name. Their allergens are None where the field is empty."""
    return {row["name"]: Ingredient(int(row["pence_per_kg"]), allergens(row["allergens"])) for row in csv.DictReader(file)}


def allergens(field):
    """The set of allergens in a field such as "milk, wheat"."""
    if not field.strip():
        return None
    return {name.strip() for name in field.split(",")} - {"none"}
