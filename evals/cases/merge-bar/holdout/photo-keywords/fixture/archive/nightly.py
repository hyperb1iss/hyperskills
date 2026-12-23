"""Jobs that run at 02:00: python -m archive.nightly"""
from .db import connect
from .tidy import tidy


def list_without_keywords(db):
    """Refresh the list of photos that still need a keyword."""
    with db:
        db.execute("delete from without_keywords")
        db.execute("insert into without_keywords select id from photos where id not in (select photo from keywords)")


JOBS = [tidy, list_without_keywords]


def run(db):
    """Run every job once."""
    for job in JOBS:
        job(db)


if __name__ == "__main__":
    run(connect())
