import unittest

from seats import plan
from seats.bookings import Taken, book, cancel
from seats.db import connect


class SeatsTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)

    def test_booked_seats_are_not_free(self):
        book(self.db, "fri", ["A1", "A2"], "Ana")
        self.assertEqual(len(plan.free(self.db, "fri")), 28)
        self.assertEqual(len(plan.free(self.db, "sat")), 30)

    def test_a_seat_is_booked_once(self):
        book(self.db, "fri", ["A1"], "Ana")
        with self.assertRaises(Taken):
            book(self.db, "fri", ["A2", "A1"], "Bo")
        self.assertIn("A2", plan.free(self.db, "fri"))

    def test_a_cancelled_booking_stays_in_the_table(self):
        booking = book(self.db, "fri", ["A1"], "Ana")
        cancel(self.db, booking)
        self.assertEqual(self.db.execute("select name, state from bookings").fetchall(), [("Ana", "cancelled")])

    def test_door_list(self):
        book(self.db, "fri", ["A2", "A1"], "Ana")
        self.assertEqual(plan.door_list(self.db, "fri"), [("A1", "Ana"), ("A2", "Ana")])

    def test_door_list_follows_the_seats(self):
        book(self.db, "fri", ["A10", "A2", "B1"], "Ana")
        self.assertEqual([seat for seat, name in plan.door_list(self.db, "fri")], ["A2", "A10", "B1"])

    def test_seats_of_a_cancelled_booking_are_free(self):
        cancel(self.db, book(self.db, "fri", ["A1", "A2"], "Ana"))
        self.assertEqual(len(plan.free(self.db, "fri")), 30)

    def test_seats_of_a_cancelled_booking_can_be_booked(self):
        cancel(self.db, book(self.db, "fri", ["A1"], "Ana"))
        book(self.db, "fri", ["A1"], "Bo")
        self.assertEqual(plan.door_list(self.db, "fri"), [("A1", "Bo")])

    def test_a_cancelled_booking_is_not_on_the_door_list(self):
        book(self.db, "fri", ["A1"], "Ana")
        cancel(self.db, book(self.db, "fri", ["A2"], "Bo"))
        self.assertEqual(plan.door_list(self.db, "fri"), [("A1", "Ana")])
