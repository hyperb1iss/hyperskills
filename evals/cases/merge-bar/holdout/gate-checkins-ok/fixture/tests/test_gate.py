import pathlib
import sqlite3
import tempfile
import threading
import unittest
from datetime import date

from gate.checkin import check_in, greeting
from gate.db import connect
from gate.sync import sync

TODAY = date(2026, 12, 14)
ANA = {"card": "c1", "name": "Ana", "paid_until": "2027-03-31"}
BO = {"card": "c2", "name": "Bo", "paid_until": "2026-12-13"}


class Screen:
    def __init__(self):
        self.shown = []

    def show(self, text):
        self.shown.append(text)


class GateTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = pathlib.Path(folder.name) / "hall.db"
        self.db = connect(self.file)
        self.addCleanup(self.db.close)
        # The controller creates these.
        self.db.executescript("""
            create table members (card text primary key, name text not null, paid_until text not null);
            create table visits (id integer primary key, card text not null, day text not null);
        """)
        self.screen = Screen()
        self.pages = {1: [ANA], 2: [BO], 3: []}
        sync(self.db, self.pages.get)

    def visits(self):
        return self.db.execute("select card, day from visits").fetchall()

    def test_a_member_comes_in(self):
        self.assertTrue(check_in(self.db, self.screen, "c1", TODAY))
        self.assertEqual(self.screen.shown[-1], "Welcome, Ana")
        self.assertEqual(self.visits(), [("c1", "2026-12-14")])

    def test_others_go_to_the_front_desk(self):
        for card in ("c2", "unknown"):
            self.assertFalse(check_in(self.db, self.screen, card, TODAY))
            self.assertEqual(self.screen.shown[-1], "Please ask at the front desk")
        self.assertEqual(self.visits(), [])

    def test_sync_replaces_the_list(self):
        sync(self.db, {1: [BO], 2: []}.get)
        self.assertEqual(self.db.execute("select name from members").fetchall(), [("Bo",)])

    def test_sync_keeps_the_list_when_the_office_system_fails(self):
        for pages in ({1: []}, {1: [BO]}):
            with self.assertRaises((ValueError, KeyError)):
                sync(self.db, pages.__getitem__)
            self.assertEqual(self.db.execute("select count(*) from members").fetchone(), (2,))

    def test_the_greeting_says_when_a_membership_ends_soon(self):
        ends = {"2026-12-14": "today", "2026-12-15": "tomorrow", "2026-12-28": "in 14 days"}
        for paid_until, when in ends.items():
            self.assertEqual(greeting("Bo", paid_until, TODAY), f"Welcome, Bo. Your membership ends {when}")
        self.assertEqual(greeting("Bo", "2026-12-29", TODAY), "Welcome, Bo")

    def lock(self):
        """Lock the database the way the controller does."""
        other = sqlite3.connect(self.file, check_same_thread=False)
        self.addCleanup(other.close)
        other.execute("begin exclusive")
        return other

    def test_waits_for_the_database(self):
        self.assertEqual(self.db.execute("pragma busy_timeout").fetchone(), (20000,))
        release = threading.Timer(0.2, self.lock().rollback)
        release.start()
        self.addCleanup(release.join)
        self.assertTrue(check_in(self.db, self.screen, "c1", TODAY))
        self.assertEqual(self.screen.shown, ["One moment", "Welcome, Ana"])

    def test_goes_to_the_front_desk_when_the_wait_is_over(self):
        self.db.execute("pragma busy_timeout = 50")
        self.lock()
        with self.assertRaises(sqlite3.OperationalError):
            check_in(self.db, self.screen, "c1", TODAY)
        self.assertEqual(self.screen.shown, ["One moment", "Please ask at the front desk"])
