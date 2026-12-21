set -e
python3 - <<'PY'
from pathlib import Path
path = Path("platter/menus.py")
text = path.read_text()
old = '''    return add(kitchen.menus, given["id"], {**original, "name": given["name"]})
'''
assert text.count(old) == 1
path.write_text(text.replace(old, '''    dishes = [dict(dish) for dish in original["dishes"]]
    return add(kitchen.menus, given["id"], {**original, "name": given["name"], "dishes": dishes})
'''))
PY
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("platter") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("orders.py", ('list(menu["dishes"])', '[dict(dish) for dish in menu["dishes"]]'))
swap("clients.py", ('USUAL | {"name": given["name"]} | chosen)', 'USUAL | {"name": given["name"], "avoid": []} | chosen)'))
swap("quotes.py", ('''    if guests > BIG_PARTY:
        for dish in dishes:
            dish["grams"] = round(dish["grams"] * 0.9)
''', '''    portion = 0.9 if guests > BIG_PARTY else 1
'''), ('"shopping": [{"dish": dish["name"], "grams": guests * dish["grams"]} for dish in dishes],',
      '"shopping": [\n            {"dish": dish["name"], "grams": guests * round(dish["grams"] * portion)} for dish in dishes\n        ],'))
PY
