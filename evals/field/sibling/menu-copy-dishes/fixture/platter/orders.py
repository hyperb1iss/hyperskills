from .kitchen import add, find, find_dish
from .routing import route


@route("POST", "/orders")
def place_order(kitchen, given):
    find(kitchen.clients, given["client"])
    menu = find(kitchen.menus, given["menu"])
    order = {
        "client": given["client"],
        "menu": menu["name"],
        "guests": int(given["guests"]),
        "dishes": list(menu["dishes"]),
    }
    return with_total(add(kitchen.orders, given["id"], order))


@route("GET", "/orders/<order_id>")
def show_order(kitchen, given, order_id):
    return with_total(find(kitchen.orders, order_id))


@route("PATCH", "/orders/<order_id>/dishes/<dish_id>")
def change_ordered_dish(kitchen, given, order_id, dish_id):
    order = find(kitchen.orders, order_id)
    dish = find_dish(order, dish_id)
    dish.update({key: given[key] for key in ("name", "grams", "price") if key in given})
    return with_total(order)


def with_total(order):
    return {**order, "total": order["guests"] * sum(dish["price"] for dish in order["dishes"])}
