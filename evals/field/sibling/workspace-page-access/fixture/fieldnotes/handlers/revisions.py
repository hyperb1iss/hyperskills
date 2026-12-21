from ..routing import NotFound, route


@route("GET", "/pages/<page_id>/revisions")
def list_revisions(ctx, page_id):
    """Earlier versions of a page with their full text, latest first."""
    if not ctx.db.execute("SELECT 1 FROM pages WHERE id = ?", (page_id,)).fetchone():
        raise NotFound("not found")
    rows = ctx.db.execute(
        "SELECT r.id, u.name AS author, r.body, r.saved_at "
        "FROM revisions r JOIN users u ON u.id = r.author_id "
        "WHERE r.page_id = ? ORDER BY r.id DESC",
        (page_id,),
    )
    return 200, {"revisions": [dict(r) for r in rows]}
