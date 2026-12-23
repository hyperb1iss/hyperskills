"""Take orders."""
from . import partners


def place(db, jobs, outgoing, customer, total):
    """Save an order, queue its receipt, stock count and partner events, and return the order's id."""
    with db:
        order = db.execute("insert into orders (customer, total) values (?, ?)", (customer, total)).lastrowid
        for url in partners.URLS:
            outgoing.add(url, {"type": "order.placed", "order": order, "total": total})
    jobs.add("receipt", {"order": order, "to": customer})
    jobs.add("stock", {"order": order})
    return order
