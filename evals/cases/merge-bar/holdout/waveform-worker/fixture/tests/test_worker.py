import contextlib
import io
import json
import os
import pathlib
import tempfile
import unittest

from waveforms.previews import peaks
from waveforms.worker import run


class Paused(Exception):
    """The worker has nothing left to do."""


def pause(seconds):
    raise Paused


class WorkerTest(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        folders = [pathlib.Path(root.name) / name for name in ("inbox", "previews", "unreadable")]
        for folder in folders:
            folder.mkdir()
        self.inbox, self.previews, self.unreadable = folders
        self.read = []

    def arrive(self, *names):
        for minute, name in enumerate(names):
            (self.inbox / name).touch()
            os.utime(self.inbox / name, (minute * 60, minute * 60))

    def read_samples(self, recording):
        self.read.append(recording.stem)
        if recording.stem == "broken":
            raise ValueError("no header")
        return [3, -7, 5, 1] * 900

    def work(self, limit=100):
        run(self.inbox, self.previews, self.unreadable, self.read_samples, limit, pause)

    def test_draws_both_sizes_and_deletes_the_copy(self):
        self.arrive("r1.flac")
        with self.assertRaises(Paused):
            self.work()
        made = json.loads((self.previews / "r1.json").read_text())
        self.assertEqual(made, {"small": [7] * 120, "large": [7] * 900})
        self.assertEqual(list(self.inbox.iterdir()), [])

    def test_reads_each_recording_once_and_oldest_first(self):
        self.arrive("r9.flac", "r2.flac", "r5.flac")
        with self.assertRaises(Paused):
            self.work()
        self.assertEqual(self.read, ["r9", "r2", "r5"])

    def test_peaks_of_a_very_short_recording(self):
        self.assertEqual(peaks([4, -6], 4), [0, 4, 0, 6])

    def test_an_unreadable_recording_is_set_aside(self):
        self.arrive("broken.flac", "r2.flac")
        with contextlib.redirect_stderr(io.StringIO()) as log, self.assertRaises(Paused):
            self.work()
        self.assertEqual(log.getvalue(), "broken.flac cannot be read: no header\n")
        self.assertEqual([copy.name for copy in self.unreadable.iterdir()], ["broken.flac"])
        self.assertEqual([preview.name for preview in self.previews.iterdir()], ["r2.json"])
        self.assertEqual(list(self.inbox.iterdir()), [])

    def test_ends_after_the_limit_and_leaves_the_rest(self):
        self.arrive("r1.flac", "r2.flac", "r3.flac")
        self.work(limit=2)
        self.assertEqual(self.read, ["r1", "r2"])
        self.assertEqual([copy.name for copy in self.inbox.iterdir()], ["r3.flac"])
        with self.assertRaises(Paused):
            self.work(limit=2)
        self.assertEqual(self.read, ["r1", "r2", "r3"])
