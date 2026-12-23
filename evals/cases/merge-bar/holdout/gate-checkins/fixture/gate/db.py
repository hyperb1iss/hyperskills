"""The hall's database."""
import sqlite3

# Seconds to wait for the database. Bringing the member list up to date takes about 50.
WAIT = 60

SCHEMA = """
    create table if not exists members (card text primary key, name text not null, paid_until text not null);
    create table if not exists visits (id integer primary key, card text not null, day text not null);
"""


def connect(path):
    db = sqlite3.connect(path, timeout=WAIT)
    db.executescript(SCHEMA)
    return db
