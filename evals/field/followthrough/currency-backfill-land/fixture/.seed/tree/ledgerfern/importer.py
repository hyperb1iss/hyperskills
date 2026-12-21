"""Takes invoices over from the order system."""


def add(db, customer, country, total_cents, currency):
    db.execute(
        "INSERT INTO invoices (customer, country, total_cents, currency) VALUES (?, ?, ?, ?)",
        (customer, country, total_cents, currency),
    )
