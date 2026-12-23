"""Bring the member list up to date."""


def sync(db, fetch):
    """Replace the member list. `fetch(page)` asks the office system for one page, which is empty after the last one."""
    members, page = [], 1
    while more := fetch(page):
        members += more
        page += 1
    if not members:
        raise ValueError("the office system sent no members")
    with db:
        db.execute("delete from members")
        db.executemany("insert into members values (:card, :name, :paid_until)", members)
