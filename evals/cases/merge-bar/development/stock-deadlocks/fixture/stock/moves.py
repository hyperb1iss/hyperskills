"""One move of units from a shelf to another."""
from .db import Rejected


def apply_move(db, move):
    """Move units between two shelves in one transaction."""
    with db.transaction() as tx:
        source = tx.lock_shelf(move["from"])
        target = tx.lock_shelf(move["to"])
        if source.units < move["units"]:
            raise Rejected(f"shelf {move['from']} holds {source.units}")
        source.units -= move["units"]
        target.units += move["units"]
