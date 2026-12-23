import sqlite3
import unittest
from decimal import Decimal
from unittest import mock

from market import items, settings, till
from market.backfill import backfill
from market.migrations import migrate
from market.seed import seed


class Card:
    def charge(self, pence):
        self.charged = pence


class MarketTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        migrate(self.db)

    def charged(self, *basket):
        card = Card()
        till.charge(card, self.db, basket)
        return card.charged

    def test_charges_the_basket(self):
        stool = items.add(self.db, "Stool", Decimal("42.50"))
        lamp = items.add(self.db, "Lamp", Decimal("18.00"))
        self.assertEqual(self.charged(stool, lamp), 6050)

    def test_charges_a_changed_price(self):
        stool = items.add(self.db, "Stool", Decimal("42.50"))
        items.change_price(self.db, stool, Decimal("40.00"))
        self.assertEqual(self.charged(stool), 4000)

    def test_seed(self):
        seed(self.db)
        self.assertEqual(self.db.execute("select count(*) from items").fetchone()[0], 3)

    def test_charges_the_exact_price_from_either_column(self):
        mug = items.add(self.db, "Mug", Decimal("1.15"))
        self.assertEqual(self.charged(mug), 115)
        with mock.patch.object(settings, "READ_PENCE", True):
            self.assertEqual(self.charged(mug), 115)

    def test_backfill_copies_prices_saved_without_pence(self):
        for number in range(1500):
            self.db.execute("insert into items (title, price) values (?, ?)", (f"Item {number}", 1.15))
        self.assertEqual(backfill(self.db, sleep=lambda seconds: None), 1500)
        self.assertEqual(backfill(self.db, sleep=lambda seconds: None), 0)
        with mock.patch.object(settings, "READ_PENCE", True):
            self.assertEqual(self.charged(1, 1500), 230)

    def test_backfill_corrects_a_price_changed_by_the_old_version(self):
        mug = items.add(self.db, "Mug", Decimal("1.15"))
        self.db.execute("update items set price = 2.30 where id = ?", (mug,))
        self.assertEqual(backfill(self.db, sleep=lambda seconds: None), 1)
        with mock.patch.object(settings, "READ_PENCE", True):
            self.assertEqual(self.charged(mug), 230)
