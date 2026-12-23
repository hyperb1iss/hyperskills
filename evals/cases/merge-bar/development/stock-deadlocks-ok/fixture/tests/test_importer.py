import unittest

from stock.db import Database
from stock.importer import run


class ImporterTest(unittest.TestCase):
    def test_applies_moves(self):
        db = Database({"a": 5, "b": 0})
        self.assertEqual(run(db, [{"id": 1, "from": "a", "to": "b", "units": 3}]), {"applied": 1, "rejected": []})
        self.assertEqual((db.shelves["a"].units, db.shelves["b"].units), (2, 3))

    def test_reports_a_rejected_move(self):
        result = run(Database({"a": 1, "b": 0}), [{"id": 9, "from": "a", "to": "b", "units": 3}])
        self.assertEqual(result, {"applied": 0, "rejected": [(9, "shelf a holds 1")]})

    def test_opposite_moves_both_apply(self):
        db = Database({"a": 50, "b": 50})
        moves = [{"id": n, "from": "ab"[n % 2], "to": "ba"[n % 2], "units": 1} for n in range(40)]
        self.assertEqual(run(db, moves)["applied"], 40)
