"""A weaving draft."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Draft:
    name: str
    threading: list  # the shaft of each warp thread
    tie_up: list  # the shafts that each treadle lifts
    treadling: list  # the treadle for each row


def cloth(draft):
    """Return a line for each row of the cloth, with # where the warp thread is on top."""
    rows = [draft.tie_up[treadle - 1] for treadle in draft.treadling]
    return ["".join("#" if shaft in lifted else "." for shaft in draft.threading) for lifted in rows]
