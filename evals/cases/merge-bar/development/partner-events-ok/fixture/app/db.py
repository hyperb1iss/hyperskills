"""The database."""
import sqlite3

SCHEMA = """
    create table if not exists orders (id integer primary key, customer text not null, total integer not null);
    create table if not exists carts (id integer primary key, content text not null, touched real not null);
    create table if not exists outgoing (
        id integer primary key, url text not null, body text not null, due real not null,
        tries integer not null default 0, state text not null default 'waiting', error text
    );
"""


def connect(path):
    """Open the database and create the tables it does not have yet."""
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db
