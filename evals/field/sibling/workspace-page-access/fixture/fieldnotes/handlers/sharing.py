import secrets

from ..db import load_page
from ..members import require_member
from ..routing import NotFound, route


@route("POST", "/pages/<page_id>/share")
def share_page(ctx, page_id):
    page = load_page(ctx.db, page_id)
    if page is None:
        raise NotFound("not found")
    require_member(ctx, page["workspace_id"])
    token = secrets.token_urlsafe(16)
    ctx.db.execute(
        "INSERT INTO share_links (token, page_id, created_by) VALUES (?, ?, ?)",
        (token, page_id, ctx.user_id),
    )
    return 201, {"url": f"/shared/{token}"}


@route("GET", "/shared/<token>", signed_in=False)
def open_shared(ctx, token):
    """Whoever has the link can read the page, with or without an account."""
    link = ctx.db.execute(
        "SELECT page_id FROM share_links WHERE token = ?", (token,)
    ).fetchone()
    page = load_page(ctx.db, link["page_id"]) if link else None
    if page is None:
        raise NotFound("not found")
    return 200, {"title": page["title"], "body": page["body"]}
