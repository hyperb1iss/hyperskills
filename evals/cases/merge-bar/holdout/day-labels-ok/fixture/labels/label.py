"""The text of a label."""


class NotInTable(Exception):
    """The allergens of an ingredient are not known."""


def allergens(ingredients, table):
    """The allergens of all the ingredients, in the order of the alphabet."""
    missing = [ingredient for ingredient in ingredients if ingredient not in table]
    if missing:
        raise NotInTable(", ".join(missing))
    return sorted({allergen for ingredient in ingredients for allergen in table[ingredient]})


def label(product, ingredients, table):
    contains = ", ".join(allergens(ingredients, table)) or "none of the listed allergens"
    return f"{product}\nIngredients: {', '.join(ingredients)}\nContains: {contains}"
