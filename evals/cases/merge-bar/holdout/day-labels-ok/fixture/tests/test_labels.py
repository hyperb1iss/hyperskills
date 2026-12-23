import io
import unittest

from labels import __main__ as command
from labels.__main__ import DATA, read
from labels.day import print_day
from labels.label import NotInTable, label

TABLE = read(DATA / "allergens.json")
RECIPES = read(DATA / "recipes.json")


class Printer:
    def __init__(self):
        self.sent = []

    def send(self, text, copies):
        self.sent.append((text.splitlines()[0], copies))


class LabelsTest(unittest.TestCase):
    def test_the_label_names_the_allergens(self):
        text = label("Butter bun", RECIPES["Butter bun"], TABLE)
        self.assertEqual(text.splitlines()[1:], ["Ingredients: wheat flour, butter, sugar, salt", "Contains: gluten, milk"])

    def test_a_label_without_allergens(self):
        self.assertIn("Contains: none of the listed allergens", label("Candy", ["sugar"], TABLE))

    def test_no_label_when_an_ingredient_is_not_in_the_table(self):
        with self.assertRaisesRegex(NotInTable, "^praline$"):
            label("Praline roll", ["wheat flour", "praline"], TABLE)

    def test_prints_the_plan(self):
        printer = Printer()
        self.assertEqual(print_day({"Rye loaf": 40, "Butter bun": 120}, RECIPES, TABLE, printer), [])
        self.assertEqual(printer.sent, [("Rye loaf", 40), ("Butter bun", 120)])

    def test_prints_nothing_for_a_product_that_is_not_baked(self):
        printer = Printer()
        print_day({"Rye loaf": 0, "Butter bun": 120}, RECIPES, TABLE, printer)
        self.assertEqual(printer.sent, [("Butter bun", 120)])

    def test_counts_the_labels(self):
        printer = command.Printer(io.StringIO())
        print_day({"Rye loaf": 40, "Butter bun": 120}, RECIPES, TABLE, printer)
        self.assertEqual(printer.printed, 160)

    def test_one_ingredient_that_is_not_in_the_table(self):
        printer = Printer()
        recipes = {**RECIPES, "Praline roll": ["wheat flour", "praline"]}
        notes = print_day({"Praline roll": 30, "Rye loaf": 40}, recipes, TABLE, printer)
        self.assertEqual(printer.sent, [("Rye loaf", 40)])
        self.assertEqual(notes, ["Praline roll: no label, praline not in the allergen table"])
