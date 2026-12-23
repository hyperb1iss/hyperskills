"""Changes to the database, applied in order when the app starts."""

STEPS = [
    ("001_items", "create table items (id integer primary key, title text not null, price real not null)"),
    ("002_sold", "alter table items add column sold integer not null default 0"),
    ("003_price_pence", "alter table items add column price_pence integer"),
]


def migrate(db):
    """Apply every step this database has not had yet."""
    db.execute("create table if not exists applied (name text primary key)")
    done = {name for (name,) in db.execute("select name from applied")}
    for name, statement in STEPS:
        if name not in done:
            with db:
                db.execute(statement)
                db.execute("insert into applied values (?)", (name,))
