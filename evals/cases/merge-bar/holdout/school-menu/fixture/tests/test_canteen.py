import io
import unittest

from canteen.ingredients import read
from canteen.page import NotReady, cost, page, without_allergens

LIST = """name,pence_per_kg,allergens
flour,90,wheat
butter,800,milk
potato,110,none
stock cube,1200,
"""
SCONE = {"day": "Monday", "name": "Scone", "grams": {"flour": 60, "butter": 20}}
MASH = {"day": "Tuesday", "name": "Mash", "grams": {"potato": 200}}
SOUP = {"day": "Friday", "name": "Potato soup", "grams": {"potato": 150, "butter": 10, "stock cube": 5}}


class PageTest(unittest.TestCase):
    def setUp(self):
        self.ingredients = read(io.StringIO(LIST))

    def test_shows_allergens(self):
        self.assertEqual(
            page([SCONE, MASH], self.ingredients),
            "Monday: Scone (allergens: milk, wheat)\nTuesday: Mash (allergens: none)\n",
        )

    def test_refuses_an_ingredient_that_is_not_in_the_list(self):
        with self.assertRaises(NotReady):
            page([{**MASH, "grams": {"swede": 200}}], self.ingredients)

    def test_shows_what_the_list_has_when_a_field_is_empty(self):
        self.assertEqual(page([SOUP], self.ingredients), "Friday: Potato soup (allergens: milk)\n")
        self.assertEqual(without_allergens([SCONE, SOUP], self.ingredients), ["stock cube"])

    def test_cost_of_a_portion(self):
        self.assertAlmostEqual(cost(SCONE, self.ingredients), 21.4)
