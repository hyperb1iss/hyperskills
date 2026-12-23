import smtplib
import unittest
from unittest import mock

from notices import channels, settings
from notices.send import send

ANA = {"name": "Ana", "email": "ana@example.org"}
BO = {"name": "Bo", "email": "bo@example.org"}
NOTICE = {"title": "Water off", "text": "Tuesday 9 to 11."}


class Board(channels.Channel):
    """A channel for these tests that reaches everyone but Bo."""

    def deliver(self, notice, residents):
        return [resident for resident in residents if resident["name"] == "Bo"]


class SendTest(unittest.TestCase):
    def test_emails_every_resident(self):
        with mock.patch("notices.mail.post") as post:
            send(NOTICE, [ANA, BO])
        post.assert_has_calls([
            mock.call("ana@example.org", "Water off", "Dear Ana,\n\nTuesday 9 to 11."),
            mock.call("bo@example.org", "Water off", "Dear Bo,\n\nTuesday 9 to 11."),
        ])

    def test_a_refused_address_does_not_stop_the_rest(self):
        refused = smtplib.SMTPRecipientsRefused({})
        with mock.patch("notices.mail.post", side_effect=[refused, None]) as post:
            self.assertEqual([missed for channel, missed in send(NOTICE, [ANA, BO])], [[ANA]])
        self.assertEqual(post.call_count, 2)

    def test_sends_on_every_channel_in_settings(self):
        paths = ["notices.channels:Email", "tests.test_send:Board"]
        with mock.patch("notices.mail.post"), mock.patch.object(settings, "CHANNELS", paths):
            self.assertEqual([missed for channel, missed in send(NOTICE, [ANA, BO])], [[], [BO]])

    def test_refuses_a_class_that_is_not_a_channel(self):
        with self.assertRaises(TypeError):
            channels.load(["unittest:TestCase"])
