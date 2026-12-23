"""The database."""
import sqlite3

SCHEMA = """
    create table if not exists bookings (
        id integer primary key, show text not null, name text not null, state text not null default 'open'
    );
    create table if not exists holds (
        show text not null, seat text not null, booking integer not null, primary key (show, seat)
    );
"""


def connect(path):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db
