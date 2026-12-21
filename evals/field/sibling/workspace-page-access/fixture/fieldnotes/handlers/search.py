from ..routing import BadRequest, route


@route("GET", "/search")
def search(ctx):
    words = ctx.query.get("q", "").strip()
    if not words:
        raise BadRequest("q is required")
    rows = ctx.db.execute(
        "SELECT p.id, p.title, p.workspace_id FROM pages p "
        "JOIN members m ON m.workspace_id = p.workspace_id AND m.user_id = ? "
        "WHERE instr(lower(p.title || ' ' || p.body), lower(?)) ORDER BY p.title",
        (ctx.user_id, words),
    )
    return 200, {"pages": [dict(r) for r in rows]}
