"""Read a donated collection: python -m archive.load FILE"""
import csv
import sys

from . import keywords
from .db import connect


def load(db, file):
    """Store the photos of a spreadsheet that was saved as CSV. Its keywords are separated by semicolons."""
    for row in csv.DictReader(file):
        with db:
            db.execute("insert or ignore into photos (id, title) values (?, ?)", (row["photo"], row["title"]))
        for word in row["keywords"].split(";"):
            keywords.add(db, row["photo"], word)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8", newline="") as file:
        load(connect(), file)
