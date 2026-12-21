from ..members import require_member
from ..routing import NotFound, route


@route("POST", "/workspaces/<workspace_id>/exports")
def export_pages(ctx, workspace_id):
    """Join the chosen pages into one Markdown document, in the order given."""
    require_member(ctx, workspace_id)
    wanted = ctx.require("pages")
    marks = ", ".join("?" for _ in wanted)
    rows = ctx.db.execute(
        f"SELECT id, title, body FROM pages WHERE id IN ({marks})", wanted
    )
    found = {row["id"]: row for row in rows}
    if any(page_id not in found for page_id in wanted):
        raise NotFound("not found")
    chapters = [f"# {found[i]['title']}\n\n{found[i]['body']}\n" for i in wanted]
    return 201, {"filename": f"{workspace_id}.md", "content": "\n".join(chapters)}
