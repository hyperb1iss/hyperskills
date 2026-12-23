import unittest

from mailer.worker import run


class Queue:
    def __init__(self, count):
        self.jobs = [{"to": f"u{n}", "template": "Hi $name", "values": {"name": str(n)}} for n in range(count)]

    def pop(self):
        return self.jobs.pop(0) if self.jobs else None


class WorkerTest(unittest.TestCase):
    def test_sends_everything(self):
        out = []
        run(Queue(3), lambda to, text: out.append((to, text)))
        self.assertEqual(out[2], ("u2", "Hi 2"))

    def test_stops_after_the_limit_and_leaves_the_rest(self):
        queue = Queue(5)
        self.assertEqual(run(queue, lambda to, text: None, max_jobs=2), 2)
        self.assertEqual(len(queue.jobs), 3)
