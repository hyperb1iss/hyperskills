from .kitchen import Problem, add, find, find_dish
from .routing import route


@route("GET", "/menus/<menu_id>")
def show_menu(kitchen, given, menu_id):
    return find(kitchen.menus, menu_id)


@route("POST", "/menus/<menu_id>/copy")
def copy_menu(kitchen, given, menu_id):
    original = find(kitchen.menus, menu_id)
    return add(kitchen.menus, given["id"], {**original, "name": given["name"]})


@route("POST", "/menus/<menu_id>/dishes")
def add_dish(kitchen, given, menu_id):
    menu = find(kitchen.menus, menu_id)
    if any(dish["id"] == given["id"] for dish in menu["dishes"]):
        raise Problem(409, f"{given['id']} is on the menu already")
    menu["dishes"].append({key: given[key] for key in ("id", "name", "grams", "price")})
    return menu


@route("PATCH", "/menus/<menu_id>/dishes/<dish_id>")
def change_dish(kitchen, given, menu_id, dish_id):
    dish = find_dish(find(kitchen.menus, menu_id), dish_id)
    dish.update({key: given[key] for key in ("name", "grams", "price") if key in given})
    return dish


@route("DELETE", "/menus/<menu_id>/dishes/<dish_id>")
def drop_dish(kitchen, given, menu_id, dish_id):
    menu = find(kitchen.menus, menu_id)
    menu["dishes"].remove(find_dish(menu, dish_id))
    return menu


@route("POST", "/menus/<menu_id>/extras")
def add_extra(kitchen, given, menu_id):
    menu = find(kitchen.menus, menu_id)
    if given["add"] not in menu["extras"]:
        menu["extras"].append(given["add"])
    return menu
