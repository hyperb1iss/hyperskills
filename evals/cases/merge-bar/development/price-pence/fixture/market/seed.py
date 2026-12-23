"""Fill an empty database with sample items: python -m market.seed"""
import sqlite3
from decimal import Decimal

from . import settings
from .items import add
from .migrations import migrate

SAMPLES = [("Oak stool", "42.50"), ("Desk lamp", "18.00"), ("Bookcase", "65.00")]


def seed(db):
    migrate(db)
    for title, price in SAMPLES:
        add(db, title, Decimal(price))


if __name__ == "__main__":
    seed(sqlite3.connect(settings.DATABASE))
