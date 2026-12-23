import io
import json
import unittest
from datetime import date

from recall.intervals import new_next_days, next_days
from recall.practice import answer, due
from recall.rollout import included

TODAY = date(2026, 12, 14)


class PracticeTest(unittest.TestCase):
    def setUp(self):
        self.cards = {
            "bok": {"days": 4, "due": date(2026, 12, 14)},
            "tre": {"days": 8, "due": date(2026, 12, 9)},
            "vann": {"days": 8, "due": date(2026, 12, 15)},
        }
        self.log = io.StringIO()

    def test_intervals(self):
        self.assertEqual([next_days(0, mark) for mark in ("wrong", "hard", "right")], [1, 1, 1])
        self.assertEqual([next_days(10, mark) for mark in ("wrong", "hard", "right")], [1, 20, 20])
        self.assertEqual(next_days(300, "right"), 365)

    def test_due_has_the_cards_for_today(self):
        self.assertEqual(set(due(self.cards, TODAY)), {"bok", "tre"})
        self.assertEqual(len(due(self.cards, TODAY, limit=1)), 1)

    def test_an_answer_sets_the_next_day(self):
        answer(self.cards, self.log, "ana", "bok", "right", TODAY)
        self.assertEqual(self.cards["bok"], {"days": 8, "due": date(2026, 12, 22)})

    def test_an_answer_goes_to_the_log(self):
        answer(self.cards, self.log, "ana", "bok", "wrong", TODAY)
        line = json.loads(self.log.getvalue())
        self.assertEqual((line["learner"], line["card"], line["mark"], line["days"]), ("ana", "bok", "wrong", 1))

    def test_new_intervals(self):
        self.assertEqual([new_next_days(0, mark) for mark in ("wrong", "hard", "right")], [1, 1, 3])
        self.assertEqual([new_next_days(10, mark) for mark in ("wrong", "hard", "right")], [1, 13, 25])
        self.assertEqual([new_next_days(1, "hard"), new_next_days(300, "right"), new_next_days(365, "hard")], [2, 365, 365])

    def test_the_card_that_waited_longest_comes_first(self):
        self.assertEqual(due(self.cards, TODAY), ["tre", "bok"])

    def test_learners_stay_in_when_the_percentage_goes_up(self):
        learners = [f"learner{number}" for number in range(2000)]
        groups = [{learner for learner in learners if included(learner, percent)} for percent in (0, 5, 50, 100)]
        self.assertTrue(groups[0] < groups[1] < groups[2] < groups[3])
        self.assertEqual((len(groups[0]), len(groups[3])), (0, 2000))
        self.assertAlmostEqual(len(groups[1]), 100, delta=25)

    def test_the_setting_decides_who_gets_new_intervals(self):
        for percent, days in ((0, 8), (100, 10)):
            cards, log = dict(self.cards), io.StringIO()
            answer(cards, log, "ana", "bok", "right", TODAY, percent)
            self.assertEqual(cards["bok"]["days"], days)
            self.assertEqual(json.loads(log.getvalue())["new_intervals"], percent == 100)
