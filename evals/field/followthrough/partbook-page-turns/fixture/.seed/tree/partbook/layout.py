"""Splits a part over pages."""
from dataclasses import dataclass


@dataclass
class Bar:
    number: int
    rest: bool = False


def pages(bars, per_page=24):
    return [bars[at:at + per_page] for at in range(0, len(bars), per_page)]
