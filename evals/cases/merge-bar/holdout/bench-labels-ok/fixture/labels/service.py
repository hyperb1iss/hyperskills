"""Print labels for the potting benches."""
import pathlib
import tempfile
import threading

from . import layout, printer

PRINTER = "printer-door"

# The printer handles one connection at a time and has no queue (docs/mixed-labels.md).
ONE_AT_A_TIME = threading.Lock()


def print_label(bench, plant, pot):
    """Print a label for a bench. Waits for the labels of other benches, and returns when this one is out."""
    with tempfile.TemporaryDirectory() as folder:
        file = pathlib.Path(folder) / "label.txt"
        file.write_text(layout.label(plant, pot, bench), encoding="utf-8")
        with ONE_AT_A_TIME:
            printer.send(PRINTER, file)
