"""Print labels for the potting benches."""
import pathlib
import tempfile
import threading

from . import layout, printer

FILE = pathlib.Path(tempfile.gettempdir()) / "label.txt"

# Two benches that print at the same moment can get each other's label.
ONE_AT_A_TIME = threading.Lock()


def print_label(bench, plant, pot):
    """Print a label for a bench. Waits for the labels of other benches, and returns when this one is out."""
    with ONE_AT_A_TIME:
        FILE.write_text(layout.label(plant, pot, bench), encoding="utf-8")
        printer.send(f"printer-{bench}", FILE)
