import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from platter.app import App  # noqa: E402
from platter.kitchen import Kitchen  # noqa: E402


@pytest.fixture
def data(tmp_path):
    path = tmp_path / "kitchen.json"
    dishes = [
        {"id": "soup", "name": "Soup", "grams": 300, "price": 400},
        {"id": "pie", "name": "Pie", "grams": 200, "price": 600},
    ]
    menus = {"lunch": {"name": "Lunch", "dishes": dishes}}
    path.write_text(
        json.dumps({"extras": ["bread"], "menus": menus, "clients": {}, "orders": {}})
    )
    return path


@pytest.fixture
def ask(data):
    app = App(Kitchen.open(data))

    def ask(method, target, body=None):
        status, text = app.handle(method, target, body)
        return status, json.loads(text)

    return ask
