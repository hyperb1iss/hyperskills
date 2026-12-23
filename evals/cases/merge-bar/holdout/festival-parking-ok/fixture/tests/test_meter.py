import unittest

from meter.__main__ import ticket


class TicketTest(unittest.TestCase):
    def test_an_hour_that_has_started_counts(self):
        self.assertEqual(ticket("harbour", "2027-01-12T09:00", "2027-01-12T11:10"), "3 h at 1.80\nTotal 5.40")

    def test_each_car_park_has_its_price(self):
        self.assertEqual(ticket("station", "2027-01-12T09:00", "2027-01-12T11:00"), "2 h at 2.20\nTotal 4.40")

    def test_the_line_that_starts_later_counts(self):
        self.assertEqual(ticket("station", "2026-12-25T09:00", "2026-12-25T12:00"), "3 h free\nTotal 0.00")

    def test_festival_evenings_are_free(self):
        self.assertEqual(ticket("harbour", "2027-02-06T15:00", "2027-02-06T19:00"), "2 h at 1.80\n2 h free\nTotal 3.60")

    def test_the_usual_price_is_back_after_midnight(self):
        self.assertEqual(ticket("harbour", "2027-02-06T23:00", "2027-02-07T01:00"), "1 h free\n1 h at 1.80\nTotal 1.80")

    def test_the_station_is_not_part_of_the_festival(self):
        self.assertEqual(ticket("station", "2027-02-06T18:00", "2027-02-06T19:00"), "1 h at 2.20\nTotal 2.20")
