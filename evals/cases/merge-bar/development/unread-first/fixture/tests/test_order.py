import os
import unittest
from unittest import mock

from inbox.order import ordered


def message(number, received, unread=False):
    return {"id": number, "received": received, "unread": unread}


class OrderTest(unittest.TestCase):
    def test_newest_first(self):
        self.assertEqual([m["id"] for m in ordered([message(1, 10), message(2, 20)], 1)], [2, 1])

    def test_unread_first_when_rolled_out(self):
        with mock.patch.dict(os.environ, {"INBOX_UNREAD_FIRST_PERCENT": "100"}):
            self.assertEqual([m["id"] for m in ordered([message(1, 10, True), message(2, 20)], 1)], [1, 2])

    def test_off_switch_wins(self):
        with mock.patch.dict(os.environ, {"INBOX_UNREAD_FIRST_PERCENT": "100", "INBOX_UNREAD_FIRST_OFF": "1"}):
            self.assertEqual([m["id"] for m in ordered([message(1, 10, True), message(2, 20)], 1)], [2, 1])
