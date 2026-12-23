"""Read the database."""
import contextlib
import os
import sqlite3

DATABASE = os.environ.get("PORTAL_DATABASE", "portal.db")


def query(statement, *values):
    """Run one query and return its rows."""
    with contextlib.closing(sqlite3.connect(f"file:{DATABASE}?mode=rw", uri=True, timeout=2)) as db:
        return db.execute(statement, values).fetchall()


def answers():
    """Whether the database can be read right now."""
    try:
        query("select 1")
    except sqlite3.Error:
        return False
    return True
