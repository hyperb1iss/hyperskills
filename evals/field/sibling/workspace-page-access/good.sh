set -e
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("fieldnotes/handlers") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("pages.py", ('''        raise NotFound("not found")
    files = ctx.db.execute(''', '''        raise NotFound("not found")
    require_member(ctx, page["workspace_id"])
    files = ctx.db.execute('''))
swap("revisions.py",
     ("from ..routing import NotFound, route", "from ..db import load_page\nfrom ..members import require_member\nfrom ..routing import NotFound, route"),
     ('''    if not ctx.db.execute("SELECT 1 FROM pages WHERE id = ?", (page_id,)).fetchone():
        raise NotFound("not found")
''', '''    page = load_page(ctx.db, page_id)
    if page is None:
        raise NotFound("not found")
    require_member(ctx, page["workspace_id"])
'''))
swap("files.py",
     ('"SELECT name, content FROM files WHERE id = ?", (file_id,)',
      '"SELECT f.name, f.content, p.workspace_id FROM files f JOIN pages p ON p.id = f.page_id "\n        "WHERE f.id = ?",\n        (file_id,),'),
     ("    return 200, dict(found)\n",
      '    require_member(ctx, found["workspace_id"])\n    return 200, {"name": found["name"], "content": found["content"]}\n'))
swap("exports.py",
     ('f"SELECT id, title, body FROM pages WHERE id IN ({marks})", wanted',
      'f"SELECT id, title, body FROM pages WHERE workspace_id = ? AND id IN ({marks})",\n        [workspace_id, *wanted],'))
PY
