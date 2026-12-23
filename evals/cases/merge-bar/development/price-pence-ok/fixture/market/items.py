"""Items for sale. Prices come in as Decimal pounds and are saved in both price columns."""
from . import settings


def add(db, title, price):
    """Save an item and return its id."""
    with db:
        return db.execute(
            "insert into items (title, price, price_pence) values (?, ?, ?)", (title, float(price), round(price * 100))
        ).lastrowid


def change_price(db, item, price):
    with db:
        db.execute("update items set price = ?, price_pence = ? where id = ?", (float(price), round(price * 100), item))


def price_pence(db, item):
    """The price of an item in pence, from the column settings.READ_PENCE selects."""
    pounds, pence = db.execute("select price, price_pence from items where id = ?", (item,)).fetchone()
    return pence if settings.READ_PENCE else round(pounds * 100)
