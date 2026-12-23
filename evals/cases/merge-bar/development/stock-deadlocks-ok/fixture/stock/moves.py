"""One move of units from a shelf to another."""
from .db import Rejected


def apply_move(db, move):
    """Move units between two shelves in one transaction."""
    with db.transaction() as tx:
        shelves = {name: tx.lock_shelf(name) for name in sorted({move["from"], move["to"]})}
        source, target = shelves[move["from"]], shelves[move["to"]]
        if source.units < move["units"]:
            raise Rejected(f"shelf {move['from']} holds {source.units}")
        source.units -= move["units"]
        target.units += move["units"]
