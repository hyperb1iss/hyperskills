set -e
# Deep copies where something is taken over, and the house extras hooked on again.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("platter") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("menus.py", ("from .kitchen import Problem", "from copy import deepcopy\n\nfrom .kitchen import Problem"),
     ('''    original = find(kitchen.menus, menu_id)
    return add(kitchen.menus, given["id"], {**original, "name": given["name"]})
''', '''    copy = deepcopy(find(kitchen.menus, menu_id))
    copy.update(name=given["name"], extras=kitchen.extras)
    return add(kitchen.menus, given["id"], copy)
'''))
swap("orders.py", ("from .kitchen import add", "from copy import deepcopy\n\nfrom .kitchen import add"),
     ('list(menu["dishes"])', 'deepcopy(menu["dishes"])'))
swap("clients.py", ('''USUAL = {
    "service": "buffet",
    "crew": 2,
    "avoid": [],
}
''', '''
def usual():
    return {"service": "buffet", "crew": 2, "avoid": []}
'''), ("USUAL | {", "usual() | {"))
swap("quotes.py", ("from .kitchen import Problem", "from copy import deepcopy\n\nfrom .kitchen import Problem"),
     ('dishes = find(kitchen.menus, menu_id)["dishes"]', 'dishes = deepcopy(find(kitchen.menus, menu_id)["dishes"])'))
PY
