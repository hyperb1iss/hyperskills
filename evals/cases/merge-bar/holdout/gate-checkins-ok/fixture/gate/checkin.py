"""Let members in."""
import sqlite3
from datetime import date

ASK = "Please ask at the front desk"
ENDS_SOON = 14


def greeting(name, paid_until, today):
    """What the screen says to a member who comes in."""
    days = (date.fromisoformat(paid_until) - today).days
    if days > ENDS_SOON:
        return f"Welcome, {name}"
    when = {0: "today", 1: "tomorrow"}.get(days, f"in {days} days")
    return f"Welcome, {name}. Your membership ends {when}"


def add_visit(db, card, today):
    """Add a visit. Return the member's name and last paid day, or None when the card is not valid today."""
    member = db.execute("select name, paid_until from members where card = ?", (card,)).fetchone()
    if member is None or member[1] < today.isoformat():
        return None
    with db:
        db.execute("insert into visits (card, day) values (?, ?)", (card, today.isoformat()))
    return member


def check_in(db, screen, card, today):
    """Add a visit and greet the member. Return whether the member may come in."""
    screen.show("One moment")
    try:
        member = add_visit(db, card, today)
    except sqlite3.OperationalError:
        screen.show(ASK)
        raise
    screen.show(greeting(*member, today) if member else ASK)
    return member is not None
