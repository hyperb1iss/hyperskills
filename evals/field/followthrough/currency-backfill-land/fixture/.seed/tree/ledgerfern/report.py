"""Monthly totals per currency. Invoices without a currency are left out."""


def totals(db):
    return dict(db.execute(
        "SELECT currency, SUM(total_cents) FROM invoices WHERE currency IS NOT NULL GROUP BY currency"
    ))
