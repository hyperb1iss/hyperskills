import sqlite3
import unittest
from unittest import mock

from portal.pages import router
from portal.router import Request


class StatusTest(unittest.TestCase):
    def test_ok_while_the_database_answers(self):
        with mock.patch("portal.data.query", return_value=[(1,)]):
            response = router.handle(Request("/status"))
        self.assertEqual((response.status, response.body), (200, "ok"))

    def test_503_when_it_does_not(self):
        with mock.patch("portal.data.query", side_effect=sqlite3.OperationalError("unable to open database file")):
            response = router.handle(Request("/status"))
        self.assertEqual((response.status, response.body), (503, "no database"))
