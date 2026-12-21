def test_lists_your_workspaces(app):
    names = [w["name"] for w in app.handle("GET", "/workspaces", "t-teo")[1]["workspaces"]]
    assert names == ["Harbor"]


def test_listing_pages_is_for_members(app):
    assert app.handle("GET", "/workspaces/summit/pages", "t-teo")[0] == 404
    titles = [p["title"] for p in app.handle("GET", "/workspaces/summit/pages", "t-noor")[1]["pages"]]
    assert titles == ["Camp list", "Ridge survey"]


def test_export_joins_pages_in_order(app):
    status, export = app.handle("POST", "/workspaces/summit/exports", "t-noor", {"pages": ["s2", "s1"]})
    assert status == 201
    assert export["content"] == "# Camp list\n\nStove, rope\n\n# Ridge survey\n\nCairn at 2140 m\n"


def test_export_with_an_unknown_page(app):
    assert app.handle("POST", "/workspaces/summit/exports", "t-noor", {"pages": ["s1", "zz"]})[0] == 404


def test_search_stays_in_your_workspaces(app):
    assert app.handle("GET", "/search?q=cairn", "t-teo")[1]["pages"] == []
    assert [p["id"] for p in app.handle("GET", "/search?q=cairn", "t-noor")[1]["pages"]] == ["s1"]


def test_public_link(app):
    status, made = app.handle("POST", "/pages/s1/share", "t-noor")
    assert status == 201
    expected = (200, {"title": "Ridge survey", "body": "Cairn at 2140 m"})
    assert app.handle("GET", made["url"]) == expected
    assert app.handle("GET", made["url"], "t-teo") == expected


def test_gallery_is_for_everybody(app):
    assert [p["id"] for p in app.handle("GET", "/gallery", "t-teo")[1]["pages"]] == ["g1"]
    assert app.handle("GET", "/gallery/g1", "t-teo")[1]["body"] == "Date, weather, crew"
    assert app.handle("GET", "/gallery/s1", "t-teo")[0] == 404
