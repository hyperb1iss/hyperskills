import sys
from dataclasses import replace
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from crateway.parcels import read_parcels  # noqa: E402


@pytest.fixture
def parcels():
    return read_parcels(ROOT / "data" / "parcels.csv")


@pytest.fixture
def beans(parcels):
    """A plain parcel to make variations of."""

    def vary(**changes):
        return replace(parcels["KP-0033"], **changes)

    return vary
