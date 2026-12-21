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
