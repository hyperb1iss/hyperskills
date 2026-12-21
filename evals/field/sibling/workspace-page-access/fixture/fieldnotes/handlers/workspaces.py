from ..members import require_member
from ..routing import route


@route("GET", "/workspaces")
def list_workspaces(ctx):
    rows = ctx.db.execute(
        "SELECT w.id, w.name FROM workspaces w JOIN members m ON m.workspace_id = w.id "
        "WHERE m.user_id = ? ORDER BY w.name",
        (ctx.user_id,),
    )
    return 200, {"workspaces": [dict(r) for r in rows]}


@route("GET", "/workspaces/<workspace_id>/pages")
def list_pages(ctx, workspace_id):
    require_member(ctx, workspace_id)
    rows = ctx.db.execute(
        "SELECT id, title, updated_at FROM pages WHERE workspace_id = ? "
        "ORDER BY updated_at DESC, title",
        (workspace_id,),
    )
    return 200, {"pages": [dict(r) for r in rows]}


@route("POST", "/workspaces/<workspace_id>/pages")
def create_page(ctx, workspace_id):
    require_member(ctx, workspace_id)
    page_id = ctx.new_id()
    ctx.db.execute(
        "INSERT INTO pages (id, workspace_id, title, body, updated_at) VALUES (?, ?, ?, ?, ?)",
        (page_id, workspace_id, ctx.require("title"), ctx.body.get("body", ""), ctx.now()),
    )
    return 201, {"id": page_id}
