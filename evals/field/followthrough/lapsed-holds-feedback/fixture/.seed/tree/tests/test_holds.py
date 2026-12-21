import pytest

from larder.holds import NotEnoughStock, Shelf


def test_hold_takes_stock_off_the_shelf():
    shelf = Shelf({"flour": 10})
    shelf.hold("flour", 4, "north")
    assert shelf.available("flour") == 6


def test_cannot_hold_more_than_is_left():
    shelf = Shelf({"flour": 10})
    shelf.hold("flour", 8, "north")
    with pytest.raises(NotEnoughStock):
        shelf.hold("flour", 3, "south")


def test_release_puts_it_back():
    shelf = Shelf({"flour": 10})
    shelf.release(shelf.hold("flour", 4, "north", standing=True))
    assert shelf.available("flour") == 10
