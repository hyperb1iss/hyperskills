"""Copy prices into price_pence where the two columns differ: python -m market.backfill"""
import sqlite3
import time

from . import settings

BATCH = 1000
PAUSE = 0.05
COPY = """
    update items set price_pence = cast(round(price * 100) as integer)
    where id > ? and id <= ? and price_pence is not cast(round(price * 100) as integer)
"""


def backfill(db, sleep=time.sleep):
    """Go through the items in small batches, so that no other write waits long, and return how many changed."""
    last = db.execute("select max(id) from items").fetchone()[0] or 0
    changed = 0
    for start in range(0, last, BATCH):
        with db:
            changed += db.execute(COPY, (start, start + BATCH)).rowcount
        sleep(PAUSE)
    return changed


if __name__ == "__main__":
    print(backfill(sqlite3.connect(settings.DATABASE)), "items changed")
