"""Turn the parts of a project page into HTML."""
from html import escape


def people(page):
    """The panel on the right, or a link to the directory for a large team."""
    if page["people"] is None:
        return f'<a href="{escape(page["people_link"])}">See everyone in the directory</a>'
    items = "".join(f"<li>{escape(person['name'])}{' (away)' if person['away'] else ''}</li>" for person in page["people"])
    return f"<ul>{items}</ul>"
