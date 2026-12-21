import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from roastclub import patience  # noqa: E402
from roastclub.book import Book  # noqa: E402
from roastclub.gateway import GatewayError, NoAnswer  # noqa: E402

BOOK = json.loads((ROOT / "data" / "book.json").read_text())


class FakeGateway:
    """Answers like docs/gateway.md. `silent` requests are never answered."""

    def __init__(self, silent=0):
        self.silent = silent
        self.requests = []
        self.nonces = set()

    def post(self, path, body, key=None):
        self.requests.append((path, body))
        spent = body.get("nonce") in self.nonces
        self.nonces.add(body.get("nonce"))
        if self.silent:
            self.silent -= 1
            raise NoAnswer(path)
        if path == "/sessions":
            if spent:
                raise GatewayError("nonce_spent")
            return {"url": f"https://pay.example/{len(self.requests)}"}
        return {"id": f"x_{len(self.requests)}"}


@pytest.fixture
def book():
    return Book(copy.deepcopy(BOOK))


@pytest.fixture
def gateway():
    return FakeGateway()


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    monkeypatch.setattr(patience, "PAUSES", (0, 0))
    monkeypatch.setattr("time.sleep", lambda seconds: None)
