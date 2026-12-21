"""Open a database and bring it up to date."""
import pathlib
import sqlite3

MIGRATIONS = pathlib.Path(__file__).resolve().parent.parent / "migrations"


def migrate(db, upto=None):
    db.execute("CREATE TABLE IF NOT EXISTS applied (name TEXT PRIMARY KEY)")
    done = {name for (name,) in db.execute("SELECT name FROM applied")}
    for file in sorted(MIGRATIONS.glob("*.sql")):
        if upto and file.name[:4] > upto:
            break
        if file.name not in done:
            db.executescript(file.read_text())
            db.execute("INSERT INTO applied VALUES (?)", (file.name,))
    db.commit()


def connect(path):
    db = sqlite3.connect(path)
    migrate(db)
    return db
