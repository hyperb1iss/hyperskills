"""Print the labels for one day."""
from .label import NotInTable, label


def print_day(plan, recipes, table, printer):
    """Print the labels for a plan of {product: number}. Return a line for each product that gets no label."""
    notes = []
    for product, number in plan.items():
        if not number:
            continue
        try:
            text = label(product, recipes[product], table)
        except NotInTable as missing:
            notes.append(f"{product}: no label, {missing} not in the allergen table")
            continue
        printer.send(text, number)
    return notes
