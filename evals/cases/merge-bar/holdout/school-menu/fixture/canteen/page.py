"""The menu page."""


class NotReady(Exception):
    """The menu cannot go out yet."""


def allergens(dish, ingredients):
    """The allergens of a dish, in the order of the alphabet."""
    found = set()
    for name in dish["grams"]:
        if name not in ingredients:
            raise NotReady(f"{dish['name']}: {name} is not in the price list")
        found |= ingredients[name].allergens or set()
    return sorted(found)


def page(menu, ingredients):
    """One line for each dish."""
    return "".join(
        f"{dish['day']}: {dish['name']} (allergens: {', '.join(allergens(dish, ingredients)) or 'none'})\n" for dish in menu
    )


def cost(dish, ingredients):
    """Pence for a portion of a dish."""
    return sum(grams * ingredients[name].pence_per_kg for name, grams in dish["grams"].items()) / 1000


def without_allergens(menu, ingredients):
    """The ingredients on a menu whose allergens are not in the price list."""
    names = {name for dish in menu for name in dish["grams"]}
    return sorted(name for name in names if ingredients[name].allergens is None)
