"""Everything we know, in memory, and the file it is written to."""

import json
from pathlib import Path


class Problem(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


class Kitchen:
    def __init__(self, state, path=None):
        self.extras = state["extras"]
        self.menus = state["menus"]
        self.clients = state["clients"]
        self.orders = state["orders"]
        self._path = path
        for menu in self.menus.values():
            menu["extras"] = self.extras

    @classmethod
    def open(cls, path) -> "Kitchen":
        path = Path(path)
        return cls(json.loads(path.read_text(encoding="utf-8")), path)

    def save(self):
        if self._path is None:
            return
        state = {name: getattr(self, name) for name in ("extras", "menus", "clients", "orders")}
        temporary = self._path.with_suffix(".tmp")
        temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self._path)


def find(shelf, key):
    if key not in shelf:
        raise Problem(404, f"no {key}")
    return shelf[key]


def add(shelf, key, entry):
    if key in shelf:
        raise Problem(409, f"{key} exists already")
    shelf[key] = entry
    return entry


def find_dish(holder, dish_id):
    """A dish of a menu or an order."""
    for dish in holder["dishes"]:
        if dish["id"] == dish_id:
            return dish
    raise Problem(404, f"no dish {dish_id}")
