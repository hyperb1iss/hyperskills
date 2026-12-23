import io
import unittest

from shop import feed, pages, purchasing
from shop.stock import Stock, units_left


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

    def test_a_parcel_shrinks_the_hold(self):
        stock = Stock({"kettle": 9})
        stock.reserve("kettle", "o1", 3)
        stock.ship("kettle", "o1", 2)
        self.assertEqual((stock.on_shelf["kettle"], stock.available("kettle")), (7, 6))
        stock.ship("kettle", "o1", 1)
        self.assertEqual((stock.on_shelf["kettle"], stock.available("kettle")), (6, 6))

    def test_purchasing_sees_back_orders(self):
        stock = Stock({"kettle": 4, "mug": 5})
        stock.reserve("kettle", "o1", 7)
        self.assertEqual(purchasing.back_orders(stock), {"kettle": 3})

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
        stock.reserve("kettle", "o1", 7)
        self.assertEqual(units_left(stock, "kettle"), 0)
        self.assertEqual(pages.stock_line(stock, "kettle"), "None left right now")
        out = io.StringIO()
        feed.write(stock, {"kettle": "31.00"}, out)
        self.assertEqual(out.getvalue().splitlines()[1], "kettle,31.00,0")
