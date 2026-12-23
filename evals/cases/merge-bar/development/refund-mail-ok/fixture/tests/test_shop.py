import unittest

from shop.cart import total_line
from shop.refunds import bank_line, refund_mail


class ShopTest(unittest.TestCase):
    def test_cart_total(self):
        self.assertEqual(total_line({"currency": "USD", "items": [{"cents": 123400}, {"cents": 56}]}), "Total: $1,234.56")

    def test_refund_mail(self):
        text = refund_mail({"id": 7, "name": "Ana", "currency": "EUR"}, 123456)
        self.assertIn("refunded €1,234.56 for order 7", text)

    def test_bank_line(self):
        self.assertEqual(bank_line({"id": 7, "currency": "EUR"}, 123456), "7;EUR;1234,56")
