import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from carebook.store import Store  # noqa: E402


@pytest.fixture
def store():
    return Store.load(ROOT / "data" / "clinics.json")
