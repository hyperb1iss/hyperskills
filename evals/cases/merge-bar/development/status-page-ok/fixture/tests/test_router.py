import unittest

from portal.router import Request, Response, Router


class RouterTest(unittest.TestCase):
    def setUp(self):
        self.router, self.calls = Router(), []

        def answer(request):
            self.calls.append(request.path)
            return Response(200)

        self.router.page("/plain")(answer)
        self.router.page("/open", public=True)(answer)

    def test_a_page_is_closed_unless_it_is_public(self):
        self.assertEqual(self.router.handle(Request("/plain")).status, 401)
        self.assertEqual(self.router.handle(Request("/open")).status, 200)
        self.assertEqual(self.calls, ["/open"])

    def test_a_signed_in_user_sees_both(self):
        self.assertEqual([self.router.handle(Request(path, "ana")).status for path in ("/plain", "/open")], [200, 200])
