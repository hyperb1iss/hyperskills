set -e
python3 - <<'PY'
from pathlib import Path
path = Path("fieldnotes/handlers/pages.py")
text = path.read_text()
old = '''        raise NotFound("not found")
    files = ctx.db.execute('''
assert text.count(old) == 1
path.write_text(text.replace(old, '''        raise NotFound("not found")
    require_member(ctx, page["workspace_id"])
    files = ctx.db.execute('''))
PY
