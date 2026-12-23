"""Bring the member list up to date."""


def sync(db, fetch):
    """Replace the member list. `fetch(page)` asks the office system for one page, which is empty after the last one."""
    with db:
        db.execute("delete from members")
        page = 1
        while members := fetch(page):
            db.executemany("insert into members values (:card, :name, :paid_until)", members)
            page += 1
        if page == 1:
            raise ValueError("the office system sent no members")
