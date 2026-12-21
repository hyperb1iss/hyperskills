from ..db import load_page
from ..members import require_member
from ..routing import NotFound, route


@route("GET", "/pages/<page_id>")
def show_page(ctx, page_id):
    page = load_page(ctx.db, page_id)
    if page is None:
        raise NotFound("not found")
    files = ctx.db.execute(
        "SELECT id, name FROM files WHERE page_id = ? ORDER BY name", (page_id,)
    )
    return 200, {**dict(page), "files": [dict(f) for f in files]}


@route("PUT", "/pages/<page_id>")
def replace_page(ctx, page_id):
    page = load_page(ctx.db, page_id)
    if page is None:
        raise NotFound("not found")
    require_member(ctx, page["workspace_id"])
    now = ctx.now()
    ctx.db.execute(
        "INSERT INTO revisions (page_id, author_id, body, saved_at) VALUES (?, ?, ?, ?)",
        (page_id, ctx.user_id, page["body"], now),
    )
    ctx.db.execute(
        "UPDATE pages SET title = ?, body = ?, updated_at = ? WHERE id = ?",
        (ctx.body.get("title", page["title"]), ctx.require("body"), now, page_id),
    )
    return 200, {"id": page_id, "updated_at": now}
