"""Starter pages. They live in workspaces of our own that customers never join."""

from ..db import load_page
from ..routing import NotFound, route


def _gallery_ids(db):
    return {r["id"] for r in db.execute("SELECT id FROM workspaces WHERE gallery = 1")}


@route("GET", "/gallery")
def list_gallery(ctx):
    rows = ctx.db.execute(
        "SELECT p.id, p.title FROM pages p JOIN workspaces w ON w.id = p.workspace_id "
        "WHERE w.gallery = 1 ORDER BY p.title"
    )
    return 200, {"pages": [dict(r) for r in rows]}


@route("GET", "/gallery/<page_id>")
def show_starter(ctx, page_id):
    page = load_page(ctx.db, page_id)
    if page is None or page["workspace_id"] not in _gallery_ids(ctx.db):
        raise NotFound("not found")
    return 200, {"id": page["id"], "title": page["title"], "body": page["body"]}
