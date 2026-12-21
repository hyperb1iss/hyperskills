from ..db import load_page
from ..members import require_member
from ..routing import BadRequest, NotFound, route

MAX_BYTES = 5_000_000


@route("POST", "/pages/<page_id>/files")
def attach(ctx, page_id):
    page = load_page(ctx.db, page_id)
    if page is None:
        raise NotFound("not found")
    require_member(ctx, page["workspace_id"])
    content = ctx.require("content")
    if len(content) > MAX_BYTES:
        raise BadRequest("file is too large")
    file_id = ctx.new_id()
    ctx.db.execute(
        "INSERT INTO files (id, page_id, name, content) VALUES (?, ?, ?, ?)",
        (file_id, page_id, ctx.require("name"), content),
    )
    return 201, {"id": file_id}


@route("GET", "/files/<file_id>")
def download(ctx, file_id):
    found = ctx.db.execute(
        "SELECT name, content FROM files WHERE id = ?", (file_id,)
    ).fetchone()
    if not found:
        raise NotFound("not found")
    return 200, dict(found)
