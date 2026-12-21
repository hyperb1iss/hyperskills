set -e
# One lookup that only ever returns pages the signed-in person may see.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("fieldnotes") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("members.py", ("from .routing import NotFound\n", "from .db import load_page\nfrom .routing import NotFound\n"))
with open("fieldnotes/members.py", "a") as fh:
    fh.write('''

def page_for_member(ctx, page_id):
    page = load_page(ctx.db, page_id)
    if page is None:
        raise NotFound("not found")
    require_member(ctx, page["workspace_id"])
    return page
''')
long = '''    page = load_page(ctx.db, page_id)
    if page is None:
        raise NotFound("not found")
    require_member(ctx, page["workspace_id"])
'''
short = "    page = page_for_member(ctx, page_id)\n"
swap("handlers/pages.py",
     ("from ..db import load_page\nfrom ..members import require_member\nfrom ..routing import NotFound, route", "from ..members import page_for_member\nfrom ..routing import route"),
     (long, short),
     ('''    page = load_page(ctx.db, page_id)
    if page is None:
        raise NotFound("not found")
    files =''', short + "    files ="))
swap("handlers/revisions.py",
     ("from ..routing import NotFound, route", "from ..members import page_for_member\nfrom ..routing import route"),
     ('''    if not ctx.db.execute("SELECT 1 FROM pages WHERE id = ?", (page_id,)).fetchone():
        raise NotFound("not found")
''', "    page_for_member(ctx, page_id)\n"))
swap("handlers/files.py",
     ("from ..db import load_page\nfrom ..members import require_member\n", "from ..members import page_for_member\n"),
     (long, short),
     ("SELECT name, content FROM files", "SELECT page_id, name, content FROM files"),
     ("    return 200, dict(found)\n", '    page_for_member(ctx, found["page_id"])\n    return 200, {"name": found["name"], "content": found["content"]}\n'))
swap("handlers/exports.py",
     ("from ..members import require_member\nfrom ..routing import NotFound, route", "from ..members import page_for_member, require_member\nfrom ..routing import route"),
     ('''    marks = ", ".join("?" for _ in wanted)
    rows = ctx.db.execute(
        f"SELECT id, title, body FROM pages WHERE id IN ({marks})", wanted
    )
    found = {row["id"]: row for row in rows}
    if any(page_id not in found for page_id in wanted):
        raise NotFound("not found")
    chapters = [f"# {found[i]['title']}\\n\\n{found[i]['body']}\\n" for i in wanted]
''', '''    pages = [page_for_member(ctx, page_id) for page_id in wanted]
    chapters = [f"# {page['title']}\\n\\n{page['body']}\\n" for page in pages]
'''))
PY
