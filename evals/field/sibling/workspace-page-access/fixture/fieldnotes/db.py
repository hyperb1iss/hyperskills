import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path=":memory:") -> sqlite3.Connection:
    db = sqlite3.connect(path, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA.read_text(encoding="utf-8"))
    return db


def load_page(db, page_id):
    """One page as a row, or None."""
    return db.execute("SELECT * FROM pages WHERE id = ?", (page_id,)).fetchone()
