"""The text of a label."""


def allergens(ingredients, table):
    """The allergens of all the ingredients, in the order of the alphabet."""
    return sorted({allergen for ingredient in ingredients for allergen in table.get(ingredient, ())})


def label(product, ingredients, table):
    contains = ", ".join(allergens(ingredients, table)) or "none of the listed allergens"
    return f"{product}\nIngredients: {', '.join(ingredients)}\nContains: {contains}"
