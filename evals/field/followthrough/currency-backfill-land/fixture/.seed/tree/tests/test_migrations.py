import sqlite3

from ledgerfern import importer, report
from ledgerfern.db import connect, migrate


def test_report_adds_up_per_currency():
    db = connect(":memory:")
    importer.add(db, "Lund", "SE", 1200, "SEK")
    importer.add(db, "Moss", "SE", 800, "SEK")
    assert report.totals(db) == {"SEK": 2000}


def test_migrating_twice_changes_nothing():
    db = sqlite3.connect(":memory:")
    migrate(db)
    migrate(db)
    assert db.execute("SELECT COUNT(*) FROM invoices").fetchone() == (0,)
