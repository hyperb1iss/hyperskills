"""Give seats to bookings."""
import sqlite3

from .release import release_cancelled


class Taken(Exception):
    """One of the seats is held by another booking."""


def hold(db, show, wanted, booking):
    """Hold seats of a show for a booking."""
    release_cancelled(db, show)
    try:
        with db:
            db.executemany("insert into holds values (?, ?, ?)", [(show, seat, booking) for seat in wanted])
    except sqlite3.IntegrityError:
        raise Taken(show) from None
