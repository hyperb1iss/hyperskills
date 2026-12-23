import unittest
from unittest import mock

from portal.pages import router
from portal.router import Request


class PagesTest(unittest.TestCase):
    def test_home_greets_the_user(self):
        self.assertEqual(router.handle(Request("/", "ana")).body, "Hello ana")

    def test_invoices_are_the_users_own(self):
        with mock.patch("portal.data.query", return_value=[("INV-1", 1200)]) as query:
            self.assertEqual(router.handle(Request("/invoices", "ana")).body, [("INV-1", 1200)])
        self.assertEqual(query.call_args.args[1:], ("ana",))

    def test_an_unknown_path(self):
        self.assertEqual(router.handle(Request("/nope", "ana")).status, 404)
