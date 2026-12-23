"""A small database with row locks. A lock that cannot be taken in time counts as a deadlock."""
import contextlib
import threading


class Deadlock(Exception):
    """The database ended this transaction because it and another waited for each other."""


class Rejected(Exception):
    """The move cannot be applied."""


class Shelf:
    def __init__(self, units):
        self.units, self.lock = units, threading.RLock()


class Database:
    def __init__(self, shelves, lock_timeout=0.2):
        self.shelves = {name: Shelf(units) for name, units in shelves.items()}
        self.lock_timeout = lock_timeout

    @contextlib.contextmanager
    def transaction(self):
        tx = Transaction(self)
        try:
            yield tx
        finally:
            for shelf in reversed(tx.held):
                shelf.lock.release()


class Transaction:
    def __init__(self, db):
        self.db, self.held = db, []

    def lock_shelf(self, name):
        shelf = self.db.shelves[name]
        if not shelf.lock.acquire(timeout=self.db.lock_timeout):
            raise Deadlock(name)
        self.held.append(shelf)
        return shelf
