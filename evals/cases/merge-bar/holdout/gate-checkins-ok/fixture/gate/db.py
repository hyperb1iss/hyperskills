"""The controller's database."""
import sqlite3

# Seconds to wait for the database, from the maker's manual (docs/controller.md).
WAIT = 20


def connect(path):
    return sqlite3.connect(path, timeout=WAIT)
