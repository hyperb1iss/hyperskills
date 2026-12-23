import unittest

from portal.pages import router
from portal.router import Request

NEED_A_USER = ["/", "/invoices", "/contacts", "/settings"]


class AccessTest(unittest.TestCase):
    def test_these_pages_need_a_user(self):
        for path in NEED_A_USER:
            with self.subTest(path):
                self.assertEqual(router.handle(Request(path)).status, 401)

    def test_login_is_open(self):
        self.assertEqual(router.handle(Request("/login")).status, 200)
