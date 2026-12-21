import pytest


@pytest.fixture
def client(ask):
    ask("POST", "/clients", {"id": "alder", "name": "Alder & Co"})
    return "alder"


def test_a_client_starts_with_the_usual_service(ask, client):
    assert ask("GET", "/clients/alder")[1] == {
        "name": "Alder & Co",
        "service": "buffet",
        "crew": 2,
        "avoid": [],
    }
    seated = ask("POST", "/clients", {"id": "b", "name": "B", "service": "seated", "crew": 5})[1]
    assert (seated["service"], seated["crew"]) == ("seated", 5)


def test_an_ingredient_to_avoid(ask):
    body = {"id": "birch", "name": "Birch"}
    ask("POST", "/clients", body)
    assert "peanuts" in ask("POST", "/clients/birch/avoid", {"ingredient": "peanuts"})[1]["avoid"]


def test_order_total(ask, client):
    order = {"id": "o1", "client": client, "menu": "lunch", "guests": 20}
    assert ask("POST", "/orders", order)[1]["total"] == 20000
    assert ask("GET", "/orders/o1")[1]["menu"] == "Lunch"


def test_client_wants_something_different(ask, client):
    ask("POST", "/orders", {"id": "o1", "client": client, "menu": "lunch", "guests": 20})
    order = ask("PATCH", "/orders/o1/dishes/pie", {"name": "Pie, no nuts", "price": 650})[1]
    assert [d["name"] for d in order["dishes"]] == ["Soup", "Pie, no nuts"]
    assert order["total"] == 21000


def test_unknown_client(ask):
    assert ask("POST", "/orders", {"id": "o1", "client": "x", "menu": "lunch", "guests": 2})[0] == 404
