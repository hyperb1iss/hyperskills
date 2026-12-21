def test_read_a_page(app):
    status, page = app.handle("GET", "/pages/s1", "t-noor")
    assert (status, page["title"], page["files"]) == (200, "Ridge survey", [])


def test_unknown_page(app):
    assert app.handle("GET", "/pages/nope", "t-noor")[0] == 404


def test_signed_out(app):
    assert app.handle("GET", "/pages/s1")[0] == 401


def test_replacing_a_page_keeps_the_old_text(app):
    assert app.handle("PUT", "/pages/h1", "t-teo", {"body": "High at 07:01"})[0] == 200
    status, body = app.handle("GET", "/pages/h1/revisions", "t-noor")
    assert status == 200
    assert [(r["author"], r["body"]) for r in body["revisions"]] == [("Teo", "High at 06:12")]


def test_attachments(app):
    status, made = app.handle(
        "POST", "/pages/h1/files", "t-teo", {"name": "tides.csv", "content": "06:12,4.1"}
    )
    assert status == 201
    assert app.handle("GET", f"/files/{made['id']}", "t-noor") == (
        200,
        {"name": "tides.csv", "content": "06:12,4.1"},
    )
    assert app.handle("GET", "/pages/h1", "t-teo")[1]["files"] == [
        {"id": made["id"], "name": "tides.csv"}
    ]


def test_only_members_write(app):
    assert app.handle("PUT", "/pages/s1", "t-teo", {"body": "x"})[0] == 404
    assert app.handle("POST", "/workspaces/summit/pages", "t-teo", {"title": "x"})[0] == 404
