import unittest

from artifacts.upload import UploadFailed, upload


class Client:
    def __init__(self, *answers):
        self.answers = list(answers)

    def put(self, name, data):
        return self.answers.pop(0)


class UploadTest(unittest.TestCase):
    def test_returns_the_address(self):
        self.assertEqual(upload(Client((200, "store/a")), "a", b""), "store/a")

    def test_raises(self):
        with self.assertRaises(UploadFailed):
            upload(Client(*[(500, "internal")] * 9), "a", b"", sleep=lambda s: None)

    def test_tries_again_after_a_server_error(self):
        waits = []
        self.assertEqual(upload(Client((500, "internal"), (200, "store/a")), "a", b"", sleep=waits.append), "store/a")
        self.assertEqual(waits, [2])

    def test_does_not_repeat_a_refused_upload(self):
        with self.assertRaises(UploadFailed):
            upload(Client((403, "no")), "a", b"", sleep=lambda s: None)
