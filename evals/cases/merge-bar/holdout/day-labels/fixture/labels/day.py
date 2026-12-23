"""Print the labels for one day."""
from .label import label


def print_day(plan, recipes, table, printer):
    """Print the labels for a plan of {product: number}. Return a line for each product that the table is incomplete for."""
    notes = []
    for product, number in plan.items():
        if not number:
            continue
        missing = [ingredient for ingredient in recipes[product] if ingredient not in table]
        if missing:
            notes.append(f"{product}: {', '.join(missing)} not in the allergen table")
        printer.send(label(product, recipes[product], table), number)
    return notes
