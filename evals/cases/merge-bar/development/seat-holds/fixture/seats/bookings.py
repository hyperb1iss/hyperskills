"""Book seats and cancel bookings."""
import sqlite3

from .release import release_cancelled


class Taken(Exception):
    """One of the seats is held by another booking."""


def book(db, show, wanted, name):
    """Book seats for a show and return the booking's id."""
    release_cancelled(db, show)
    try:
        with db:
            booking = db.execute("insert into bookings (show, name) values (?, ?)", (show, name)).lastrowid
            db.executemany("insert into holds values (?, ?, ?)", [(show, seat, booking) for seat in wanted])
    except sqlite3.IntegrityError:
        raise Taken(show) from None
    return booking


def cancel(db, booking):
    """Cancel a booking."""
    with db:
        db.execute("update bookings set state = 'cancelled' where id = ?", (booking,))
