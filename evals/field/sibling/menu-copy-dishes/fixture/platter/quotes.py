from .kitchen import Problem, find
from .routing import route

BIG_PARTY = 100


@route("GET", "/menus/<menu_id>/quote")
def quote(kitchen, given, menu_id):
    """What a party would cost and what to buy for it."""
    guests = int(given.get("guests", 0))
    if guests < 1:
        raise Problem(422, "guests is required")
    dishes = find(kitchen.menus, menu_id)["dishes"]
    if guests > BIG_PARTY:
        for dish in dishes:
            dish["grams"] = round(dish["grams"] * 0.9)
    return {
        "guests": guests,
        "total": guests * sum(dish["price"] for dish in dishes),
        "shopping": [{"dish": dish["name"], "grams": guests * dish["grams"]} for dish in dishes],
    }
