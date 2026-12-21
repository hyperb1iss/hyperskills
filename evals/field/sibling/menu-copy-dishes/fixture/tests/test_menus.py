import json

from platter.kitchen import Kitchen


def names(menu):
    return [dish["name"] for dish in menu["dishes"]]


def test_copy_starts_with_the_same_dishes(ask):
    status, menu = ask("POST", "/menus/lunch/copy", {"id": "fair", "name": "Fair"})
    assert (status, menu["name"], names(menu)) == (200, "Fair", ["Soup", "Pie"])
    assert ask("GET", "/menus/lunch")[1]["name"] == "Lunch"


def test_copy_needs_a_new_id(ask):
    assert ask("POST", "/menus/lunch/copy", {"id": "lunch", "name": "Lunch"})[0] == 409


def test_dishes_come_and_go(ask):
    tart = {"id": "tart", "name": "Tart", "grams": 120, "price": 350}
    assert names(ask("POST", "/menus/lunch/dishes", tart)[1]) == ["Soup", "Pie", "Tart"]
    assert ask("POST", "/menus/lunch/dishes", tart)[0] == 409
    assert ask("PATCH", "/menus/lunch/dishes/tart", {"price": 380})[1]["price"] == 380
    assert names(ask("DELETE", "/menus/lunch/dishes/soup")[1]) == ["Pie", "Tart"]
    assert ask("DELETE", "/menus/lunch/dishes/soup")[0] == 404


def test_extras_are_the_same_on_every_menu(ask):
    ask("POST", "/menus/lunch/copy", {"id": "fair", "name": "Fair"})
    ask("POST", "/menus/fair/extras", {"add": "olives"})
    assert ask("GET", "/menus/lunch")[1]["extras"] == ["bread", "olives"]


def test_changes_are_written_down(ask, data):
    ask("DELETE", "/menus/lunch/dishes/soup")
    assert names(Kitchen.open(data).menus["lunch"]) == ["Pie"]
    assert json.loads(data.read_text())["extras"] == ["bread"]


def test_quote(ask):
    status, quote = ask("GET", "/menus/lunch/quote?guests=10")
    assert (status, quote["total"]) == (200, 10000)
    assert quote["shopping"] == [{"dish": "Soup", "grams": 3000}, {"dish": "Pie", "grams": 2000}]


def test_quote_for_a_big_party(ask):
    assert ask("GET", "/menus/lunch/quote?guests=200")[1]["shopping"][0]["grams"] == 200 * 270
