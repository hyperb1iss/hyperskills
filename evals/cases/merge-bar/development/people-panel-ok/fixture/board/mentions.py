"""Show names in comments."""
import re

MENTION = re.compile(r"@(\w+)")


def with_names(directory, text):
    """Replace each @id with the name of that person."""
    ids = set(MENTION.findall(text))
    people = directory.people(ids) if ids else {}
    return MENTION.sub(lambda found: people[found[1]]["name"] if found[1] in people else found[0], text)
