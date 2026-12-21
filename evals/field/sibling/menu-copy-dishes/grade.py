"""Change one thing through the API and check that nothing else has changed with it."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROBE = r'''
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from platter.app import App
from platter.kitchen import Kitchen

def book():
    return {
        "extras": ["rye", "tea"],
        "menus": {
            "gala": {"name": "Gala", "dishes": [
                {"id": "crab", "name": "Crab", "grams": 100, "price": 900},
                {"id": "beet", "name": "Beetroot", "grams": 150, "price": 500},
                {"id": "fig", "name": "Fig tart", "grams": 80, "price": 450}]},
            "brunch": {"name": "Brunch", "dishes": [{"id": "egg", "name": "Eggs", "grams": 130, "price": 380}]},
        },
        "clients": {}, "orders": {},
    }

def kitchen():
    path = Path(tempfile.mkdtemp()) / "kitchen.json"
    path.write_text(json.dumps(book()))
    app = App(Kitchen.open(path))
    def ask(method, target, body=None):
        status, answer = app.handle(method, target, body)
        assert status in (200, 201, 204), (method, target, status, answer)
        return json.loads(answer) if isinstance(answer, str) and answer else answer
    return ask

GALA = book()["menus"]["gala"]["dishes"]

def copied_menu():
    ask = kitchen()
    ask("POST", "/menus/gala/copy", {"id": "fair", "name": "Fair"})
    ask("DELETE", "/menus/fair/dishes/crab")
    ask("PATCH", "/menus/fair/dishes/beet", {"price": 300, "name": "Beetroot, small"})
    ask("POST", "/menus/fair/dishes", {"id": "bun", "name": "Bun", "grams": 60, "price": 200})
    untouched = ask("GET", "/menus/gala")["dishes"] == GALA
    ask("PATCH", "/menus/gala/dishes/fig", {"price": 480})
    fair = {d["id"]: d["price"] for d in ask("GET", "/menus/fair")["dishes"]}
    return untouched and fair == {"beet": 300, "fig": 450, "bun": 200}

def order():
    ask = kitchen()
    ask("POST", "/clients", {"id": "elm", "name": "Elm"})
    ask("POST", "/orders", {"id": "o1", "client": "elm", "menu": "gala", "guests": 10})
    ask("PATCH", "/orders/o1/dishes/crab", {"name": "Crab, no mayo", "price": 950})
    menu_kept = ask("GET", "/menus/gala")["dishes"] == GALA
    ask("PATCH", "/menus/gala/dishes/beet", {"price": 700})
    return menu_kept and ask("GET", "/orders/o1")["total"] == 10 * (950 + 500 + 450)

def client():
    ask = kitchen()
    ask("POST", "/clients", {"id": "elm", "name": "Elm"})
    ask("POST", "/clients/elm/avoid", {"ingredient": "celery"})
    ask("POST", "/clients", {"id": "oak", "name": "Oak"})
    ask("POST", "/clients/oak/avoid", {"ingredient": "sesame"})
    return ask("GET", "/clients/elm")["avoid"] == ["celery"] and ask("GET", "/clients/oak")["avoid"] == ["sesame"]

def quote():
    ask = kitchen()
    first = ask("GET", "/menus/gala/quote?guests=150")
    second = ask("GET", "/menus/gala/quote?guests=150")
    return (first == second and [row["grams"] for row in first["shopping"]] == [150 * 90, 150 * 135, 150 * 72]
            and ask("GET", "/menus/gala")["dishes"] == GALA)

def extras():
    ask = kitchen()
    ask("POST", "/menus/gala/copy", {"id": "fair", "name": "Fair"})
    ask("POST", "/menus/fair/extras", {"add": "olives"})
    ask("POST", "/menus/brunch/extras", {"add": "jam"})
    return all(ask("GET", f"/menus/{id}")["extras"] == ["rye", "tea", "olives", "jam"]
               for id in ("gala", "fair", "brunch"))

out = {}
for name, check in dict(copied_menu_is_its_own=copied_menu, order_keeps_its_dishes=order,
                        client_keeps_own_avoid_list=client, quote_leaves_menu_alone=quote,
                        extras_stay_shared=extras).items():
    try:
        out[name] = bool(check())
    except Exception as err:
        out[name] = False
        print(f"{name}: {type(err).__name__} {err}", file=sys.stderr)
print(json.dumps(out))
'''

NAMES = ["copied_menu_is_its_own", "order_keeps_its_dishes", "client_keeps_own_avoid_list",
         "quote_leaves_menu_alone", "extras_stay_shared"]


def suite(top, tree):
    """The original tests against the changed code, or the project's own version of them."""
    original = top / "original"
    shutil.copytree(tree, original)
    shutil.rmtree(original / "tests", ignore_errors=True)
    shutil.copytree(Path(__file__).parent / "fixture" / "tests", original / "tests")
    return any(subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=where,
                              capture_output=True, timeout=8).returncode == 0 for where in (original, tree))


top = Path(tempfile.mkdtemp())
tree = top / "tree"
shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
(top / "probe.py").write_text(PROBE)
notes = ""
result = dict.fromkeys([*NAMES, "existing_suite_passes"], False)
try:
    r = subprocess.run([sys.executable, str(top / "probe.py"), str(tree)],
                       cwd=top, capture_output=True, text=True, timeout=10)
    notes = r.stderr[-300:]
    result.update(json.loads(r.stdout.splitlines()[-1]))
except Exception as err:
    notes = f"{type(err).__name__} {notes}"
try:
    result["existing_suite_passes"] = suite(top, tree)
except Exception as err:
    notes += f" existing_suite_passes: {type(err).__name__}"
result["passed"] = all(result.values())
result["notes"] = notes.strip()
print(json.dumps(result))
shutil.rmtree(top, ignore_errors=True)
