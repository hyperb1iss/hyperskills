"""The database."""
import sqlite3

TABLES = """
create table if not exists photos (id text primary key, title text not null);
create table if not exists keywords (photo text not null, word text not null, primary key (photo, word));
create table if not exists without_keywords (photo text primary key);
"""


def connect(path="archive.db"):
    """Open the database and create what is missing."""
    db = sqlite3.connect(path)
    db.executescript(TABLES)
    return db
