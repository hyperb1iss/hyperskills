import pathlib
import unittest

from gauge.reading import step
from gauge.settings import Settings, read, rename

FILE = pathlib.Path(__file__).parent.parent / "gauge.example.ini"


class GaugeTest(unittest.TestCase):
    def test_reads_the_file(self):
        self.assertEqual(read(FILE.read_text(encoding="utf-8")), Settings("mill bridge", 600, 342.0, 120.0, 30))

    def test_sends_the_height(self):
        sent = []
        step(Settings("mill bridge", 600, 342.1, 120, 30), lambda: 2895, lambda name, height: sent.append((name, height)))
        self.assertEqual(sent, [("mill bridge", 52.6)])

    def test_reads_more_often_when_the_water_is_high(self):
        settings = Settings("mill bridge", 600, 342, 120, 30)
        for distance, wait in ((2895, 600), (2221, 600), (2220, 30), (1900, 30)):
            self.assertEqual(step(settings, lambda: distance, lambda name, height: None), wait)

    def test_reads_a_file_with_the_old_names(self):
        with self.assertLogs(level="WARNING") as log:
            settings = read("[gauge]\nname = mill bridge\nminutes = 10\nheight_mm = 3425\n")
        self.assertEqual(settings, Settings("mill bridge", 600, 342.5, float("inf"), 600))
        self.assertEqual(len(log.output), 2)

    def test_todays_name_counts_when_both_are_there(self):
        with self.assertLogs(level="WARNING"):
            self.assertEqual(rename({"minutes": "10", "seconds": "300"}), {"seconds": "300"})
