import io
import unittest

from shop import feed, pages
from shop.stock import NotEnough, Stock, units_left


class ShopTest(unittest.TestCase):
    def test_page_and_card_show_the_units_left(self):
        stock = Stock({"kettle": 9})
        stock.reserve("kettle", "o1", 2)
        self.assertEqual(pages.stock_line(stock, "kettle"), "7 left")
        self.assertEqual(pages.card(stock, "kettle", "Kettle", "31.00")["stock"], "7 left")

    def test_shipping_ends_the_hold(self):
        stock = Stock({"kettle": 9})
        stock.reserve("kettle", "o1", 2)
        stock.ship("kettle", "o1", 2)
        self.assertEqual(stock.available("kettle"), 7)

    def test_refuses_more_than_is_left(self):
        with self.assertRaises(NotEnough):
            Stock({"kettle": 1}).reserve("kettle", "o1", 2)

    def test_feed(self):
        out = io.StringIO()
        feed.write(Stock({"kettle": 9}), {"kettle": "31.00"}, out)
        self.assertEqual(out.getvalue().splitlines(), ["product,price,units", "kettle,31.00,9"])

    def test_a_few_left(self):
        self.assertEqual(pages.stock_line(Stock({"kettle": 6}), "kettle"), "6 left")
        self.assertEqual(pages.stock_line(Stock({"kettle": 5}), "kettle"), "Only 5 left")

    def test_none_left(self):
        self.assertEqual(pages.stock_line(Stock({"kettle": 0}), "kettle"), "None left right now")

    def test_a_count_below_zero_shows_as_none(self):
        stock = Stock({"kettle": 4})
        stock.held["kettle"]["o1"] = 7
        self.assertEqual(units_left(stock, "kettle"), 0)
        self.assertEqual(pages.stock_line(stock, "kettle"), "None left right now")
        out = io.StringIO()
        feed.write(stock, {"kettle": "31.00"}, out)
        self.assertEqual(out.getvalue().splitlines()[1], "kettle,31.00,0")
