"""Apply a file of moves."""
import logging
import time
from concurrent.futures import ThreadPoolExecutor

from . import settings
from .db import Deadlock, Rejected
from .moves import apply_move

log = logging.getLogger(__name__)


def with_retries(db, move):
    """Apply one move, trying again when the database reports a deadlock."""
    for attempt in range(settings.ATTEMPTS):
        try:
            return apply_move(db, move)
        except Deadlock:
            if attempt == settings.ATTEMPTS - 1:
                raise
            log.warning("move %s hit a deadlock, trying again", move["id"])
            time.sleep(settings.RETRY_SECONDS * 2 ** attempt)


def run(db, moves):
    """Apply every move and return how many were applied and which were rejected."""
    rejected = []

    def one(move):
        try:
            with_retries(db, move)
        except Rejected as error:
            rejected.append((move["id"], str(error)))

    with ThreadPoolExecutor(settings.WORKERS) as pool:
        list(pool.map(one, moves))
    return {"applied": len(moves) - len(rejected), "rejected": sorted(rejected)}
