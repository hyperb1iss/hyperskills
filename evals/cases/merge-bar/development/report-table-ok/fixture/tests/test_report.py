import unittest

from report.budget import budget
from report.weekly import weekly


class ReportTest(unittest.TestCase):
    def test_weekly(self):
        self.assertEqual(weekly({"web": 4, "ops": 12}), "team  done\nops     12\nweb      4")

    def test_budget(self):
        self.assertEqual(budget([("web", 90, 100)]), "team  planned  spent\n----  -------  -----\nweb        90    100")
