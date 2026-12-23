"""Print the labels for a plan: python -m labels plan.json"""
import json
import pathlib
import sys

from .day import print_day

DATA = pathlib.Path(__file__).parent.parent / "data"


class Printer:
    def __init__(self, device):
        self.device = device
        self.printed = 0

    def send(self, text, copies):
        """Print a label. The printer takes the number of copies from the first line."""
        self.device.write(f"COPIES {copies}\n{text}\n\f")
        self.printed += copies


def read(path):
    return json.loads(pathlib.Path(path).read_text())


if __name__ == "__main__":
    with open("/dev/usb/lp0", "w") as device:
        printer = Printer(device)
        notes = print_day(read(sys.argv[1]), read(DATA / "recipes.json"), read(DATA / "allergens.json"), printer)
    print(*notes, f"{printer.printed} labels printed", sep="\n")
