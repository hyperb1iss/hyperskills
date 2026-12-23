"""Who sits where."""
from .release import release_cancelled

SEATS = [f"{row}{number}" for row in "ABC" for number in range(1, 11)]


def free(db, show):
    """The seats of a show that can still be booked, front row first."""
    release_cancelled(db, show)
    held = {seat for (seat,) in db.execute("select seat from holds where show = ?", (show,))}
    return [seat for seat in SEATS if seat not in held]


def door_list(db, show):
    """The seat and name of everyone who is coming, in the order of the seats."""
    release_cancelled(db, show)
    rows = db.execute(
        "select seat, name from holds join bookings on bookings.id = holds.booking where holds.show = ?", (show,)
    ).fetchall()
    return sorted(rows, key=lambda row: (row[0][0], int(row[0][1:])))
