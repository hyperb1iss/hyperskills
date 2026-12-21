from .routing import NotFound


def is_member(db, user_id, workspace_id) -> bool:
    row = db.execute(
        "SELECT 1 FROM members WHERE workspace_id = ? AND user_id = ?",
        (workspace_id, user_id),
    ).fetchone()
    return row is not None


def require_member(ctx, workspace_id):
    if not is_member(ctx.db, ctx.user_id, workspace_id):
        raise NotFound("not found")
