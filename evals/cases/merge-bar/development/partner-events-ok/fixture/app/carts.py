"""Carts that have not become an order."""
KEEP = 30 * 86400


def forget_old(db, now):
    """Delete carts nobody has touched for 30 days."""
    with db:
        db.execute("delete from carts where touched < ?", (now - KEEP,))
