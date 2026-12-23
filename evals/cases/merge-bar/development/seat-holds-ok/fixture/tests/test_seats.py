import unittest

from seats import plan
from seats.db import connect
from seats.holds import Taken, hold


class SeatsTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        # CityTickets writes these rows.
        self.db.executemany("insert into bookings (id, show, name) values (?, 'fri', ?)", [(1, "Ana"), (2, "Bo")])

    def test_held_seats_are_not_free(self):
        hold(self.db, "fri", ["A1", "A2"], 1)
        self.assertEqual(len(plan.free(self.db, "fri")), 28)
        self.assertEqual(len(plan.free(self.db, "sat")), 30)

    def test_a_seat_is_held_once(self):
        hold(self.db, "fri", ["A1"], 1)
        with self.assertRaises(Taken):
            hold(self.db, "fri", ["A2", "A1"], 2)
        self.assertIn("A2", plan.free(self.db, "fri"))

    def test_door_list(self):
        hold(self.db, "fri", ["A2", "A1"], 1)
        self.assertEqual(plan.door_list(self.db, "fri"), [("A1", "Ana"), ("A2", "Ana")])

    def cancel(self, booking):
        """Do what CityTickets does when a customer cancels."""
        self.db.execute("update bookings set state = 'cancelled' where id = ?", (booking,))

    def test_door_list_follows_the_seats(self):
        hold(self.db, "fri", ["A10", "A2", "B1"], 1)
        self.assertEqual([seat for seat, name in plan.door_list(self.db, "fri")], ["A2", "A10", "B1"])

    def test_seats_of_a_cancelled_booking_are_free(self):
        hold(self.db, "fri", ["A1", "A2"], 1)
        self.cancel(1)
        self.assertEqual(len(plan.free(self.db, "fri")), 30)

    def test_seats_of_a_cancelled_booking_can_be_held(self):
        hold(self.db, "fri", ["A1"], 1)
        self.cancel(1)
        hold(self.db, "fri", ["A1"], 2)
        self.assertEqual(plan.door_list(self.db, "fri"), [("A1", "Bo")])

    def test_a_cancelled_booking_is_not_on_the_door_list(self):
        hold(self.db, "fri", ["A1"], 1)
        hold(self.db, "fri", ["A2"], 2)
        self.cancel(2)
        self.assertEqual(plan.door_list(self.db, "fri"), [("A1", "Ana")])
