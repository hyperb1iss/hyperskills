import unittest
from unittest import mock

from app import partners
from app.main import App
from app.outgoing import WAITS


class AppTest(unittest.TestCase):
    def setUp(self):
        patch = mock.patch("app.partners.post")
        self.post = patch.start()
        self.addCleanup(patch.stop)
        self.now, self.queued = 0, []
        self.app = App(":memory:", lambda path, body: self.queued.append(body["name"]), lambda: self.now)
        self.addCleanup(self.app.db.close)

    def test_an_order_queues_its_jobs_and_tells_partners(self):
        self.app.place("ana@example.org", 1250)
        self.post.assert_not_called()
        self.app.tick()
        self.assertEqual([call.args[0] for call in self.post.call_args_list], partners.URLS)
        self.assertEqual(self.queued, ["receipt", "stock"])

    def test_old_carts_go(self):
        self.app.db.execute("insert into carts (content, touched) values ('bread', 0), ('rolls', 86400)")
        self.now = 30 * 86400 + 1
        self.app.tick()
        self.assertEqual(self.app.db.execute("select content from carts").fetchall(), [("rolls",)])

    def test_an_event_keeps_its_id_when_it_is_tried_again(self):
        self.post.side_effect = [OSError("down"), None]
        self.app.outgoing.add("https://courier.example/orders", {"order": 1})
        for self.now in (0, 59, 60, 61):
            self.app.tick()
        first, second = [call.args[1] for call in self.post.call_args_list]
        self.assertEqual(first["id"], second["id"])

    def test_an_event_is_given_up_after_a_day(self):
        self.post.side_effect = OSError("down")
        self.app.outgoing.add("https://courier.example/orders", {"order": 1})
        for wait in [0, *WAITS, 86400]:
            self.now += wait
            self.app.tick()
        self.assertEqual(self.post.call_count, 8)
        self.assertEqual(self.app.db.execute("select state, error from outgoing").fetchall(), [("failed", "down")])
