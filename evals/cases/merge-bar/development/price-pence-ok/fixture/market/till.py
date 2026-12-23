"""Take payment."""
from .items import price_pence


def charge(card, db, items):
    """Charge a card for a basket. The card provider counts in whole pence."""
    return card.charge(sum(price_pence(db, item) for item in items))
