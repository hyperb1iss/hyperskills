import unittest

from shop.cart import total_line
from shop.refunds import format_amount, refund_mail


class ShopTest(unittest.TestCase):
    def test_cart_total(self):
        self.assertEqual(total_line({"currency": "USD", "items": [{"cents": 123400}, {"cents": 56}]}), "Total: $1,234.56")

    def test_refund_mail(self):
        text = refund_mail({"id": 7, "name": "Ana", "currency": "EUR"}, 123456)
        self.assertIn("refunded €1,234.56 for order 7", text)

    def test_format_amount(self):
        self.assertEqual(format_amount(5, "GBP"), "£0.05")
        self.assertEqual(format_amount(-250, "USD"), "-$2.50")
