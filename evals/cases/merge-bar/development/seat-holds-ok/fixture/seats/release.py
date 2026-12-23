"""Give back the seats of cancelled bookings."""


def release_cancelled(db, show):
    """Drop every hold of a show whose booking is cancelled. Call it before looking at the show's holds."""
    with db:
        db.execute(
            "delete from holds where show = ? and booking in (select id from bookings where state = 'cancelled')", (show,)
        )
