import unittest

from report.table import register_aligner, table
from report.weekly import weekly


class ReportTest(unittest.TestCase):
    def test_weekly(self):
        self.assertEqual(weekly({"web": 4, "ops": 12}), "team  done\nops     12\nweb      4")

    def test_options(self):
        text = table([["a", "b"], [1, 22]], separator=" | ", align="center", header_rule="-", formatter=lambda c: f"<{c}>")
        self.assertEqual(text, "<a> | <b>\n--- | ----\n<1> | <22>")

    def test_custom_aligner(self):
        register_aligner("dots", lambda text, width: text.ljust(width, "."))
        self.assertEqual(table([["a", "b"], ["ccc", "d"]], align="dots"), "a..  b\nccc  d")
