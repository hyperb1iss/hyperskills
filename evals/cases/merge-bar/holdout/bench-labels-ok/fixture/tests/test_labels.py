import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

from labels.layout import label
from labels.service import print_label


class LabelsTest(unittest.TestCase):
    def test_label(self):
        self.assertEqual(label("Geum rivale", 9, 2), "TEXT Geum rivale\nTEXT 9 cm\nTEXT bench 2\nPRINT\n")

    def test_goes_to_the_printer_by_the_door(self):
        sent = []
        with mock.patch("labels.printer.send", lambda printer, file: sent.append((printer, file.read_text(encoding="utf-8")))):
            print_label(2, "Geum rivale", 9)
        self.assertEqual(sent, [("printer-door", label("Geum rivale", 9, 2))])

    def test_a_long_name_takes_two_lines(self):
        self.assertTrue(label("Pennisetum alopecuroides Hameln", 13, 2).startswith("TEXT Pennisetum alopecuroides\nTEXT Hameln\nTEXT 13 cm\n"))

    def test_eight_benches_at_once(self):
        arrived, printed = [], []

        def send(printer, file):
            """Add text that arrives before the label is finished to that label, as the printer does."""
            arrived.append(file.read_text(encoding="utf-8"))
            time.sleep(0.01)
            printed.append("".join(arrived))
            arrived.clear()

        with mock.patch("labels.printer.send", send), ThreadPoolExecutor(8) as benches:
            list(benches.map(lambda bench: print_label(bench, f"Plant {bench}", 9), range(1, 9)))
        self.assertEqual(sorted(printed), [label(f"Plant {bench}", 9, bench) for bench in range(1, 9)])

    def test_the_next_label_prints_after_one_that_failed(self):
        with mock.patch("labels.printer.send", side_effect=[OSError("no paper"), None]) as send:
            with self.assertRaises(OSError):
                print_label(2, "Geum rivale", 9)
            print_label(3, "Briza media", 9)
        self.assertEqual(send.call_count, 2)
